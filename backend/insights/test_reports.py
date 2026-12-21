from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APITestCase

from applications.models import Application, StageRecord
from insights.gms import AITimeout
from .models import StrategyReport


class StrategyReportTests(APITestCase):
    url = "/api/v1/strategy-reports/"
    priorities = ["check_deadlines", "interview", "prepare_essays"]

    def setUp(self):
        self.owner = get_user_model().objects.create_user(username="report-owner")
        self.other = get_user_model().objects.create_user(username="report-other")
        self.application = Application.objects.create(
            owner=self.owner, company="비공개 회사명", role="개인 지원 직무",
            status="interview", deadline=timezone.localdate(),
        )
        StageRecord.objects.create(application=self.application, stage="interview", outcome="pass", memo="비공개 메모")
        StageRecord.objects.create(application=self.application, stage="interview", outcome="pending")
        outside = Application.objects.create(owner=self.other, company="다른 회원", role="개발")
        StageRecord.objects.create(application=outside, stage="interview", outcome="fail")

    @patch("insights.reports.generate_json")
    def test_report_uses_private_aggregates_and_persists_a_snapshot(self, generate):
        generate.return_value = {"priority_keys": self.priorities}
        self.client.force_login(self.owner)
        response = self.client.post(self.url, {}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["metrics"]["totals"], {"applications": 1, "in_progress": 1})
        rates = response.data["metrics"]["stage_rates"]
        self.assertEqual(rates["interview"], {"passed": 1, "decided": 1})
        self.assertEqual(rates["document"], {"passed": 0, "decided": 0})
        self.assertEqual(response.data["advice"][1]["evidence"], "면접 결과 확정 1건 중 합격 1건")
        payload = generate.call_args.args[1]
        self.assertEqual(set(payload), {"metrics", "available_actions"})
        self.assertNotIn("비공개", str(payload))
        self.assertNotIn("document", payload["available_actions"])

        self.application.delete()
        self.assertEqual(self.client.get(self.url).data["results"], [response.data])
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.url).data["results"], [])

    @patch("insights.reports.generate_json")
    def test_rejects_empty_or_invalid_results_and_preserves_history(self, generate):
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.post(self.url, {"metrics": {}}, format="json").status_code, 400)
        generate.assert_not_called()

        generate.return_value = {"priority_keys": self.priorities}
        previous = self.client.post(self.url, {}, format="json")
        self.assertEqual(previous.status_code, 201)
        generate.return_value = {"priority_keys": ["document", "record_results", "review_roles"]}
        self.assertEqual(self.client.post(self.url, {}, format="json").status_code, 502)
        generate.side_effect = AITimeout()
        self.assertEqual(self.client.post(self.url, {}, format="json").status_code, 504)
        self.assertEqual(StrategyReport.objects.count(), 1)
        self.assertEqual(self.client.get(self.url).data["results"], [previous.data])

        generate.reset_mock()
        self.application.delete()
        self.assertEqual(self.client.post(self.url, {}, format="json").status_code, 400)
        generate.assert_not_called()
