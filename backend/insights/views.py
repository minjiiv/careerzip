from collections import Counter
from datetime import timedelta

from django.db.models import Count, F
from django.utils import timezone
from rest_framework import generics, serializers, status as http_status
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from applications.models import Application, EssayExperience, StageRecord
from experiences.models import ExperienceAnalysis
from .models import StrategyReport
from .reports import recommend_priorities, report_metrics


def dashboard_metrics(owner):
    applications = Application.objects.filter(owner=owner)
    status = Application.Status
    current_counts = {
        row["status"]: row["count"]
        for row in applications.values("status").annotate(count=Count("pk")).order_by()
    }
    in_progress = (status.SUBMITTED, status.DOCUMENT, status.WRITTEN, status.INTERVIEW)
    role_counts = list(
        applications.values("role").annotate(count=Count("pk")).order_by("-count", "role")
    )

    outcome = StageRecord.Outcome
    resolved = StageRecord.objects.filter(
        application__in=applications, outcome__in=(outcome.PASS, outcome.FAIL),
    )
    outcome_counts = {
        (row["stage"], row["outcome"]): row["count"]
        for row in resolved.values("stage", "outcome").annotate(count=Count("pk")).order_by()
    }
    stage_rates = {}
    for stage in StageRecord.Stage.values:
        passed = outcome_counts.get((stage, outcome.PASS), 0)
        decided = passed + outcome_counts.get((stage, outcome.FAIL), 0)
        stage_rates[stage] = {"passed": passed, "decided": decided}

    skill_counts = Counter()
    for tags in ExperienceAnalysis.objects.filter(experience__owner=owner).values_list(
        "competency_tags", flat=True,
    ).iterator():
        skill_counts.update({tag.strip() for tag in tags if isinstance(tag, str) and tag.strip()})
    skills = [
        {"name": name, "count": count}
        for name, count in sorted(skill_counts.items(), key=lambda item: (-item[1], item[0]))
    ]
    experience_usage = list(
        EssayExperience.objects.filter(essay__application__in=applications, experience__owner=owner)
        .values("experience_id", title=F("experience__title"))
        .annotate(count=Count("pk"))
        .order_by("-count", "title", "experience_id")
    )

    today = timezone.localdate()
    upcoming = list(
        applications.filter(
            status__in=(status.PLANNED, *in_progress),
            deadline__range=(today, today + timedelta(days=7)),
        )
        .order_by("deadline", "pk")
        .values("id", "company", "role", "status", "deadline")
    )
    return {
        "totals": {
            "applications": sum(current_counts.values()),
            "in_progress": sum(current_counts.get(key, 0) for key in in_progress),
        },
        "stage_counts": {key: current_counts.get(key, 0) for key in status.values},
        "stage_rates": stage_rates,
        "role_counts": role_counts,
        "skills": skills,
        "experience_usage": experience_usage,
        "upcoming": upcoming,
    }


@api_view(["GET"])
def dashboard(request):
    return Response(dashboard_metrics(request.user))


class StrategyReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = StrategyReport
        fields = ("id", "metrics", "advice", "created_at")
        read_only_fields = fields


class StrategyReportListCreate(generics.ListCreateAPIView):
    serializer_class = StrategyReportSerializer

    def get_queryset(self):
        return StrategyReport.objects.filter(owner=self.request.user).order_by("-created_at", "-pk")

    def create(self, request, *args, **kwargs):
        if not isinstance(request.data, dict) or request.data:
            raise ValidationError({"detail": "저장된 내 지원 기록으로만 리포트를 생성합니다."})
        metrics = report_metrics(dashboard_metrics(request.user))
        if not metrics["totals"]["applications"]:
            raise ValidationError({"detail": "지원 기록을 한 건 이상 추가한 뒤 리포트를 생성해 주세요."})
        advice = recommend_priorities(metrics)
        report = StrategyReport.objects.create(owner=request.user, metrics=metrics, advice=advice)
        return Response(self.get_serializer(report).data, status=http_status.HTTP_201_CREATED)
