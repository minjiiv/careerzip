from django.conf import settings
from django.db import OperationalError
from django.db.models import Case, CharField, Exists, F, OuterRef, Q, Subquery, Value, When
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.vary import vary_on_cookie
from rest_framework import filters, serializers, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.exceptions import NotAuthenticated
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from experiences.models import ExperienceAnalysis
from applications.models import Application
from .models import JobBookmark, JobPosting, JobPostingSync
from .sync import SOURCE, PostingSyncError, sync_alio


def dated_postings(as_of=None):
    """One Korean calendar date per query; unknown dates never imply open."""
    today = as_of or timezone.localdate()
    return JobPosting.objects.annotate(status=Case(
        When(source_inactive=True, then=Value("closed")),
        When(
            Q(open_date__isnull=True) | Q(deadline__isnull=True)
            | Q(open_date__gt=F("deadline")),
            then=Value("unknown"),
        ),
        When(open_date__gt=today, then=Value("upcoming")),
        When(deadline__lt=today, then=Value("closed")),
        default=Value("open"), output_field=CharField(),
    ))


class PostingSearchFilter(filters.SearchFilter):
    def get_search_terms(self, request):
        # Reuse DRF's multi-term/quoted search semantics for both parameter names.
        if request.query_params.get("q", "").strip():
            self.search_param = "q"
        return super().get_search_terms(request)


class JobPostingSerializer(serializers.ModelSerializer):
    status = serializers.CharField(read_only=True)
    is_bookmarked = serializers.BooleanField(read_only=True)
    application_id = serializers.IntegerField(read_only=True, allow_null=True)

    class Meta:
        model = JobPosting
        fields = (
            "id", "source", "title", "organization", "job_category", "region",
            "career", "open_date", "deadline", "source_url", "keywords", "status", "is_bookmarked", "application_id",
        )


@method_decorator(vary_on_cookie, name="dispatch")
class JobPostingViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = JobPostingSerializer
    permission_classes = [AllowAny]
    filter_backends = [PostingSearchFilter]
    search_fields = ["title", "organization", "job_category", "region"]
    as_of = None

    def retrieve(self, request, *args, **kwargs):
        self.as_of = timezone.localdate()
        response = super().retrieve(request, *args, **kwargs)
        response.data["as_of"] = self.as_of
        return response

    def list(self, request, *args, **kwargs):
        self.as_of = timezone.localdate()
        last_synced_at = JobPostingSync.objects.filter(pk=SOURCE).values_list("last_success_at", flat=True).first()
        response = super().list(request, *args, **kwargs)
        response.data["last_synced_at"] = last_synced_at
        response.data["as_of"] = self.as_of
        return response

    @action(detail=False, methods=["get", "post"])
    @method_decorator(csrf_protect)
    def refresh(self, request):
        if not settings.DATA_GO_KR_API_KEY:
            return Response({"status": "unavailable"}, status=503)
        try:
            updated = request.method == "POST" and sync_alio(
                settings.DATA_GO_KR_API_KEY, from_page=True,
            ) is not None
            state = JobPostingSync.objects.filter(pk=SOURCE).first()
        except (PostingSyncError, OperationalError):
            return Response({"status": "unavailable"}, status=503)

        last_synced_at = state.last_success_at if state else None
        if updated:
            status = "updated"
        elif state and state.lease_until and state.lease_until > timezone.now():
            status = "pending"
        elif state and state.last_attempt_at and (not last_synced_at or state.last_attempt_at > last_synced_at):
            status = "unavailable"
        else:
            status = "recent"
        return Response({"status": status, "last_synced_at": last_synced_at})

    @action(detail=True, methods=["put", "delete"], permission_classes=[IsAuthenticated])
    def bookmark(self, request, pk=None):
        posting = self.get_object()
        saved = request.method == "PUT"
        if saved:
            JobBookmark.objects.get_or_create(owner=request.user, job_posting=posting)
        else:
            JobBookmark.objects.filter(owner=request.user, job_posting=posting).delete()
        return Response({"is_bookmarked": saved})

    def get_queryset(self):
        queryset = dated_postings(self.as_of).order_by("-open_date", "id")
        if self.action in {"list", "retrieve"}:
            user = self.request.user
            saved = (
                Exists(JobBookmark.objects.filter(owner=user, job_posting=OuterRef("pk")))
                if user.is_authenticated else Value(False)
            )
            application = (
                Subquery(Application.objects.filter(owner=user, job_posting=OuterRef("pk"))
                         .order_by("-id").values("id")[:1])
                if user.is_authenticated else Value(None, output_field=Application._meta.pk)
            )
            queryset = queryset.annotate(is_bookmarked=saved, application_id=application)
        # Query parameters describe the collection, not the identity of a detail.
        if self.action != "list":
            return queryset
        if self.request.query_params.get("saved") == "1":
            if not self.request.user.is_authenticated:
                raise NotAuthenticated()
            queryset = queryset.filter(is_bookmarked=True)
        status = self.request.query_params.get("status", "").strip()
        if status:
            if status not in {"open", "upcoming", "closed", "unknown"}:
                raise serializers.ValidationError({
                    "status": "open, upcoming, closed, unknown 중 하나를 입력하세요.",
                })
            queryset = queryset.filter(status=status)
        for field in ("region", "career", "job_category"):
            value = self.request.query_params.get(field, "").strip()
            if value:
                queryset = queryset.filter(**{f"{field}__icontains": value})
        return queryset


def normalize(value):
    return "".join(value.casefold().split())


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def recommendations(request):
    role = normalize(request.user.target_role)
    skills = {
        normalize(skill) for skill in request.user.skills
        if isinstance(skill, str) and normalize(skill)
    }
    analyses = ExperienceAnalysis.objects.filter(experience__owner=request.user)
    for tags in analyses.values_list("competency_tags", flat=True):
        skills.update(normalize(tag) for tag in tags if isinstance(tag, str) and normalize(tag))
    total_weight = 60 * bool(role) + 40 * bool(skills)
    if not total_weight:
        return Response({"results": [], "needs_profile": True})

    active_postings = dated_postings().filter(status="open")
    ranked = []
    for posting in active_postings:
        role_match = role and any(
            role in normalize(field) for field in (posting.title, posting.job_category)
        )
        matched = {
            normalize(keyword): keyword for keyword in posting.keywords
            if isinstance(keyword, str) and normalize(keyword) in skills
        }
        exact_score = 60 if role_match else 0
        if skills:
            exact_score += 40 * len(matched) / len(skills)
        if exact_score:
            ranked.append((exact_score, posting, sorted(matched.values()), role_match))

    ranked.sort(key=lambda item: (-item[0], item[1].deadline, item[1].pk))
    results = [
        {
            "id": posting.pk,
            "title": posting.title,
            "score": round(score * 100 / total_weight),
            "matched_keywords": matched,
            "matched_role": request.user.target_role if role_match else "",
        }
        for score, posting, matched, role_match in ranked[:5]
    ]
    return Response({"results": results, "needs_profile": False})
