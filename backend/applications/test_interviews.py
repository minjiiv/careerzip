from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Application, InterviewNote


class InterviewNoteTests(APITestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(username="note-owner")
        self.other = get_user_model().objects.create_user(username="note-other")
        self.application = Application.objects.create(owner=self.owner, company="예시기업", role="개발")
        self.url = f"/api/v1/applications/{self.application.pk}/interview-notes/"
        self.payload = {
            "interview_date": "2026-12-21",
            "actual_questions": "담당한 기능을 설명해 주세요.",
            "answers": "기능을 구현하고 테스트했습니다.",
            "strengths": "사례를 제시했습니다.",
            "improvements": "결과를 수치로 설명합니다.",
        }

    def test_owner_can_create_list_read_update_and_delete(self):
        self.client.force_login(self.owner)
        create = self.client.post(self.url, self.payload, format="json")
        self.assertEqual(create.status_code, 201)
        identifier = create.data["id"]
        detail = f"{self.url}{identifier}/"
        self.assertEqual(self.client.get(self.url).data["results"], [create.data])
        self.assertEqual(self.client.get(detail).data, create.data)
        change = self.client.patch(detail, {"improvements": "정리한 실적을 준비합니다."}, format="json")
        self.assertEqual(change.status_code, 200)
        self.assertEqual(change.data["answers"], self.payload["answers"])
        self.assertEqual(change.data["improvements"], "정리한 실적을 준비합니다.")
        self.assertEqual(self.client.delete(detail).status_code, 204)
        self.assertEqual(self.client.get(detail).status_code, 404)

    def test_notes_are_private_and_scoped_to_the_parent_application(self):
        note = InterviewNote.objects.create(application=self.application, **self.payload)
        detail = f"{self.url}{note.pk}/"
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(self.client.post(self.url, self.payload).status_code, 404)
        for method in ("get", "patch", "delete"):
            self.assertEqual(getattr(self.client, method)(detail).status_code, 404)
        self.client.force_login(self.owner)
        second = Application.objects.create(owner=self.owner, company="다른기업", role="데이터")
        self.assertEqual(
            self.client.get(f"/api/v1/applications/{second.pk}/interview-notes/{note.pk}/").status_code,
            404,
        )
        self.assertEqual(self.client.post(self.url, {"interview_date": "invalid"}).status_code, 400)
        self.application.delete()
        self.assertFalse(InterviewNote.objects.filter(pk=note.pk).exists())
