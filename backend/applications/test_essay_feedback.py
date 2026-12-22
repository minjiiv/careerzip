from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from insights.gms import AIServiceError, AITimeout
from .models import Application, Essay

DRAFT = "팀 프로젝트에서 일정이 밀렸습니다. 저는 매일 회의를 열어 할 일을 나눴습니다. 그 결과 기한 안에 발표를 마쳤습니다."


class EssayFeedbackAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_user(username="feedback-owner")
        cls.other = get_user_model().objects.create_user(username="feedback-other")
        cls.application = Application.objects.create(owner=cls.owner, company="에이씨", role="개발", values="협업")
        cls.essay = Essay.objects.create(application=cls.application, question="협업 경험을 쓰세요", draft="저장한 초안")
        cls.foreign = Essay.objects.create(
            application=Application.objects.create(owner=cls.other, company="비공개", role="개발"),
            question="타인 문항",
        )

    def setUp(self):
        self.client.force_authenticate(self.owner)
        self.url = f"/api/v1/applications/{self.application.pk}/essay-feedback/"

    def result(self, **changes):
        result = {
            "summary": "문항 의도에 맞게 경험을 골랐어요.",
            "strengths": ["상황과 행동이 드러남"],
            "improvements": [{"issue": "결과가 짧음", "suggestion": "발표 뒤 받은 반응을 덧붙이세요."}],
            "rewrites": [{"before": "저는 매일 회의를 열어 할 일을 나눴습니다.", "after": "저는 매일 10분 회의로 할 일을 다시 나눴습니다."}],
        }
        result.update(changes)
        return result

    def post(self, **data):
        return self.client.post(self.url, {"essay_id": self.essay.pk, "draft": DRAFT, **data}, format="json")

    @patch("applications.ai.generate_json")
    def test_feedback_uses_unsaved_draft_and_saved_question_without_saving(self, generate):
        generate.return_value = self.result()
        response = self.post()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, self.result())
        payload = generate.call_args.args[1]
        self.assertEqual(payload, {
            "company": "에이씨", "role": "개발", "values": "협업", "question": "협업 경험을 쓰세요", "draft": DRAFT,
        })
        self.essay.refresh_from_db()
        self.assertEqual(self.essay.draft, "저장한 초안")

    @patch("applications.ai.generate_json")
    def test_rewrites_not_found_in_draft_or_unchanged_are_dropped(self, generate):
        generate.return_value = self.result(rewrites=[
            {"before": "지어낸 문장입니다.", "after": "고친 문장"},
            {"before": "그 결과 기한 안에  발표를 마쳤습니다.", "after": "그 결과 기한 안에 발표를 마쳤습니다."},
            {"before": " 그 결과 기한 안에 발표를 마쳤습니다. ", "after": "그 결과 기한보다 이틀 먼저 마쳤습니다."},
        ][:2])
        self.assertEqual(self.post().data["rewrites"], [])
        generate.return_value = self.result(rewrites=[
            {"before": " 그 결과 기한 안에 발표를 마쳤습니다. ", "after": "그 결과 기한 안에 발표를 무사히 마쳤습니다."},
        ])
        self.assertEqual(self.post().data["rewrites"], [{
            "before": "그 결과 기한 안에 발표를 마쳤습니다.", "after": "그 결과 기한 안에 발표를 무사히 마쳤습니다.",
        }])

    @patch("applications.ai.generate_json")
    def test_malformed_ai_results_are_502(self, generate):
        for bad in (
            {"summary": "요약"},
            self.result(extra="x"),
            self.result(summary=" "),
            self.result(strengths=[]),
            self.result(strengths=["a", "b", "c", "d"]),
            self.result(improvements=[]),
            self.result(improvements=[{"issue": "문제"}]),
            self.result(rewrites=[{"before": "저는", "after": "나는"}] * 3),
            self.result(rewrites="없음"),
            self.result(strengths=[1]),
        ):
            with self.subTest(bad=bad):
                generate.return_value = bad
                self.assertEqual(self.post().status_code, 502)

    @patch("applications.ai.generate_json")
    def test_invalid_requests_are_400_without_external_call(self, generate):
        for data in ({"draft": ""}, {"draft": "짧은 초안"}, {"draft": "가" * 5001}, {"essay_id": "x"}):
            with self.subTest(data=data):
                self.assertEqual(self.post(**data).status_code, 400)
        response = self.client.post(self.url, {"essay_id": self.essay.pk}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.post(draft="짧은 초안").data["draft"], ["초안을 20자 이상 써 주세요."])
        generate.assert_not_called()

    @patch("applications.ai.generate_json")
    def test_owner_scope_authentication_methods_and_csrf(self, generate):
        generate.return_value = self.result()
        self.assertEqual(self.post(essay_id=self.foreign.pk).status_code, 404)
        foreign_url = f"/api/v1/applications/{self.foreign.application.pk}/essay-feedback/"
        response = self.client.post(foreign_url, {"essay_id": self.foreign.pk, "draft": DRAFT}, format="json")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.client.get(self.url).status_code, 405)
        self.client.force_authenticate(None)
        self.assertEqual(self.post().status_code, 403)
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.owner)
        response = client.post(self.url, {"essay_id": self.essay.pk, "draft": DRAFT}, format="json")
        self.assertEqual(response.status_code, 403)
        generate.assert_not_called()

    @patch("applications.ai.generate_json")
    def test_timeout_and_external_errors_keep_saved_draft(self, generate):
        for error, status in ((AITimeout(), 504), (AIServiceError(), 502)):
            with self.subTest(status=status):
                generate.side_effect = error
                self.assertEqual(self.post().status_code, status)
                self.essay.refresh_from_db()
                self.assertEqual(self.essay.draft, "저장한 초안")

    @override_settings(GMS_API_KEY="", GMS_MODEL="")
    def test_unconfigured_ai_is_502(self):
        response = self.post()
        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.data["code"], "ai_not_configured")
