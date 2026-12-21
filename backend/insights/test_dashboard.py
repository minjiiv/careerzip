from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from applications.models import Application, Essay, StageRecord
from experiences.models import Experience, ExperienceAnalysis


class DashboardTests(APITestCase):
    url = "/api/v1/dashboard/"
    today = date(2026, 12, 21)

    def setUp(self):
        self.owner = get_user_model().objects.create_user(username="dashboard-owner")
        self.other = get_user_model().objects.create_user(username="dashboard-other")

    def test_authentication_and_empty_dashboard(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["code"], "not_authenticated")

        self.client.force_login(self.owner)
        result = self.client.get(self.url).data
        self.assertEqual(result["totals"], {"applications": 0, "in_progress": 0})
        self.assertEqual(result["stage_rates"]["document"], {"passed": 0, "decided": 0})
        for key in ("upcoming", "role_counts", "skills", "experience_usage"):
            self.assertEqual(result[key], [])

    @patch("insights.views.timezone.localdate", return_value=today)
    def test_aggregates_owner_records_and_limits_upcoming_deadlines(self, _localdate):
        self.client.force_login(self.owner)
        planned = self.application("오늘 마감", "planned", 0)
        ongoing = self.application("일주일 뒤", "interview", 7)
        self.application("8일 뒤", "submitted", 8)
        self.application("어제 마감", "planned", -1)
        self.application("종료된 지원", "accepted", 0)
        foreign_application = self.application("다른 계정", "interview", 0, owner=self.other)
        for parent, outcome in (
            (planned, "pass"), (ongoing, "fail"), (ongoing, "pending"), (foreign_application, "pass"),
        ):
            StageRecord.objects.create(application=parent, stage="document", outcome=outcome)
        StageRecord.objects.create(application=ongoing, stage="interview", outcome="pending")

        used = self.experience(self.owner, "대시보드 개발", ["협업", "협업", "분석"])
        self.experience(self.owner, "기획", ["협업"])
        foreign_experience = self.experience(self.other, "다른 계정의 경험", ["비공개 역량"])
        first = Essay.objects.create(application=planned, question="첫 문항")
        second = Essay.objects.create(application=ongoing, question="둘째 문항")
        foreign_essay = Essay.objects.create(application=foreign_application, question="다른 계정")
        first.experiences.add(used, foreign_experience)
        second.experiences.add(used)
        foreign_essay.experiences.add(used)

        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["totals"], {"applications": 5, "in_progress": 2})
        self.assertEqual(result["stage_counts"]["planned"], 2)
        self.assertEqual(result["stage_rates"]["document"], {"passed": 1, "decided": 2})
        self.assertEqual(result["stage_rates"]["interview"], {"passed": 0, "decided": 0})
        self.assertEqual(result["role_counts"], [{"role": "개발", "count": 5}])
        self.assertEqual(result["skills"], [{"name": "협업", "count": 2}, {"name": "분석", "count": 1}])
        self.assertEqual(result["experience_usage"], [{"experience_id": used.id, "title": used.title, "count": 2}])
        self.assertEqual([record["id"] for record in result["upcoming"]], [planned.id, ongoing.id])

    def application(self, company, status, days, owner=None):
        return Application.objects.create(
            owner=owner or self.owner, company=company, role="개발", status=status,
            deadline=self.today + timedelta(days=days),
        )

    def experience(self, owner, title, skills):
        experience = Experience.objects.create(
            owner=owner, title=title, category="project", started_on=self.today,
        )
        ExperienceAnalysis.objects.create(experience=experience, competency_tags=skills)
        return experience
