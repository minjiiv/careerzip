from datetime import date
from unittest.mock import patch

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from experiences.models import Experience
from insights.gms import AITimeout

from .models import Application, InterviewNote, InterviewQuestionSet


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


class InterviewQuestionTests(APITestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(username="question-owner")
        self.other = get_user_model().objects.create_user(username="question-other")
        self.application = Application.objects.create(owner=self.owner, company="예시기업", role="백엔드 개발")
        self.own_experience = Experience.objects.create(
            owner=self.owner, title="팀 프로젝트", category="project", started_on=date(2026, 12, 21),
            description="API를 구현했습니다.",
        )
        self.other_experience = Experience.objects.create(
            owner=self.other, title="다른 사람의 경험", category="project", started_on=date(2026, 12, 21),
        )
        self.url = f"/api/v1/applications/{self.application.pk}/interview-question-sets/"
        self.questions = [
            {"question": question, "follow_up": "어떤 기준으로 결정했나요?", "intent": "판단 기준 확인"}
            for question in ("담당한 API를 설명해 주세요.", "어떤 테스트를 만들었나요?", "팀과 어떻게 협업했나요?")
        ]

    @patch("applications.ai.generate_json")
    def test_saves_three_questions_and_only_sends_the_selected_experience(self, generate):
        generate.return_value = {"questions": self.questions}
        InterviewNote.objects.create(
            application=self.application, interview_date=date(2026, 12, 21), actual_questions="비공개 복기",
        )
        self.client.force_login(self.owner)
        payload = {"experience_ids": [self.own_experience.pk]}
        response = self.client.post(self.url, payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["questions"], self.questions)
        self.assertEqual(response.data["experience_ids"], payload["experience_ids"])
        sent = generate.call_args.args[1]
        self.assertEqual(sent["role"], "백엔드 개발")
        self.assertEqual([item["title"] for item in sent["experiences"]], [self.own_experience.title])
        self.assertNotIn("비공개 복기", str(sent))
        self.assertEqual(self.client.get(self.url).data["results"], [response.data])

        generate.side_effect = AITimeout()
        self.assertEqual(self.client.post(self.url, payload, format="json").status_code, 504)
        self.assertEqual(InterviewQuestionSet.objects.count(), 1)
        generate.side_effect = None
        generate.return_value = {"questions": [self.questions[0]] * 3}
        self.assertEqual(self.client.post(self.url, payload, format="json").status_code, 502)
        self.assertEqual(self.client.get(self.url).data["results"], [response.data])

    @patch("applications.ai.generate_json")
    def test_private_history_and_invalid_experience_selections_do_not_call_ai(self, generate):
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(
            self.client.post(self.url, {"experience_ids": [self.other_experience.pk]}, format="json").status_code,
            404,
        )
        self.client.force_login(self.owner)
        for ids in ([], [self.other_experience.pk], [self.own_experience.pk] * 2, list(range(1, 7))):
            with self.subTest(ids=ids):
                response = self.client.post(self.url, {"experience_ids": ids}, format="json")
                self.assertEqual(response.status_code, 400)
        generate.assert_not_called()
