"""WBS 4.3 end-to-end browser flow with an isolated DB and mocked AI responses."""
from unittest.mock import patch

from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from applications.models import Application
from community.ui_checks import JobsCommunityUITests
from experiences.models import Experience


class AdvancedFeaturesUITests(JobsCommunityUITests):
    @patch("insights.reports.generate_json")
    @patch("applications.ai.generate_json")
    def test_owner_can_save_interview_notes_generate_questions_and_open_a_strategy_report(
        self, generate_questions, generate_report,
    ):
        today = timezone.localdate()
        application = Application.objects.create(
            owner=self.author, company="면접 예시기업", role="백엔드 개발", deadline=today,
        )
        Experience.objects.create(
            owner=self.author, title="스터디 프로젝트", category="project", started_on=today,
        )
        generate_questions.return_value = {
            "questions": [
                {"question": question, "follow_up": "예시를 말해 주세요.", "intent": "실제 경험 확인"}
                for question in ("어떤 역할을 맡았나요?", "어떤 점이 어려웠나요?", "어떻게 테스트했나요?")
            ],
        }
        generate_report.return_value = {
            "priority_keys": ["check_deadlines", "review_roles", "prepare_essays"],
        }

        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page(viewport={"width": 1100, "height": 800})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            self.login(page, "ui-author")
            page.goto(f"{self.base}/applications/{application.id}")
            page.get_by_role("link", name="면접 준비·복기", exact=False).click()
            page.get_by_role("button", name="노트 추가").click()
            page.get_by_label("면접일").fill(today.isoformat())
            page.get_by_label("실제 질문").fill("팀 프로젝트에서 맡은 일")
            page.get_by_label("내 답변").fill("백엔드 API 구현과 테스트")
            page.get_by_role("button", name="노트 저장").click()
            notes = page.get_by_role("region", name="복기 노트")
            notes.locator("summary").first.click()
            expect(notes.get_by_text("백엔드 API 구현과 테스트", exact=True)).to_be_visible()

            page.get_by_role("checkbox", name="스터디 프로젝트").check()
            page.get_by_role("button", name="질문 생성", exact=True).click()
            expect(page.get_by_text("어떤 역할을 맡았나요?", exact=True)).to_be_visible()
            page.reload()
            questions = page.get_by_role("region", name="AI 예상 면접 질문")
            questions.locator("summary").first.click()
            expect(questions.get_by_text("어떤 역할을 맡았나요?", exact=True)).to_be_visible()

            page.goto(f"{self.base}/dashboard")
            page.get_by_role("link", name="AI 전략 리포트").click()
            page.get_by_role("button", name="리포트 생성").click()
            expect(page.get_by_text("가까운 마감부터 제출 점검", exact=True)).to_be_visible()
            page.reload()
            expect(page.get_by_text("가까운 마감부터 제출 점검", exact=True)).to_be_visible()
            self.assertEqual(errors, [])
