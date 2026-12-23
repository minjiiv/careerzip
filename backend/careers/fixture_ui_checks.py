"""Stored real ALIO fixture through Vue; developer DB remains untouched."""
from datetime import datetime, timezone as datetime_timezone
from unittest.mock import patch

from django.contrib.auth import get_user_model
from playwright.sync_api import expect, sync_playwright

from community.ui_checks import JobsCommunityUITests
from .models import JobPosting


class CollectedFixtureUITests(JobsCommunityUITests):
    fixtures = ["job_postings_alio"]

    def setUp(self):
        # Freeze the server date for this historical snapshot; do not alter dates
        # stored in the collected records to manufacture open postings.
        clock = patch("django.utils.timezone.now", return_value=datetime(2026, 12, 21, 3, tzinfo=datetime_timezone.utc))
        clock.start()
        self.addCleanup(clock.stop)
        self.assertEqual(JobPosting.objects.count(), 529)
        get_user_model().objects.create_user(username="fixture-ui", password="CareerZip!2026-long")
        self.posting = JobPosting.objects.order_by("pk").first()

    def test_real_fixture_public_search_detail_recommendations_and_application(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(self.base + "/jobs")
            expect(page.get_by_role("heading", name="채용공고529건")).to_be_visible()
            expect(page.locator("article")).to_have_count(20)
            page.get_by_role("searchbox", name="공고 검색").fill(self.posting.title)
            with page.expect_response(lambda r: "/api/v1/job-postings/?" in r.url and "search=" in r.url) as response:
                page.get_by_role("button", name="검색", exact=True).click()
            self.assertEqual(response.value.status, 200)
            self.assertGreater(response.value.json()["count"], 0)
            page.get_by_role("link", name=self.posting.title, exact=True).first.click()
            expect(page.get_by_role("heading", name=self.posting.title, exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="공고 원문 보기 ↗")).to_have_attribute("href", self.posting.source_url)
            self.login(page, "fixture-ui")
            page.goto(self.base + "/profile")
            page.locator("#profile-role").fill("행정")
            with page.expect_response(lambda r: "/api/v1/profile/" in r.url and r.request.method == "PATCH") as response:
                page.get_by_role("button", name="저장", exact=True).click()
            self.assertEqual(response.value.status, 200)
            with page.expect_response(lambda r: "/api/v1/job-posting-recommendations/" in r.url) as response:
                page.goto(self.base + "/jobs")
            self.assertEqual(response.value.status, 200)
            results = response.value.json()["results"]
            self.assertGreater(len(results), 0)
            self.assertLessEqual(len(results), 5)
            region = page.get_by_role("region", name="맞춤 채용공고")
            expect(region.get_by_role("listitem")).to_have_count(len(results))
            region.get_by_role("link").first.click()
            page.get_by_role("button", name="지원 관리에 추가", exact=True).click()
            with page.expect_response(lambda r: "/api/v1/applications/" in r.url and r.request.method == "POST") as response:
                page.get_by_role("button", name="등록", exact=True).click()
            self.assertEqual(response.value.status, 201)
            self.assertIn(response.value.json()["job_posting_id"], {row["id"] for row in results})
            self.assertEqual(errors, [])


# 부모 클래스의 테스트는 setUp(작성자·커뮤니티 데이터)이 달라 여기서는 실행하지 않는다.
# 부모 테스트는 community.ui_checks에서 그대로 실행된다.
for _name in dir(JobsCommunityUITests):
    if _name.startswith("test_") and _name not in CollectedFixtureUITests.__dict__:
        setattr(CollectedFixtureUITests, _name, None)
del _name
