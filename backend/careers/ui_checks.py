"""F08 experience-only recommendations through the existing Vue + Django UI.

Run the named class with --settings=config.browser_test_settings.
Uses synthetic records, no GMS or collection API calls, no developer DB writes.
"""
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from community.ui_checks import JobsCommunityUITests
from experiences.models import Experience, ExperienceAnalysis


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
