from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Application, StageRecord


class ApplicationFlowTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_user(username="owner")
        cls.other = get_user_model().objects.create_user(username="other")
        cls.foreign = Application.objects.create(owner=cls.other, company="타인기업", role="개발")
        cls.foreign_stage = StageRecord.objects.create(application=cls.foreign, stage="document")

    def setUp(self):
        self.client.force_authenticate(self.owner)

    def test_application_and_stage_crud_and_parent_isolation(self):
        response = self.client.post("/api/v1/applications/", {
            "company": "검증기업", "role": "백엔드", "deadline": "2026-12-24",
            "status": "submitted", "owner": self.other.pk,
        }, format="json")
        self.assertEqual(response.status_code, 201)
        application = Application.objects.get(pk=response.data["id"])
        self.assertEqual(application.owner, self.owner)
        url = f"/api/v1/applications/{application.pk}/"
        stages = f"{url}stages/"
        response = self.client.get("/api/v1/applications/", {"status": "submitted"})
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertEqual(self.client.patch(url, {"status": "interview"}).status_code, 200)
        self.assertEqual(self.client.patch(url, {"status": "invalid"}).status_code, 400)
        self.assertEqual(self.client.post(stages, {"stage": "invalid"}).status_code, 400)
        response = self.client.post(stages, {
            "stage": "interview", "scheduled_at": "2026-12-22T10:00:00+09:00",
            "outcome": "pending", "memo": "면접 준비",
        }, format="json")
        self.assertEqual(response.status_code, 201)
        stage_id = response.data["id"]
        self.assertEqual(self.client.get(stages).data["count"], 1)
        detail = f"{stages}{stage_id}/"
        self.assertEqual(self.client.patch(detail, {"outcome": "pass"}).status_code, 200)
        self.assertEqual(self.client.get(detail).status_code, 405)
        self.assertEqual(
            self.client.patch(f"{stages}{self.foreign_stage.pk}/", {"outcome": "pass"}).status_code,
            404,
        )
        self.assertEqual(self.client.delete(detail).status_code, 204)
        StageRecord.objects.create(application=application, stage="final")
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(StageRecord.objects.filter(application_id=application.pk).exists())

    def test_other_owner_cannot_be_read_modified_or_given_stages(self):
        url = f"/api/v1/applications/{self.foreign.pk}/"
        for method, target, payload in [
            ("get", url, None), ("patch", url, {"company": "변조"}), ("delete", url, None),
            ("get", f"{url}stages/", None),
            ("post", f"{url}stages/", {"stage": "interview"}),
            ("patch", f"{url}stages/{self.foreign_stage.pk}/", {"outcome": "fail"}),
            ("delete", f"{url}stages/{self.foreign_stage.pk}/", None),
        ]:
            with self.subTest(method=method, target=target):
                self.assertEqual(getattr(self.client, method)(target, payload, format="json").status_code, 404)
        self.assertEqual(self.client.get("/api/v1/applications/").data["count"], 0)

    def test_unsupported_methods_and_anonymous_access(self):
        application = Application.objects.create(owner=self.owner, company="기업", role="개발")
        url = f"/api/v1/applications/{application.pk}/"
        self.assertEqual(self.client.put(url, {}).status_code, 405)
        self.assertEqual(self.client.delete(f"{url}stages/").status_code, 405)
        self.client.force_authenticate(user=None)
        for method, path, payload in [
            ("get", "/api/v1/applications/", None), ("get", url, None),
            ("post", f"{url}stages/", {"stage": "interview"}),
        ]:
            with self.subTest(method=method, path=path):
                response = getattr(self.client, method)(path, payload, format="json")
                self.assertEqual(response.status_code, 403)
                self.assertEqual(response.data["code"], "not_authenticated")
