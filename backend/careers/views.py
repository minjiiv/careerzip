from django.utils import timezone
from rest_framework import filters, serializers, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import JobPosting


class JobPostingSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobPosting
        fields = (
            "id", "source", "title", "organization", "job_category", "region",
            "career", "open_date", "deadline", "source_url", "keywords",
        )


class JobPostingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = JobPosting.objects.order_by("-open_date", "id")
    serializer_class = JobPostingSerializer
    permission_classes = [AllowAny]
    filter_backends = [filters.SearchFilter]
    search_fields = ["title", "organization", "job_category", "region"]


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
    total_weight = 60 * bool(role) + 40 * bool(skills)
    if not total_weight:
        return Response({"results": [], "needs_profile": True})

    today = timezone.localdate()
    active_postings = JobPosting.objects.filter(open_date__lte=today, deadline__gte=today)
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
