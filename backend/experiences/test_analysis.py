from copy import deepcopy
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from insights.gms import AIServiceError, AITimeout
from .models import Experience, ExperienceAnalysis


STAR = {
    "situation": "프로젝트 요구사항을 정리했다.", "task": "일정 조율을 맡았다.",
    "action": "팀원과 역할을 나눴다.", "result": "계획한 기능을 시연했다.",
    "competency_tags": ["협업"], "strengths": ["소통"], "gaps": ["기여 범위 확인 필요"],
}


class AnalysisAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_user(username="star-owner")
        cls.other = get_user_model().objects.create_user(username="star-staff", is_staff=True)
        cls.experience = Experience.objects.create(
            owner=cls.owner, title="팀 프로젝트", category="project", role="일정 조율",
            started_on=timezone.localdate(), description="요구사항을 정리하고 팀원과 역할을 나눴다.",
            outcomes="계획한 기능을 시연했다.",
        )

    def setUp(self):
        self.client.force_authenticate(self.owner)
        self.url = f"/api/v1/experiences/{self.experience.pk}/analysis/"

    @patch("experiences.ai.generate_json", return_value=STAR)
    def test_first_generation_read_edit_and_regeneration_follow_status_contract(self, generate):
        self.assertEqual(self.client.get(self.url).status_code, 404)
        response = self.client.post(self.url, {}, format="json")
        self.assertEqual(response.status_code, 201)
        original_id = response.data["id"]
        self.assertEqual(response.data["experience_id"], self.experience.pk)
        self.assertEqual(response.data["competency_tags"], ["협업"])
        self.assertEqual(self.client.get(self.url).data, response.data)
        edited = self.client.patch(self.url, {"result": "사용자가 확인한 성과", "competency_tags": ["문제해결"]}, format="json")
        self.assertEqual(edited.status_code, 200)
        self.assertEqual(edited.data["result"], "사용자가 확인한 성과")
        self.assertEqual(self.client.get("/api/v1/experiences/", {"competency": "문제해결"}).data["count"], 1)
        regenerated = self.client.post(self.url, {}, format="json")
        self.assertEqual(regenerated.status_code, 200)
        self.assertEqual(regenerated.data["id"], original_id)
        self.assertEqual(ExperienceAnalysis.objects.count(), 1)
        payload = generate.call_args.args[1]
        self.assertNotIn("owner", payload)
        self.assertNotIn("username", payload)
        self.assertNotIn("organization", payload)
        self.assertEqual(payload["outcomes"], self.experience.outcomes)

    @patch("experiences.ai.generate_json")
    def test_failed_generation_and_regeneration_preserve_user_edited_analysis(self, generate):
        for error, expected in ((AIServiceError(), 502), (AITimeout(), 504)):
            generate.side_effect = error
            response = self.client.post(self.url, {}, format="json")
            self.assertEqual(response.status_code, expected)
            self.assertFalse(ExperienceAnalysis.objects.exists())
        analysis = ExperienceAnalysis.objects.create(experience=self.experience, **{**STAR, "result": "사용자 수정"})
        before = self.client.get(self.url).data
        for error, expected in ((AIServiceError(), 502), (AITimeout(), 504)):
            generate.side_effect = error
            self.assertEqual(self.client.post(self.url, {}, format="json").status_code, expected)
            self.assertEqual(self.client.get(self.url).data, before)
        analysis.refresh_from_db()
        self.assertEqual(analysis.result, "사용자 수정")

    @patch("experiences.ai.generate_json")
    def test_bad_output_schema_cannot_create_or_overwrite_analysis(self, generate):
        analysis = ExperienceAnalysis.objects.create(experience=self.experience, **STAR)
        before = self.client.get(self.url).data
        for invalid in ({}, {**STAR, "result": 123}, {**STAR, "action": " "}, {**STAR, "gaps": "bad"},
                        {**STAR, "competency_tags": [True]}, {**STAR, "strengths": ["x"] * 21}, {**STAR, "owner_id": self.other.pk}):
            generate.return_value = deepcopy(invalid)
            self.assertEqual(self.client.post(self.url, {}, format="json").status_code, 502)
            self.assertEqual(self.client.get(self.url).data, before)
        analysis.refresh_from_db()
        self.assertEqual(analysis.result, STAR["result"])

    @patch("experiences.ai.generate_json")
    def test_owner_scope_authentication_methods_and_input_validation(self, generate):
        self.client.force_authenticate(self.other)
        for method in ("get", "post", "patch"):
            self.assertEqual(getattr(self.client, method)(self.url, {}, format="json").status_code, 404)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_authenticate(self.owner)
        for method in ("put", "delete"):
            self.assertEqual(getattr(self.client, method)(self.url, {}, format="json").status_code, 405)
        self.assertEqual(self.client.post(self.url, {"result": "사용자 원문 대체"}, format="json").status_code, 400)
        self.assertEqual(self.client.post(self.url, [], format="json").status_code, 400)
        self.assertEqual(self.client.patch(self.url, {}, format="json").status_code, 404)
        generate.assert_not_called()

    def test_patch_validation_and_read_only_identity(self):
        analysis = ExperienceAnalysis.objects.create(experience=self.experience, **STAR)
        for payload in ({"result": ""}, {"gaps": "not an array"}):
            self.assertEqual(self.client.patch(self.url, payload, format="json").status_code, 400)
        response = self.client.patch(self.url, {"experience_id": 999999, "id": 999999, "result": "수정"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], analysis.pk)
        self.assertEqual(response.data["experience_id"], self.experience.pk)

    @patch("experiences.ai.generate_json")
    def test_session_writes_require_csrf_before_any_ai_call(self, generate):
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.owner)
        for method in ("post", "patch"):
            response = getattr(client, method)(self.url, {}, format="json")
            self.assertEqual(response.status_code, 403)
            self.assertEqual(response.data["code"], "csrf_failed")
        generate.assert_not_called()
