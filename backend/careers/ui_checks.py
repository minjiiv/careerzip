"""F08 experience-only recommendations through the existing Vue + Django UI.

Run the named class with --settings=config.browser_test_settings.
Uses synthetic records, no GMS or collection API calls, no developer DB writes.
"""
from datetime import datetime, timezone as dt_timezone

from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from community.ui_checks import JobsCommunityUITests
from experiences.models import Experience, ExperienceAnalysis
from .models import JobPostingSync
from .sync import SOURCE


class DailyJobSyncUITests(JobsCommunityUITests):
    def test_job_page_reload_shows_live_confirmation_and_cached_result(self):
        # 실제 서버처럼 목록 API도 갱신 응답과 같은 마지막 갱신 시각을 돌려주게 한다.
        JobPostingSync.objects.create(source=SOURCE, last_success_at=datetime(2026, 12, 21, 15, tzinfo=dt_timezone.utc))
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            replies = iter(("updated", "recent"))
            posts = []

            def refresh_response(route):
                posts.append(route.request.method)
                route.fulfill(json={"status": next(replies), "last_synced_at": "2026-12-21T15:00:00Z"})

            page.route("**/api/v1/job-postings/refresh/", refresh_response)
            page.goto(self.base + "/jobs")
            expect(page.get_by_text("잡알리오 갱신 완료", exact=True)).to_be_visible()
            expect(page.get_by_text("최근 잡알리오 갱신", exact=False)).to_be_visible()

            page.reload()
            expect(page.get_by_text("최근 갱신한 공고를 불러왔어요.", exact=True)).to_be_visible()
            self.assertEqual(posts, ["POST", "POST"])

    def test_open_job_list_refreshes_without_navigation_and_keeps_data_on_error(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            page.clock.install()
            page.goto(self.base + "/jobs")
            original = page.get_by_role("link", name="전용 검색 공고", exact=True)
            expect(original).to_be_visible()

            endpoint = "**/api/v1/job-postings/?*"
            page.route(endpoint, lambda route: route.abort())
            with page.expect_event("requestfailed", predicate=lambda req: "/api/v1/job-postings/?" in req.url):
                page.clock.fast_forward(60_000)
            expect(original).to_be_visible()
            expect(page.get_by_role("alert")).to_have_count(0)
            page.unroute(endpoint)

            def synced_response(route):
                original_response = route.fetch()
                data = original_response.json()
                data["last_synced_at"] = "2026-12-21T15:00:00Z"
                data["as_of"] = "2026-12-22"
                data["results"][0]["title"] = "자정에 갱신된 공고"
                route.fulfill(response=original_response, json=data)

            page.route(endpoint, synced_response)
            page.clock.fast_forward(60_000)
            expect(page.get_by_role("link", name="자정에 갱신된 공고", exact=True)).to_be_visible()
            expect(page.get_by_text("잡알리오 갱신", exact=False)).to_be_visible()
            expect(page).to_have_url(self.base + "/jobs")


class ExperienceRecommendationUITests(JobsCommunityUITests):
    def test_experience_only_recommendation_reason_and_application_creation(self):
        self.author.target_role = ""
        self.author.skills = []
        self.author.save()
        experience = Experience.objects.create(
            owner=self.author, category="project", title="추천 검증 경험", started_on=timezone.localdate(),
        )
        ExperienceAnalysis.objects.create(
            experience=experience, situation="상황", task="과제", action="행동", result="결과",
            competency_tags=["Python"],
        )
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            self.login(page, "ui-author")
            for url in ("/", "/jobs"):
                page.goto(self.base + url)
                section = page.get_by_role("region", name="맞춤 채용공고")
                expect(section.get_by_role("listitem")).to_have_count(5)
                expect(section.get_by_text("일치 기술·역량: Python", exact=True)).to_have_count(5)
                expect(section.get_by_text("100점", exact=True)).to_have_count(5)
            section.get_by_role("link", name="전용 검색 공고", exact=True).click()
            expect(page.get_by_role("heading", name="전용 검색 공고", exact=True)).to_be_visible()
            page.get_by_role("button", name="지원 관리에 추가", exact=True).click()
            expect(page.locator("#app-company")).to_have_value("브라우저기관")
            with page.expect_response(lambda r: "/api/v1/applications/" in r.url and r.request.method == "POST") as response:
                page.get_by_role("button", name="등록", exact=True).click()
            self.assertEqual(response.value.status, 201)
            self.assertEqual(response.value.json()["job_posting_id"], self.job_id)
            expect(page.get_by_role("heading", name="브라우저기관 · 백엔드", exact=True)).to_be_visible()
            self.assertEqual(errors, [])
