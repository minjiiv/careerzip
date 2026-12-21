from copy import deepcopy
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from experiences.models import Experience
from insights.gms import AIServiceError, AITimeout
from .models import Application, Essay, EssayExperience


class EssayAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_user(username="essay-owner")
        cls.staff = get_user_model().objects.create_user(username="essay-staff", is_staff=True)
        cls.application = Application.objects.create(owner=cls.owner, company=" AC ME ", role="개발", values="협업")
        cls.other_application = Application.objects.create(owner=cls.owner, company="acme", role="개발")
        cls.foreign_application = Application.objects.create(owner=cls.staff, company="ACME", role="개발")
        cls.first = cls.experience(cls.owner, "협업 경험", ["협업"])
        cls.second = cls.experience(cls.owner, "개발 경험", ["Python"])
        cls.foreign = cls.experience(cls.staff, "타인 비공개 경험", ["협업"])
        cls.essay = Essay.objects.create(application=cls.application, question="협업 경험을 설명하세요", draft="저장한 초안")
        cls.other_essay = Essay.objects.create(application=cls.other_application, question="다른 문항")
        cls.foreign_essay = Essay.objects.create(application=cls.foreign_application, question="타인 문항")

    @classmethod
    def experience(cls, owner, title, keywords):
        return Experience.objects.create(
            owner=owner, title=title, keywords=keywords, category="project", started_on=timezone.localdate(),
            description="실제 행동 설명", outcomes="관측된 결과",
        )

    def setUp(self):
        self.client.force_authenticate(self.owner)
        self.base = f"/api/v1/applications/{self.application.pk}/"
        self.url = self.base + f"essays/{self.essay.pk}/"
        self.match_url = self.base + "essay-matches/"

    def result(self, *experiences):
        return {"required_skills": ["협업"], "matches": [{
            "experience_id": experience.pk, "reason": "문항의 협업 역량과 연결됨",
            "direction": "실제로 수행한 역할을 설명", "keywords": ["협업"],
        } for experience in experiences]}

    def test_crud_stores_question_draft_and_only_owner_experience_links(self):
        response = self.client.post(self.base + "essays/", {
            "question": "새 문항", "draft": "초안", "experience_ids": [self.first.pk],
            "application": self.foreign_application.pk, "owner": self.staff.pk,
        }, format="json")
        self.assertEqual(response.status_code, 201)
        created = Essay.objects.get(pk=response.data["id"])
        self.assertEqual(created.application, self.application)
        self.assertEqual(response.data["experience_ids"], [self.first.pk])
        detail_url = self.base + f"essays/{created.pk}/"
        self.assertEqual(self.client.get(detail_url).status_code, 200)
        self.assertEqual(self.client.get(self.base + "essays/").data["count"], 2)
        response = self.client.patch(detail_url, {"draft": "수정 초안"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["experience_ids"], [self.first.pk])
        response = self.client.patch(detail_url, {"experience_ids": [self.second.pk]}, format="json")
        self.assertEqual(response.data["experience_ids"], [self.second.pk])
        response = self.client.patch(detail_url, {"experience_ids": []}, format="json")
        self.assertEqual(response.data["experience_ids"], [])
        self.assertEqual(self.client.delete(detail_url).status_code, 204)
        self.assertFalse(Essay.objects.filter(pk=created.pk).exists())
        self.assertTrue(Experience.objects.filter(pk=self.second.pk).exists())

    def test_invalid_or_duplicate_links_and_blank_question_preserve_draft_and_relations(self):
        self.essay.experiences.add(self.first)
        before = self.client.get(self.url).data
        for payload in (
            {"experience_ids": [self.foreign.pk]}, {"experience_ids": [999999]},
            {"experience_ids": [self.first.pk, self.first.pk]}, {"experience_ids": [True]},
            {"question": " "}, {"experience_ids": "bad"},
        ):
            with self.subTest(payload=payload):
                response = self.client.patch(self.url, {**payload, "draft": "덮어쓰면 안 됨"}, format="json")
                self.assertEqual(response.status_code, 400)
                self.assertEqual(self.client.get(self.url).data, before)
        count = Essay.objects.count()
        response = self.client.post(self.base + "essays/", {"question": "새 문항", "experience_ids": [self.foreign.pk]}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Essay.objects.count(), count)

    @patch("applications.ai.generate_json")
    def test_parent_child_and_staff_owner_scope_authentication_and_methods(self, generate):
        self.client.force_authenticate(self.staff)
        for method, url, data in (
            ("get", self.base + "essays/", None), ("post", self.base + "essays/", {"question": "문항"}),
            ("get", self.url, None), ("patch", self.url, {"draft": "변조"}), ("delete", self.url, None),
            ("post", self.match_url, {"essay_id": self.essay.pk}),
        ):
            self.assertEqual(getattr(self.client, method)(url, data, format="json").status_code, 404)
        self.client.force_authenticate(self.owner)
        wrong_child = self.base + f"essays/{self.other_essay.pk}/"
        self.assertEqual(self.client.get(wrong_child).status_code, 404)
        self.assertEqual(self.client.post(self.match_url, {"essay_id": self.other_essay.pk}, format="json").status_code, 404)
        self.assertEqual(self.client.put(self.url, {}, format="json").status_code, 405)
        self.assertEqual(self.client.get(self.match_url).status_code, 405)
        self.assertEqual(self.client.post(self.match_url, {}, format="json").status_code, 400)
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        generate.assert_not_called()

    def test_list_pagination_is_parent_scoped(self):
        Essay.objects.bulk_create([Essay(application=self.application, question=f"문항 {index}") for index in range(20)])
        first = self.client.get(self.base + "essays/")
        second = self.client.get(self.base + "essays/", {"page": 2})
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.data["count"], 21)
        self.assertEqual(len(first.data["results"]), 20)
        self.assertEqual(len(second.data["results"]), 1)
        self.assertNotIn(self.other_essay.pk, [item["id"] for item in first.data["results"]])

    def test_unique_links_and_cascade_preserve_unrelated_experiences(self):
        link = EssayExperience.objects.create(essay=self.essay, experience=self.first)
        with self.assertRaises(IntegrityError), transaction.atomic():
            EssayExperience.objects.create(essay=self.essay, experience=self.first)
        first_pk = self.first.pk
        self.first.delete()
        self.assertTrue(Essay.objects.filter(pk=self.essay.pk).exists())
        self.assertFalse(EssayExperience.objects.filter(pk=link.pk).exists())
        self.essay.experiences.add(self.second)
        self.assertEqual(self.client.delete(f"/api/v1/applications/{self.application.pk}/").status_code, 204)
        self.assertFalse(Essay.objects.filter(pk=self.essay.pk).exists())
        self.assertFalse(EssayExperience.objects.filter(essay_id=self.essay.pk).exists())
        self.assertTrue(Experience.objects.filter(pk=self.second.pk).exists())
        self.assertFalse(Experience.objects.filter(pk=first_pk).exists())

    @patch("applications.ai.generate_json")
    def test_matching_computes_same_company_duplicate_and_preserves_saved_draft(self, generate):
        self.other_essay.experiences.add(self.first)
        self.essay.experiences.add(self.second)  # Current essay itself does not count as duplicate.
        self.foreign_essay.experiences.add(self.second)  # Another owner's links must be ignored.
        different = Application.objects.create(owner=self.owner, company="다른 회사", role="개발")
        Essay.objects.create(application=different, question="별도 문항").experiences.add(self.second)
        before = self.client.get(self.url).data
        generate.return_value = self.result(self.first, self.second)
        response = self.client.post(self.match_url, {"essay_id": self.essay.pk}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["duplicate"] for item in response.data["matches"]], [True, False])
        self.assertEqual(self.client.get(self.url).data, before)
        payload = generate.call_args.args[1]
        self.assertEqual({item["experience_id"] for item in payload["candidates"]}, {self.first.pk, self.second.pk})
        self.assertNotIn("draft", payload)
        self.assertNotIn("owner", payload)

    @patch("applications.ai.generate_json")
    def test_invalid_ai_ids_types_count_and_schema_are_502_without_mutation(self, generate):
        self.essay.experiences.add(self.first)
        before = self.client.get(self.url).data
        base = self.result(self.first)
        bad_ids = [self.foreign.pk, 999999, True, str(self.first.pk)]
        invalid = [{**base, "matches": [{**base["matches"][0], "experience_id": identifier}]} for identifier in bad_ids]
        invalid += [
            {**base, "matches": base["matches"] * 2},
            {**base, "matches": base["matches"] * 4},
            {**base, "required_skills": "bad"},
            {**base, "matches": [{**base["matches"][0], "keywords": [True]}]},
            {**base, "matches": [{**base["matches"][0], "duplicate": True}]}, {},
        ]
        for result in invalid:
            generate.return_value = deepcopy(result)
            response = self.client.post(self.match_url, {"essay_id": self.essay.pk}, format="json")
            self.assertEqual(response.status_code, 502)
            self.assertEqual(self.client.get(self.url).data, before)

    @patch("applications.ai.generate_json")
    def test_three_distinct_matches_and_no_suitable_matches_are_valid(self, generate):
        third = self.experience(self.owner, "세 번째 경험", [])
        generate.return_value = self.result(self.first, self.second, third)
        response = self.client.post(self.match_url, {"essay_id": self.essay.pk}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["experience_id"] for item in response.data["matches"]], [self.first.pk, self.second.pk, third.pk])
        generate.return_value = {"required_skills": ["다른 역량"], "matches": []}
        response = self.client.post(self.match_url, {"essay_id": self.essay.pk}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["matches"], [])

    @patch("applications.ai.generate_json")
    def test_timeout_and_external_error_preserve_draft_and_links(self, generate):
        self.essay.experiences.add(self.first)
        before = self.client.get(self.url).data
        for error, expected in ((AIServiceError(), 502), (AITimeout(), 504)):
            generate.side_effect = error
            response = self.client.post(self.match_url, {"essay_id": self.essay.pk}, format="json")
            self.assertEqual(response.status_code, expected)
            self.assertEqual(self.client.get(self.url).data, before)

    @patch("applications.ai.generate_json")
    def test_experience_deleted_during_external_call_is_not_returned(self, generate):
        result = self.result(self.first)
        def remove_candidate(*args):
            Experience.objects.filter(pk=self.first.pk).delete()
            return result
        generate.side_effect = remove_candidate
        response = self.client.post(self.match_url, {"essay_id": self.essay.pk}, format="json")
        self.assertEqual(response.status_code, 502)
        self.essay.refresh_from_db()
        self.assertEqual(self.essay.draft, "저장한 초안")

    @patch("applications.ai.generate_json")
    def test_empty_candidate_pool_returns_empty_result_without_external_call(self, generate):
        self.client.force_authenticate(self.staff)
        Experience.objects.filter(owner=self.staff).delete()
        response = self.client.post(f"/api/v1/applications/{self.foreign_application.pk}/essay-matches/", {
            "essay_id": self.foreign_essay.pk,
        }, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {"required_skills": [], "matches": []})
        generate.assert_not_called()

    @patch("applications.ai.generate_json")
    def test_candidate_limit_relevance_and_returned_id_must_belong_to_sent_pool(self, generate):
        for index in range(25):
            self.experience(self.owner, f"후보 경험 {index}", [])
        generate.return_value = self.result(self.first)
        self.assertEqual(self.client.post(self.match_url, {"essay_id": self.essay.pk}, format="json").status_code, 200)
        sent = generate.call_args.args[1]["candidates"]
        self.assertEqual(len(sent), 20)
        self.assertEqual(sent[0]["experience_id"], self.first.pk)
        self.assertNotIn(self.second.pk, {item["experience_id"] for item in sent})
        generate.return_value = self.result(self.second)
        self.assertEqual(self.client.post(self.match_url, {"essay_id": self.essay.pk}, format="json").status_code, 502)

    @patch("applications.ai.generate_json")
    def test_csrf_required_for_all_essay_writes_and_matching(self, generate):
        client = APIClient(enforce_csrf_checks=True)
        client.force_login(self.owner)
        for method, url, data in (
            ("post", self.base + "essays/", {"question": "새 문항"}),
            ("patch", self.url, {"draft": "수정"}), ("delete", self.url, {}),
            ("post", self.match_url, {"essay_id": self.essay.pk}),
        ):
            response = getattr(client, method)(url, data, format="json")
            self.assertEqual(response.status_code, 403)
            self.assertEqual(response.data["code"], "csrf_failed")
        token = client.get("/api/v1/auth/csrf/").data["csrfToken"]
        response = client.patch(self.url, {"draft": "검증된 수정"}, format="json", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.status_code, 200)
        generate.assert_not_called()

    @override_settings(GMS_API_KEY="", GMS_MODEL="")
    def test_unconfigured_ai_is_502_and_does_not_change_the_essay(self):
        response = self.client.post(self.match_url, {"essay_id": self.essay.pk}, format="json")
        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.data["code"], "ai_not_configured")
        self.essay.refresh_from_db()
        self.assertEqual(self.essay.draft, "저장한 초안")
