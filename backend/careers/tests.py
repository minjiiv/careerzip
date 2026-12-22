"""F08 collection contracts and private recommendation inputs (synthetic data)."""
from datetime import datetime, timedelta, timezone as datetime_timezone
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import override_settings
from django.utils import timezone
from rest_framework.test import APITestCase

from experiences.models import Experience, ExperienceAnalysis
from .models import JobBookmark, JobPosting


class PostingAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.today = timezone.localdate()
        cls.owner = get_user_model().objects.create_user(username="recommend-owner")
        cls.other = get_user_model().objects.create_user(username="recommend-other", is_staff=True)
        cls.active = cls.posting("active", title="백엔드 Python 개발", keywords=["Python", "협업"])
        cls.future = cls.posting("future", open_date=cls.today + timedelta(days=1))
        cls.closed = cls.posting("closed", deadline=cls.today - timedelta(days=1))
        cls.unknown_start = cls.posting("unknown-start", open_date=None)
        cls.unknown_end = cls.posting("unknown-end", deadline=None)
        cls.inverted = cls.posting(
            "inverted", open_date=cls.today + timedelta(days=1), deadline=cls.today,
        )

    @classmethod
    def posting(cls, identifier, **changes):
        fields = dict(
            source="test", provider_id=identifier, title="공고 " + identifier,
            organization="검증기관", job_category="개발", region="부산, 서울", career="신입·경력",
            open_date=cls.today - timedelta(days=2), deadline=cls.today + timedelta(days=5),
            source_url="https://example.com/jobs/" + identifier, fetched_at=timezone.now(), keywords=[],
        )
        fields.update(changes)
        return JobPosting.objects.create(**fields)

    def listing(self, **params):
        response = self.client.get("/api/v1/job-postings/", params)
        self.assertEqual(response.status_code, 200, response.data)
        return response.data

    def test_detail_calendar_and_existing_application_are_owner_scoped(self):
        from applications.models import Application

        other = Application.objects.create(owner=self.other, job_posting=self.active, company="Other", role="Dev")
        url = f"/api/v1/job-postings/{self.active.pk}/"
        anonymous = self.client.get(url)
        self.assertEqual(anonymous.data["as_of"], self.today)
        self.assertIsNone(anonymous.data["application_id"])
        self.client.force_authenticate(self.owner)
        self.assertIsNone(self.client.get(url).data["application_id"])
        own = Application.objects.create(owner=self.owner, job_posting=self.active, company="Own", role="Dev")
        latest = Application.objects.create(owner=self.owner, job_posting=self.active, company="Own again", role="Dev")
        self.assertEqual(self.client.get(url).data["application_id"], latest.pk)
        self.assertEqual(self.listing(search="백엔드")["results"][0]["application_id"], latest.pk)
        latest.delete()
        self.assertEqual(self.client.get(url).data["application_id"], own.pk)
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.get(url).data["application_id"], other.pk)

    def recommend(self):
        self.client.force_authenticate(self.owner)
        response = self.client.get("/api/v1/job-posting-recommendations/")
        self.assertEqual(response.status_code, 200)
        return response.data

    def analysis(self, owner, tags):
        experience = Experience.objects.create(
            owner=owner, category="project", title="비공개 경험", started_on=self.today,
        )
        return ExperienceAnalysis.objects.create(
            experience=experience, situation="상황", task="과제", action="행동", result="결과",
            competency_tags=tags,
        )

    def test_q_alias_and_legacy_search_keep_multi_term_search_and_q_precedence(self):
        for param in ("q", "search"):
            result = self.listing(**{param: "백엔드 Python"})
            self.assertEqual([item["id"] for item in result["results"]], [self.active.pk])
        self.assertEqual(self.listing(q="백엔드", search="없는문자열")["count"], 1)
        self.assertEqual(self.listing(q="  ", search="백엔드")["count"], 1)
        for word in ("검증기관", "개발", "부산"):
            self.assertEqual(self.listing(q=word)["count"], 6)

    def test_partial_filters_combine_with_search_and_status(self):
        self.posting("other-region", title="백엔드 Python 개발", region="대전")
        self.posting("other-career", title="백엔드 Python 개발", career="인턴")
        self.posting("other-category", title="백엔드 Python 개발", job_category="행정")
        data = self.listing(q="백엔드", status="open", region=" 부산 ", career="신입", job_category="개발")
        self.assertEqual([item["id"] for item in data["results"]], [self.active.pk])
        self.assertEqual(self.listing(region="%_' OR 1=1 --")["count"], 0)
        self.assertEqual(self.listing(region="없는지역")["count"], 0)

    def test_status_on_list_and_detail_matches_filters_including_missing_and_invalid_dates(self):
        expected = {
            "open": [self.active], "upcoming": [self.future], "closed": [self.closed],
            "unknown": [self.unknown_start, self.unknown_end, self.inverted],
        }
        for status, objects in expected.items():
            with self.subTest(status=status):
                data = self.listing(status=status)
                self.assertEqual({item["id"] for item in data["results"]}, {obj.pk for obj in objects})
                for obj in objects:
                    detail = self.client.get(f"/api/v1/job-postings/{obj.pk}/")
                    self.assertEqual(detail.status_code, 200)
                    self.assertEqual(detail.data["status"], status)
                    self.assertEqual(detail.data["source_url"], obj.source_url)

    def test_invalid_status_is_400_and_empty_filters_are_ignored(self):
        response = self.client.get("/api/v1/job-postings/", {"status": "invalid"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("status", response.data)
        self.assertEqual(self.listing(status=" ", region=" ", career="", job_category="")["count"], 6)

    def test_date_boundaries_are_inclusive_for_status_and_recommendations(self):
        boundary = self.posting("boundary", open_date=self.today, deadline=self.today, keywords=["Python"])
        self.owner.skills = ["Python"]
        self.owner.save()
        self.assertEqual(self.listing(status="open")["count"], 2)
        ids = {item["id"] for item in self.recommend()["results"]}
        self.assertEqual(ids, {self.active.pk, boundary.pk})

    @override_settings(TIME_ZONE="Asia/Seoul")
    def test_status_and_recommendations_use_korean_date_at_utc_day_boundary(self):
        self.owner.skills = ["Python"]
        self.owner.save()
        instant = datetime(2026, 12, 21, 15, 1, tzinfo=datetime_timezone.utc)
        boundary = self.posting("korean-day", open_date="2026-12-22", deadline="2026-12-22", keywords=["Python"])
        with patch("django.utils.timezone.now", return_value=instant):
            detail = self.client.get(f"/api/v1/job-postings/{boundary.pk}/")
            self.assertEqual(detail.data["status"], "open")
            self.assertIn(boundary.pk, [item["id"] for item in self.recommend()["results"]])

    def test_filtering_happens_before_pagination_and_has_no_overlap(self):
        for index in range(21):
            self.posting(f"page-{index}", region="페이지지역")
        first = self.listing(region="페이지지역", status="open")
        second = self.listing(region="페이지지역", status="open", page=2)
        self.assertEqual(first["count"], 21)
        self.assertEqual(len(first["results"]), 20)
        self.assertEqual(len(second["results"]), 1)
        self.assertFalse({item["id"] for item in first["results"]} & {item["id"] for item in second["results"]})
        self.assertEqual(self.client.get("/api/v1/job-postings/", {"region": "페이지지역", "page": 3}).status_code, 404)

    def test_public_read_only_methods_and_private_recommendation(self):
        self.assertEqual(self.client.head("/api/v1/job-postings/").status_code, 200)
        self.assertEqual(self.client.get("/api/v1/job-postings/999999/").status_code, 404)
        response = self.client.get("/api/v1/job-posting-recommendations/")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["code"], "not_authenticated")
        self.client.force_authenticate(self.owner)
        for method, url in (
            ("post", "/api/v1/job-postings/"),
            ("patch", f"/api/v1/job-postings/{self.active.pk}/"),
            ("delete", f"/api/v1/job-postings/{self.active.pk}/"),
            ("post", "/api/v1/job-posting-recommendations/"),
        ):
            self.assertEqual(getattr(self.client, method)(url, {}, format="json").status_code, 405)

    def test_bookmarks_are_private_idempotent_and_combine_with_listing_filters(self):
        list_url = "/api/v1/job-postings/"
        detail_url = f"{list_url}{self.active.pk}/"
        bookmark_url = f"{detail_url}bookmark/"
        self.assertEqual(self.client.get(list_url, {"saved": 1}).status_code, 403)
        self.assertEqual(self.client.put(bookmark_url).status_code, 403)
        self.assertEqual(self.client.delete(bookmark_url).status_code, 403)
        self.assertFalse(self.client.get(detail_url).data["is_bookmarked"])

        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.put(bookmark_url).data, {"is_bookmarked": True})
        self.assertEqual(self.client.put(bookmark_url).data, {"is_bookmarked": True})
        self.assertEqual(JobBookmark.objects.filter(owner=self.owner).count(), 1)
        self.assertEqual(self.client.put(f"{list_url}999999/bookmark/").status_code, 404)
        self.assertTrue(self.client.get(detail_url).data["is_bookmarked"])
        saved = self.listing(saved=1, status="open", region="부산", search="Python")
        self.assertEqual([job["id"] for job in saved["results"]], [self.active.pk])
        self.assertTrue(saved["results"][0]["is_bookmarked"])
        self.assertEqual(self.listing(saved=1, status="closed")["count"], 0)

        self.client.force_authenticate(self.other)
        self.assertFalse(self.client.get(detail_url).data["is_bookmarked"])
        self.assertEqual(self.listing(saved=1)["count"], 0)
        self.assertEqual(self.client.delete(bookmark_url).data, {"is_bookmarked": False})
        self.assertTrue(JobBookmark.objects.filter(owner=self.owner, job_posting=self.active).exists())
        self.assertEqual(self.client.put(bookmark_url).data, {"is_bookmarked": True})

        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.delete(bookmark_url).data, {"is_bookmarked": False})
        self.assertEqual(self.client.delete(bookmark_url).data, {"is_bookmarked": False})
        self.assertEqual(self.listing(saved=1)["count"], 0)
        self.assertTrue(JobBookmark.objects.filter(owner=self.other, job_posting=self.active).exists())

    def test_profile_empty_and_no_candidates_are_different_states(self):
        self.assertEqual(self.recommend(), {"results": [], "needs_profile": True})
        self.owner.target_role = "없는직무"
        self.owner.save()
        self.assertEqual(self.recommend(), {"results": [], "needs_profile": False})
        self.owner.target_role = ""
        self.owner.skills = ["Python"]
        self.owner.save()
        JobPosting.objects.all().delete()
        self.assertEqual(self.recommend(), {"results": [], "needs_profile": False})

    def test_experience_tags_alone_supply_recommendations_and_private_tags_are_isolated(self):
        self.analysis(self.other, ["Python"])
        self.assertEqual(self.recommend(), {"results": [], "needs_profile": True})
        analysis = self.analysis(self.owner, [" 협 업 ", "협업", ""])
        data = self.recommend()
        self.assertFalse(data["needs_profile"])
        self.assertEqual(data["results"], [{
            "id": self.active.pk, "title": self.active.title, "score": 100,
            "matched_keywords": ["협업"], "matched_role": "",
        }])
        # A staff account still only uses its own inputs.
        self.client.force_authenticate(self.other)
        other = self.client.get("/api/v1/job-posting-recommendations/").data
        self.assertEqual(other["results"][0]["matched_keywords"], ["Python"])
        analysis.experience.delete()
        self.assertTrue(self.recommend()["needs_profile"])

    def test_weights_normalize_and_deduplicate_profile_and_analysis_inputs(self):
        self.owner.target_role = "백엔드"
        self.owner.skills = [" python ", "Python"]
        self.owner.save()
        self.analysis(self.owner, ["협업", "미일치역량", "협업"])
        result = self.recommend()["results"][0]
        self.assertEqual(result["score"], 87)  # 60 + 40 * (2 / 3)
        self.assertEqual(result["matched_keywords"], ["Python", "협업"])
        self.assertEqual(result["matched_role"], "백엔드")
        self.owner.skills = []
        self.owner.save()
        ExperienceAnalysis.objects.filter(experience__owner=self.owner).delete()
        self.assertEqual(self.recommend()["results"][0]["score"], 100)  # role only

    def test_recommendations_limit_order_and_exclude_closed_upcoming_unknown(self):
        JobPosting.objects.update(keywords=["Python"])
        self.owner.skills = ["Python"]
        self.owner.save()
        for index in range(7):
            self.posting(f"rank-{index}", deadline=self.today + timedelta(days=index), keywords=["Python"])
        expected = list(JobPosting.objects.filter(provider_id__startswith="rank-").order_by("deadline", "pk")[:5])
        self.assertEqual([item["id"] for item in self.recommend()["results"]], [obj.pk for obj in expected])
        self.assertTrue(all(item["score"] == 100 for item in self.recommend()["results"]))
