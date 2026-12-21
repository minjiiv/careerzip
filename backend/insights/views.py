from collections import Counter
from datetime import timedelta

from django.db.models import Count, F
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response

from applications.models import Application, EssayExperience, StageRecord
from experiences.models import ExperienceAnalysis


@api_view(["GET"])
def dashboard(request):
    applications = Application.objects.filter(owner=request.user)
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
    for tags in ExperienceAnalysis.objects.filter(experience__owner=request.user).values_list(
        "competency_tags", flat=True,
    ).iterator():
        skill_counts.update({tag.strip() for tag in tags if isinstance(tag, str) and tag.strip()})
    skills = [
        {"name": name, "count": count}
        for name, count in sorted(skill_counts.items(), key=lambda item: (-item[1], item[0]))
    ]
    experience_usage = list(
        EssayExperience.objects.filter(essay__application__in=applications, experience__owner=request.user)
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
    return Response({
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
    })
