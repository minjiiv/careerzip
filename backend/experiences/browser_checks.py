"""Run with --settings=config.browser_test_settings; see README.md.

Requires frontend dependencies and `python -m playwright install chromium`.
Uses Django's temporary test database; never loads or changes the local database.
Ports 8000 and 5173 must be available. Vite is started and stopped by the test.
"""
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import time
from urllib.request import urlopen

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import LiveServerTestCase, override_settings
from playwright.sync_api import expect, sync_playwright

from applications.models import Application, StageRecord
from .models import Experience, ExperienceAnalysis


@override_settings(DEBUG=True, SESSION_COOKIE_SECURE=False, CSRF_COOKIE_SECURE=False)
class BrowserFlowTests(LiveServerTestCase):
    host = "127.0.0.1"
    port = 8000

    @staticmethod
    def seed_experiences():
        from django.db import close_old_connections
        try:
            owner = get_user_model().objects.get(username="browser-owner")
            matching = Experience.objects.create(
                owner=owner, title="협업 프로젝트", category="project", started_on="2026-12-01",
            )
            ExperienceAnalysis.objects.create(
                experience=matching, situation="상황", task="과제", action="행동", result="결과",
                competency_tags=["협업"],
            )
            Experience.objects.create(
                owner=owner, title="미분석 프로젝트", category="project", started_on="2026-12-01",
            )
        finally:
            close_old_connections()

    @classmethod
    def setUpClass(cls):
        if connection.creation.is_in_memory_db(connection.settings_dict["NAME"]):
            raise RuntimeError("Use --settings=config.browser_test_settings for concurrent Vue requests.")
        super().setUpClass()
        frontend = Path(__file__).resolve().parents[2] / "frontend"
        cls.vite = subprocess.Popen(
            ["node", str(frontend / "node_modules/vite/bin/vite.js"),
             "--host", "127.0.0.1", "--port", "5173", "--strictPort"],
            cwd=frontend, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        cls.addClassCleanup(cls.vite.wait, timeout=10)
        cls.addClassCleanup(cls.vite.terminate)
        for _ in range(100):
            if cls.vite.poll() is not None:
                raise RuntimeError("Vite could not start; check dependencies and port 5173.")
            try:
                with urlopen("http://127.0.0.1:5173", timeout=1):
                    break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Vite startup timed out.")

    def test_signup_profile_experience_filters_application_stages_and_permissions(self):
        other = get_user_model().objects.create_user(username="other")
        foreign = Experience.objects.create(
            owner=other, title="타인 비공개", category="project", started_on="2026-12-01",
        )
        foreign_app = Application.objects.create(owner=other, company="타인기업", role="개발")
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            page_errors = []
            page.on("pageerror", lambda error: page_errors.append(str(error)))
            base = "http://127.0.0.1:5173"
            page.goto(base + "/experiences")
            expect(page).to_have_url(re.compile(r"/login\?redirect="))
            page.goto(base + "/signup")
            page.locator("#signup-username").fill("browser-owner")
            for selector in ("#signup-password", "#signup-password2"):
                page.locator(selector).fill("CareerZip!2026-long")
            with page.expect_response(lambda r: "/auth/signup/" in r.url) as signup:
                page.get_by_role("button", name="가입하기", exact=True).click()
            self.assertEqual(signup.value.status, 201, signup.value.text())
            expect(page).to_have_url(base + "/profile")
            page.locator("#profile-major").fill("컴퓨터공학")
            page.locator("#profile-role").fill("백엔드")
            page.locator("#profile-skills").fill("Python")
            page.locator("#profile-skills").press("Enter")
            with page.expect_response(lambda r: r.request.method == "PATCH" and "/profile/" in r.url) as saved:
                page.get_by_role("button", name="저장", exact=True).click()
            self.assertEqual(saved.value.status, 200)
            page.reload()
            expect(page.locator("#profile-role")).to_have_value("백엔드")

            # Playwright runs an event loop on this thread; keep ORM work off it.
            with ThreadPoolExecutor(max_workers=1) as executor:
                executor.submit(self.seed_experiences).result()
            page.goto(base + "/experiences")
            page.get_by_role("searchbox", name="역량 필터", exact=True).fill("협업")
            with page.expect_response(lambda r: "/api/v1/experiences/?" in r.url and "competency=" in r.url) as filtered:
                page.get_by_role("button", name="검색·필터 적용").click()
            self.assertEqual(filtered.value.status, 200)
            self.assertEqual(filtered.value.json()["count"], 1)
            expect(page.get_by_role("link", name="협업 프로젝트")).to_be_visible()
            expect(page.get_by_role("link", name="미분석 프로젝트")).to_have_count(0)
            page.reload()
            expect(page.get_by_role("searchbox", name="역량 필터", exact=True)).to_have_value("협업")
            page.get_by_role("searchbox", name="역량 필터", exact=True).fill("없는역량")
            page.get_by_role("button", name="검색·필터 적용").click()
            expect(page.get_by_text("조건에 맞는 경험이 없어요.")).to_be_visible()
            page.get_by_role("button", name="필터 초기화").click()
            expect(page.get_by_role("link", name="미분석 프로젝트")).to_be_visible()
            page.go_back()
            expect(page.get_by_role("searchbox", name="역량 필터", exact=True)).to_have_value("없는역량")
            page.go_forward()
            expect(page.get_by_role("searchbox", name="역량 필터", exact=True)).to_have_value("")

            page.get_by_role("button", name="+ 경험 등록", exact=True).click()
            page.locator("#exp-title").fill("브라우저 경험")
            page.locator("#exp-start").fill("2026-12-01")
            page.get_by_role("button", name="등록", exact=True).click()
            page.get_by_role("link", name="브라우저 경험").click()
            page.get_by_role("button", name="수정", exact=True).click()
            page.locator("#exp-title").fill("수정된 경험")
            page.get_by_role("button", name="저장", exact=True).click()
            expect(page.get_by_role("heading", name="수정된 경험", exact=True)).to_be_visible()
            page.get_by_role("button", name="삭제", exact=True).click()
            page.get_by_role("dialog").get_by_role("button", name="삭제", exact=True).click()
            expect(page).to_have_url(base + "/experiences")

            page.goto(base + "/applications")
            page.get_by_role("button", name="+ 지원 등록", exact=True).click()
            page.locator("#app-company").fill("브라우저기업")
            page.locator("#app-role").fill("개발")
            page.get_by_role("button", name="등록", exact=True).click()
            expect(page.get_by_role("heading", name="브라우저기업 · 개발", exact=True)).to_be_visible()
            application_id = int(page.url.rsplit("/", 1)[-1])
            page.get_by_role("button", name="+ 전형 추가", exact=True).click()
            page.locator("#stage-new").select_option("interview")
            page.locator("#stage-memo-new").fill("면접 준비")
            page.get_by_role("button", name="저장", exact=True).click()
            expect(page.locator(".timeline-item")).to_have_count(1)
            page.locator(".timeline-item").get_by_role("button", name="수정", exact=True).click()
            page.locator('.stage-form select[id^="stage-outcome-"]').select_option("pass")
            page.get_by_role("button", name="저장", exact=True).click()
            expect(page.locator(".timeline-item").get_by_text("합격", exact=True)).to_be_visible()
            page.reload()
            expect(page.locator(".timeline-item").get_by_text("합격", exact=True)).to_be_visible()
            page.locator(".timeline-item").get_by_role("button", name="삭제", exact=True).click()
            page.get_by_role("dialog").get_by_role("button", name="삭제", exact=True).click()
            expect(page.locator(".timeline-item")).to_have_count(0)
            page.get_by_role("button", name="수정", exact=True).click()
            page.locator("#app-company").fill("수정기업")
            page.get_by_role("button", name="저장", exact=True).click()
            expect(page.get_by_role("heading", name="수정기업 · 개발", exact=True)).to_be_visible()
            page.get_by_role("button", name="삭제", exact=True).click()
            page.get_by_role("dialog").get_by_role("button", name="삭제", exact=True).click()
            expect(page).to_have_url(base + "/applications")
            for path in (f"/experiences/{foreign.pk}/", f"/applications/{foreign_app.pk}/"):
                self.assertEqual(page.request.get(base + "/api/v1" + path).status, 404)
            with page.expect_response(lambda r: "/auth/logout/" in r.url) as logout:
                page.get_by_role("button", name="로그아웃", exact=True).click()
            self.assertEqual(logout.value.status, 204)
            expect(page.get_by_role("button", name="로그아웃", exact=True)).to_have_count(0)
            page.goto(base + "/profile")
            expect(page).to_have_url(re.compile(r"/login\?redirect="))
            self.assertEqual(page_errors, [])
            browser.close()
        self.assertFalse(Application.objects.filter(pk=application_id).exists())
        self.assertFalse(StageRecord.objects.filter(application_id=application_id).exists())
