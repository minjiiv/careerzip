"""Cross-app contracts owned by Hyeonju and read-only collection verification."""
from datetime import timedelta
from io import StringIO
import json
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from applications.models import Application, StageRecord
from careers.models import JobPosting
from experiences.models import Experience
from .models import Comment


class OwnerIntegrationTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_user(username="private-owner")
        cls.staff = get_user_model().objects.create_user(username="private-staff", is_staff=True)
        cls.experience = Experience.objects.create(
            owner=cls.owner, title="비공개 경험", category="project", started_on=timezone.localdate(),
        )
        cls.application = Application.objects.create(owner=cls.owner, company="비공개 기업", role="개발")
        cls.stage = StageRecord.objects.create(application=cls.application, stage="interview")
        cls.job = JobPosting.objects.create(
            source="integration-test", provider_id="1", title="연계 공고", organization="연계 기업",
            job_category="개발", open_date=timezone.localdate(),
            deadline=timezone.localdate() + timedelta(days=3), fetched_at=timezone.now(),
        )

    def test_session_flow_connects_profile_job_experience_application_and_public_post(self):
        client = APIClient(enforce_csrf_checks=True)
        credentials = {"username": "integration-member", "password": "CareerZip!2026-long"}
        token = client.get("/api/v1/auth/csrf/").data["csrfToken"]
        response = client.post("/api/v1/auth/signup/", credentials, format="json", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(client.post("/api/v1/auth/login/", credentials, format="json", HTTP_X_CSRFTOKEN=token).status_code, 200)
        token = client.cookies["csrftoken"].value

        def write(method, url, data=None):
            return getattr(client, method)(url, data, format="json", HTTP_X_CSRFTOKEN=token)

        self.assertEqual(write("patch", "/api/v1/profile/", {"target_role": "개발"}).status_code, 200)
        recommendations = client.get("/api/v1/job-posting-recommendations/")
        self.assertEqual(recommendations.status_code, 200)
        self.assertEqual([item["id"] for item in recommendations.data["results"]], [self.job.pk])
        experience = write("post", "/api/v1/experiences/", {
            "title": "연계 경험", "category": "project", "started_on": timezone.localdate().isoformat(),
            "keywords": ["협업"],
        })
        self.assertEqual(experience.status_code, 201)
        self.assertEqual(client.get("/api/v1/experiences/", {"q": "협업"}).data["count"], 1)
        application = write("post", "/api/v1/applications/", {
            "company": self.job.organization, "role": self.job.job_category, "job_posting_id": self.job.pk,
        })
        self.assertEqual(application.status_code, 201)
        app_url = f'/api/v1/applications/{application.data["id"]}/'
        stage = write("post", app_url + "stages/", {"stage": "interview", "outcome": "pending"})
        self.assertEqual(stage.status_code, 201)
        stage_url = f'{app_url}stages/{stage.data["id"]}/'
        self.assertEqual(write("patch", stage_url, {"outcome": "pass"}).status_code, 200)
        post = write("post", "/api/v1/posts/", {"title": "공개 후기", "category": "review", "body": "공개 내용"})
        self.assertEqual(post.status_code, 201)
        post_url = f'/api/v1/posts/{post.data["id"]}/'
        self.assertEqual(write("post", post_url + "comments/", {"body": "공개 댓글"}).status_code, 201)
        guest = APIClient()
        self.assertEqual(guest.get(post_url).status_code, 200)
        self.assertEqual(set(guest.get(post_url).data["author"]), {"id", "username"})
        self.assertEqual(guest.get(app_url).status_code, 403)
        self.assertEqual(write("delete", stage_url).status_code, 204)
        self.assertEqual(write("delete", app_url).status_code, 204)
        self.assertEqual(write("delete", f'/api/v1/experiences/{experience.data["id"]}/').status_code, 204)
        self.assertEqual(write("delete", post_url).status_code, 204)
        self.assertFalse(Comment.objects.filter(post_id=post.data["id"]).exists())
        self.assertEqual(write("post", "/api/v1/auth/logout/").status_code, 204)
        self.assertEqual(client.get("/api/v1/profile/").status_code, 403)

    def test_staff_has_no_override_for_private_experiences_applications_or_stages(self):
        self.client.force_authenticate(self.staff)
        for resource in ("experiences", "applications"):
            self.assertEqual(self.client.get(f"/api/v1/{resource}/").data["count"], 0)
        for url in (
            f"/api/v1/experiences/{self.experience.pk}/",
            f"/api/v1/applications/{self.application.pk}/",
            f"/api/v1/applications/{self.application.pk}/stages/{self.stage.pk}/",
        ):
            for method in ("patch", "delete"):
                self.assertEqual(getattr(self.client, method)(url, {}, format="json").status_code, 404)
        self.assertEqual(self.client.get(f"/api/v1/experiences/{self.experience.pk}/").status_code, 404)
        self.assertEqual(self.client.get(f"/api/v1/applications/{self.application.pk}/stages/").status_code, 404)
        self.assertEqual(self.client.get("/api/v1/profile/").data["id"], self.staff.pk)

    def test_job_deletion_preserves_application_and_invalid_job_id_returns_400(self):
        self.client.force_authenticate(self.owner)
        payload = {"company": "지원 기업", "role": "개발", "job_posting_id": self.job.pk}
        response = self.client.post("/api/v1/applications/", payload, format="json")
        self.assertEqual(response.status_code, 201)
        application = Application.objects.get(pk=response.data["id"])
        stage = StageRecord.objects.create(application=application, stage="document")
        self.job.delete()
        application.refresh_from_db()
        self.assertIsNone(application.job_posting_id)
        self.assertTrue(StageRecord.objects.filter(pk=stage.pk).exists())
        response = self.client.post("/api/v1/applications/", payload, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("job_posting_id", response.data)

    def test_auth_resource_and_nested_methods_follow_contract(self):
        self.client.force_authenticate(self.owner)
        for method, url in (
            ("get", "/api/v1/auth/signup/"), ("get", "/api/v1/auth/login/"),
            ("get", "/api/v1/auth/logout/"), ("post", "/api/v1/auth/csrf/"),
            ("put", "/api/v1/profile/"), ("delete", "/api/v1/experiences/"),
            ("patch", "/api/v1/applications/"), ("post", "/api/v1/job-postings/"),
            ("post", "/api/v1/job-posting-recommendations/"),
            ("get", f"/api/v1/applications/{self.application.pk}/stages/{self.stage.pk}/"),
            ("put", f"/api/v1/applications/{self.application.pk}/stages/{self.stage.pk}/"),
        ):
            with self.subTest(method=method, url=url):
                self.assertEqual(getattr(self.client, method)(url, {}, format="json").status_code, 405)
        for url in ("/api/v1/posts/", "/api/v1/job-postings/", "/api/v1/experiences/"):
            self.assertEqual(self.client.head(url).status_code, 200)


class CollectedPostingsChecks(APITestCase):
    def test_existing_snapshot_imports_500_plus_unique_alio_postings_on_empty_db(self):
        path = Path(__file__).resolve().parents[2] / "data/job_postings_partial.json"
        rows = json.loads(path.read_text(encoding="utf-8"))
        alio = [row for row in rows if row["source"] == "alio"]
        self.assertGreaterEqual(len(alio), 500)
        self.assertEqual(len({(row["source"], row["provider_id"]) for row in alio}), len(alio))
        self.assertFalse(all("model" in row and "fields" in row for row in rows))
        self.assertEqual(JobPosting.objects.count(), 0)
        call_command("import_job_postings", path, source="alio", stdout=StringIO())
        self.assertEqual(JobPosting.objects.count(), len(alio))
        self.assertEqual(self.client.get("/api/v1/job-postings/").data["count"], len(alio))
        first = JobPosting.objects.first()
        detail = self.client.get(f"/api/v1/job-postings/{first.pk}/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["source_url"], first.source_url)
