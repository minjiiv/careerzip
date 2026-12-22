"""Capture actual Vue screens using temporary data/ports, never the developer DB.

From repository root: python docs/tools/capture_wbs51.py
AI results are seeded/mocked evidence, not live GMS responses.
"""
from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
from html import escape
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "backend"))
os.environ["DJANGO_SETTINGS_MODULE"] = "config.browser_test_settings"

import django
django.setup()

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test.runner import DiscoverRunner
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from applications.models import Application, Essay, InterviewNote, InterviewQuestionSet, StageRecord
from careers.filter_ui_checks import JobFilterUITests
from careers.models import JobPosting
from experiences.models import Experience, ExperienceAnalysis
from insights.models import StrategyReport
from insights.reports import recommend_priorities, report_metrics
from insights.views import dashboard_metrics


class FinalEvidenceCapture(JobFilterUITests):
    def setUp(self):
        call_command("loaddata", "job_postings_alio", "community_sample", verbosity=0)
        self.assertEqual(JobPosting.objects.count(), 529)
        today = timezone.localdate()
        self.recommendation_posting = JobPosting.objects.filter(
            source_inactive=False, open_date__lte=today, deadline__gte=today,
        ).order_by("pk").first()
        self.assertIsNotNone(self.recommendation_posting, "The unchanged fixture must contain date-open postings for this capture date.")
        self.password = secrets.token_urlsafe(24)
        self.user = get_user_model().objects.create_user(
            username="evidence-demo", password=self.password, major="비전공(교육용 예시)",
            target_role=self.recommendation_posting.job_category[:100],
            skills=["Python", "협업"], goal="경험의 근거를 설명하는 개발자",
        )
        self.experience = Experience.objects.create(
            owner=self.user, category="project", title="팀 프로젝트 API·테스트 개선", organization="교육용 합성 팀",
            role="백엔드 개발", started_on=today - timedelta(days=30), ended_on=today - timedelta(days=2),
            description="팀 프로젝트에서 API 응답 형식을 맞추고 테스트를 작성했습니다.",
            outcomes="가입부터 지원 관리까지 시연하고 오류 상황을 검증했습니다.", keywords=["Python", "협업"],
        )
        ExperienceAnalysis.objects.create(
            experience=self.experience, situation="팀원별 API 응답 형식이 달랐습니다.",
            task="가입부터 지원 관리까지 흐름을 연결해야 했습니다.",
            action="응답 계약을 문서화하고 권한·오류 테스트를 추가했습니다.",
            result="핵심 기능 시연과 오류 시 기록 보존을 확인했습니다.",
            competency_tags=["협업", "문제 해결", "Python"], strengths=["테스트로 변경을 검증함"],
            gaps=["오류 복구 시간을 추가로 측정하면 좋음"],
        )
        self.application = Application.objects.create(
            owner=self.user, company="교육용 예시 기관", role="전산 개발", status="interview",
            deadline=today + timedelta(days=3), values="협업과 문제 해결",
        )
        StageRecord.objects.create(application=self.application, stage="document", outcome="pass")
        StageRecord.objects.create(application=self.application, stage="interview", outcome="pending",
                                   scheduled_at=timezone.now() + timedelta(days=2), memo="프로젝트 설명 연습")
        self.essay = Essay.objects.create(application=self.application, question="협업으로 문제를 해결한 경험을 설명하세요.",
                                          draft="팀 프로젝트에서 API 응답 형식이 달랐습니다. 저는 응답 계약을 문서화하고 테스트를 작성했습니다. 핵심 기능 시연과 오류 시 기록 보존을 확인했습니다.")
        self.essay.experiences.add(self.experience)
        InterviewQuestionSet.objects.create(application=self.application, experience_ids=[self.experience.pk], questions=[
            {"question": "API 계약을 어떻게 합의했나요?", "follow_up": "변경 사항은 어떻게 공유했나요?", "intent": "협업 과정 확인"},
            {"question": "오류를 어떻게 재현했나요?", "follow_up": "보존된 데이터는 어떻게 확인했나요?", "intent": "검증 방법 확인"},
            {"question": "개선할 점은 무엇인가요?", "follow_up": "다음에는 어떤 지표를 측정할 건가요?", "intent": "회고와 개선 방향 확인"},
        ])
        InterviewNote.objects.create(application=self.application, interview_date=today,
            actual_questions="API 응답 형식을 맞춘 과정을 설명해 주세요.", answers="계약을 문서화하고 팀원과 테스트 결과를 공유했습니다.",
            strengths="내 역할과 행동을 구체적으로 설명함", improvements="문제 발생 전후 비교 수치를 준비하기")
        metrics = report_metrics(dashboard_metrics(self.user))
        with patch("insights.reports.generate_json", return_value={"priority_keys": ["check_deadlines", "prepare_essays", "record_results"]}):
            advice = recommend_priorities(metrics)
        StrategyReport.objects.create(owner=self.user, metrics=metrics, advice=advice)

    def test_capture(self):
        output = ROOT / "docs/evidence/wbs51"
        output.mkdir(parents=True, exist_ok=True)
        captures = []
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.route("**/job-postings/refresh/", lambda route: route.fulfill(json={"status": "unavailable"}))
            def capture(name, route, ready):
                page.goto(self.base + route)
                expect(ready()).to_be_visible()
                page.wait_for_load_state("networkidle")
                page.screenshot(path=str(output / (name + ".png")), full_page=True)
                captures.append({"file": name + ".png", "route": route})
            capture("01-start", "/start", lambda: page.get_by_role("link", name="나의 커리어 키우기", exact=True))
            capture("02-jobs-public", "/jobs", lambda: page.locator(".job").first)
            capture("03-job-filters", "/jobs?status=open&region=서울", lambda: page.get_by_role("heading", name="조건에 맞는 공고", exact=True))
            page.goto(self.base + "/login")
            page.locator("#login-username").fill(self.user.username)
            page.locator("#login-password").fill(self.password)
            page.get_by_role("button", name="로그인", exact=True).click()
            expect(page.get_by_role("button", name="로그아웃", exact=True)).to_be_visible()
            with page.expect_response(lambda r: "/job-posting-recommendations/" in r.url) as recommended:
                capture("16-job-recommendations", "/jobs", lambda: page.get_by_role("region", name="맞춤 채용공고").get_by_role("listitem").first)
            self.assertEqual(recommended.value.status, 200)
            recommendations = recommended.value.json()["results"]
            self.assertTrue(1 <= len(recommendations) <= 5)
            self.assertTrue(all(job["score"] > 0 and (job["matched_role"] or job["matched_keywords"]) for job in recommendations))
            section = page.get_by_role("region", name="맞춤 채용공고")
            expect(section.get_by_role("listitem")).to_have_count(len(recommendations))
            expect(section.get_by_text("직무:", exact=False).first).to_be_visible()
            # Use a worker for ORM access while Playwright runs its event loop.
            def date_open_recommendations():
                return JobPosting.objects.filter(pk__in=[job["id"] for job in recommendations],
                    source_inactive=False, open_date__lte=timezone.localdate(), deadline__gte=timezone.localdate()).count()
            with ThreadPoolExecutor(max_workers=1) as worker:
                self.assertEqual(worker.submit(date_open_recommendations).result(), len(recommendations))
            capture("04-profile", "/profile", lambda: page.locator("#profile-role"))
            capture("05-experiences", "/experiences", lambda: page.get_by_role("heading", name=self.experience.title, exact=True))
            capture("06-star", f"/experiences/{self.experience.pk}", lambda: page.get_by_text("팀원별 API 응답 형식이 달랐습니다.", exact=True))
            capture("07-applications", "/applications", lambda: page.get_by_role("button", name="달력", exact=True))
            page.get_by_role("button", name="달력", exact=True).click()
            page.wait_for_load_state("networkidle")
            page.screenshot(path=str(output / "08-calendar.png"), full_page=True)
            captures.append({"file": "08-calendar.png", "route": "/applications?view=calendar"})
            capture("09-essays", f"/applications/{self.application.pk}/essays", lambda: page.get_by_role("region", name="문항 편집"))
            def ai_result(instruction, payload):
                if "rewrites" in instruction:
                    return {"summary": "협업 과정과 검증 방법이 드러납니다.", "strengths": ["본인 행동을 구체적으로 설명함"],
                            "improvements": [{"issue": "협의 과정이 짧음", "suggestion": "팀원과 의견을 맞춘 방법을 덧붙이세요."}],
                            "rewrites": [{"before": "저는 응답 계약을 문서화하고 테스트를 작성했습니다.",
                                          "after": "저는 API 응답 계약을 문서로 공유하고 검증할 테스트를 작성했습니다."}]}
                return {"required_skills": ["협업", "문제 해결"], "matches": [{"experience_id": self.experience.pk,
                         "reason": "API 계약을 합의하고 테스트로 확인한 협업 경험입니다.",
                         "direction": "응답 형식 차이, 계약 공유, 검증의 순서로 작성하세요.", "keywords": ["협업", "검증"]}]}
            with patch("applications.ai.generate_json", side_effect=ai_result):
                with page.expect_response(lambda r: "/essay-matches/" in r.url) as matching:
                    page.get_by_role("button", name="추천 받기", exact=True).click()
                self.assertEqual(matching.value.status, 200)
                expect(page.get_by_text("API 계약을 합의하고 테스트로 확인한 협업 경험입니다.", exact=True)).to_be_visible()
                with page.expect_response(lambda r: "/essay-feedback/" in r.url) as feedback:
                    page.get_by_role("button", name="첨삭 받기", exact=True).click()
                self.assertEqual(feedback.value.status, 200)
                expect(page.get_by_text("협업 과정과 검증 방법이 드러납니다.", exact=True)).to_be_visible()
            page.screenshot(path=str(output / "15-essay-ai.png"), full_page=True)
            captures.append({"file": "15-essay-ai.png", "route": f"/applications/{self.application.pk}/essays",
                             "AI": "mocked generate_json; real Django views and validators"})
            capture("10-community", "/community", lambda: page.locator(".post-item").first)
            capture("11-dashboard", "/dashboard", lambda: page.get_by_role("heading", name="취업 활동 대시보드", exact=True))
            capture("12-reports", "/reports", lambda: page.get_by_text("가까운 마감부터 제출 점검", exact=True))
            capture("13-interview", f"/applications/{self.application.pk}/interview", lambda: page.get_by_role("heading", name="면접 준비·복기", exact=True))
            page.wait_for_load_state("networkidle")
            for summary in page.locator("details > summary").all():
                summary.click()
            expect(page.get_by_text("API 계약을 어떻게 합의했나요?", exact=True)).to_be_visible()
            page.screenshot(path=str(output / "13-interview.png"), full_page=True)
            # Screenshot of real local Git output. This is explicitly not a GitLab UI capture.
            graph = subprocess.check_output(["git", "log", "--graph", "--oneline", "-24"], cwd=ROOT).decode("utf-8")
            head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip()
            page.set_content('<html lang="ko"><meta charset="utf-8"><style>body{padding:35px;background:#101828;color:#e4e7ec;font-family:Consolas,monospace}h1{font-family:Arial;font-size:26px}pre{font-size:16px;line-height:1.7;white-space:pre-wrap}</style><h1>Career.zip — local Git history</h1><p>git log --graph --oneline -24 | HEAD ' + head + '</p><pre>' + escape(graph) + '</pre></html>')
            page.screenshot(path=str(output / "14-git-history.png"), full_page=True)
            captures.append({"file": "14-git-history.png", "source": "actual local git log, not GitLab UI"})
            self.assertEqual(errors, [])
        (output / "manifest.json").write_text(json.dumps({
            "captured_on": str(timezone.localdate()), "head": head, "fixture_count": 529,
            "personal_data": "synthetic temporary records", "AI": "seeded/mocked, no live GMS request",
            "job_recommendations": "real Django scoring and unchanged ALIO fixture; no mocked recommendation response",
            "database": "temporary SQLite", "ports": "dynamically allocated", "screenshots": captures,
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    failures = DiscoverRunner(verbosity=1, interactive=False).run_tests(["__main__.FinalEvidenceCapture.test_capture"])
    raise SystemExit(bool(failures))
