from datetime import date

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase

from .models import Experience, ExperienceAnalysis


class ExperienceAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.owner = get_user_model().objects.create_user(username="owner")
        cls.other = get_user_model().objects.create_user(username="other")
        cls.match = cls.experience(cls.owner, "협업 프로젝트", ["협업", "문제해결"])
        cls.partial = cls.experience(cls.owner, "팀 과제", ["협업능력"])
        cls.unanalyzed = cls.experience(cls.owner, "미분석 경험", None)
        cls.foreign = cls.experience(cls.other, "타인 프로젝트", ["협업"])

    @staticmethod
    def experience(owner, title, tags):
        experience = Experience.objects.create(
            owner=owner, title=title, category="project", started_on=date(2026, 12, 1),
            keywords=["협업"],
        )
        if tags is not None:
            ExperienceAnalysis.objects.create(
                experience=experience, situation="상황", task="과제", action="행동",
                result="결과", competency_tags=tags,
            )
        return experience

    def setUp(self):
        self.client.force_authenticate(self.owner)

    def list_ids(self, **params):
        response = self.client.get("/api/v1/experiences/", params)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], len(response.data["results"]))
        return [item["id"] for item in response.data["results"]]

    def test_competency_uses_exact_decoded_tags_and_ignores_keywords(self):
        self.assertEqual(self.list_ids(competency=" 협업 "), [self.match.pk])
        self.assertEqual(self.list_ids(competency="협업능력"), [self.partial.pk])
        self.assertEqual(self.list_ids(competency="없는역량"), [])

    def test_filters_combine_and_empty_competency_keeps_unanalyzed_experience(self):
        self.assertEqual(
            self.list_ids(competency="문제해결", q="프로젝트", category="project"),
            [self.match.pk],
        )
        self.assertEqual(self.list_ids(competency="협업", category="internship"), [])
        self.assertEqual(self.list_ids(competency="협업", q="과제"), [])
        self.assertIn(self.unanalyzed.pk, self.list_ids(competency="  "))

    def test_tag_input_is_literal_and_does_not_duplicate_rows(self):
        tags = ["협업", "협업", "100%_성장", "O'Reilly", "보안\" OR 1=1 --"]
        ExperienceAnalysis.objects.filter(experience=self.match).update(competency_tags=tags)
        for tag in tags:
            with self.subTest(tag=tag):
                self.assertEqual(self.list_ids(competency=tag), [self.match.pk])
        self.assertEqual(self.list_ids(competency="%"), [])

    def test_korean_keyword_search_remains_available(self):
        self.assertEqual(
            set(self.list_ids(q="협업")),
            {self.match.pk, self.partial.pk, self.unanalyzed.pk},
        )

    def test_private_details_and_writes_cannot_access_other_owner(self):
        url = f"/api/v1/experiences/{self.foreign.pk}/"
        for method, payload in [("get", None), ("patch", {"title": "변조"}), ("delete", None)]:
            with self.subTest(method=method):
                response = getattr(self.client, method)(url, payload, format="json")
                self.assertEqual(response.status_code, 404)
        self.foreign.refresh_from_db()
        self.assertEqual(self.foreign.title, "타인 프로젝트")

    def test_crud_dates_and_server_assigned_owner(self):
        response = self.client.post("/api/v1/experiences/", {
            "title": "새 경험", "category": "project", "started_on": "2026-12-01",
            "ended_on": "2026-12-21", "keywords": ["협업"], "owner": self.other.pk,
        }, format="json")
        self.assertEqual(response.status_code, 201)
        item = Experience.objects.get(pk=response.data["id"])
        self.assertEqual(item.owner, self.owner)
        url = f"/api/v1/experiences/{item.pk}/"
        self.assertEqual(self.client.patch(url, {"ended_on": "2026-11-01"}).status_code, 400)
        self.assertEqual(self.client.patch(url, {"title": "수정됨"}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertFalse(Experience.objects.filter(pk=item.pk).exists())

    def test_analysis_is_unique_and_deleted_with_experience(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            ExperienceAnalysis.objects.create(experience=self.match)
        pk = self.match.pk
        self.match.delete()
        self.assertFalse(ExperienceAnalysis.objects.filter(experience_id=pk).exists())

    def test_unsupported_method_and_unauthenticated_access(self):
        self.assertEqual(self.client.put(f"/api/v1/experiences/{self.match.pk}/", {}).status_code, 405)
        self.client.force_authenticate(user=None)
        response = self.client.get("/api/v1/experiences/", {"competency": "협업"})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["code"], "not_authenticated")

    def test_competency_filter_is_paginated_after_owner_scoping(self):
        for index in range(21):
            self.experience(self.owner, f"페이지 경험 {index}", ["페이지역량"])
        first = self.client.get("/api/v1/experiences/", {"competency": "페이지역량"})
        second = self.client.get("/api/v1/experiences/", {"competency": "페이지역량", "page": 2})
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.data["count"], 21)
        self.assertEqual(len(first.data["results"]), 20)
        self.assertEqual(len(second.data["results"]), 1)
        self.assertTrue(first.data["next"])
        self.assertIsNone(second.data["next"])
