"""Aptitude quiz flows on the real Vue/API stack, isolated SQLite and dynamically allocated ports.

Run: python backend/manage.py test careers.aptitude_ui_checks --settings=config.browser_test_settings
"""
from datetime import timedelta
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
import re
import time
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import LiveServerTestCase, override_settings
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from applications.models import Application

from .models import JobPosting

PASSWORD = "CareerZip!2026-long"
# Clicking the first option of every question gives 진취형 4 · 탐구형 3 (see optionsOf in utils/aptitude.js).
FIRST_OPTION_RESULT = "진취형 · 앞장서는 리더"


@override_settings(DEBUG=True, SESSION_COOKIE_SECURE=False, CSRF_COOKIE_SECURE=False)
class AptitudeUITests(LiveServerTestCase):
    host = "127.0.0.1"

    @classmethod
    def setUpClass(cls):
        if connection.creation.is_in_memory_db(connection.settings_dict["NAME"]):
            raise RuntimeError("Use --settings=config.browser_test_settings")
        super().setUpClass()
        frontend = Path(__file__).resolve().parents[2] / "frontend"
        with socket.socket() as sock:
            sock.bind((cls.host, 0))
            port = sock.getsockname()[1]
        cls.base = f"http://{cls.host}:{port}"
        # Override the proxy only for this Vite process; leave development ports alone.
        with tempfile.NamedTemporaryFile(mode="w", suffix=".mjs", prefix=".aptitude-test-",
                                         dir=frontend, encoding="utf-8", delete=False) as config:
            config.write("import base from './vite.config.js';\nexport default {...base, server: {"
                         "...base.server, proxy: {'/api': {changeOrigin: false, target: "
                         + json.dumps(cls.live_server_url) + "}}}};\n")
            config_path = Path(config.name)
        cls.addClassCleanup(config_path.unlink, missing_ok=True)
        cls.vite = subprocess.Popen(
            ["node", str(frontend / "node_modules/vite/bin/vite.js"), "--config", str(config_path),
             "--host", cls.host, "--port", str(port), "--strictPort"], cwd=frontend,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        cls.addClassCleanup(cls.vite.wait, timeout=10)
        cls.addClassCleanup(cls.vite.terminate)
        for _ in range(100):
            if cls.vite.poll() is not None:
                raise RuntimeError("Test Vite failed to start")
            try:
                with urlopen(cls.base, timeout=1):
                    break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Test Vite startup timed out")

    def setUp(self):
        today = timezone.localdate()
        for identifier, category, deadline in (
            ("biz-1", "사업관리", today + timedelta(days=5)),
            ("biz-2", "사업관리, 경영.회계.사무", today + timedelta(days=9)),
            ("biz-closed", "사업관리", today - timedelta(days=1)),
            ("sales-1", "영업판매", today + timedelta(days=3)),
            ("lab-1", "연구", today + timedelta(days=4)),
        ):
            JobPosting.objects.create(
                source="aptitude-ui", provider_id=identifier, title=f"{category} 공고 {identifier}",
                organization="검증기관", region="부산", career="신입", job_category=category,
                open_date=today - timedelta(days=2), deadline=deadline, keywords=[],
                fetched_at=timezone.now(), source_url="https://example.com/" + identifier,
            )
        users = get_user_model().objects
        users.create_user(username="apt-role", password=PASSWORD, target_role="백엔드")
        self.no_role_id = users.create_user(username="apt-empty", password=PASSWORD).pk

    def new_page(self, browser, **options):
        page = browser.new_page(**options)
        page.route("**/api/v1/job-postings/refresh/", lambda route: route.fulfill(json={"status": "recent"}))
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        return page, errors

    def login(self, page, username):
        page.goto(self.base + "/login")
        page.locator("#login-username").fill(username)
        page.locator("#login-password").fill(PASSWORD)
        page.get_by_role("button", name="로그인", exact=True).click()
        expect(page.get_by_role("button", name="로그아웃", exact=True)).to_be_visible()

    # The ORM cannot run inside Playwright's event loop, so read the saved value through the API.
    def target_role(self, page):
        return page.request.get(self.base + "/api/v1/profile/").json()["target_role"]

    def finish_quiz(self, page):
        quiz = page.get_by_role("region", name="퀴즈 문항")
        for number in range(1, 13):
            expect(quiz).to_contain_text(f"Q{number} / 12")
            quiz.locator(".option").first.click()
        expect(page.locator("#result-title")).to_have_text(FIRST_OPTION_RESULT)

    def test_guest_quiz_result_counts_links_and_saved_result(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page, errors = self.new_page(browser)
            page.goto(self.base + "/aptitude")
            expect(page.get_by_role("button", name="지난 결과 보기", exact=False)).to_have_count(0)
            page.get_by_role("button", name="퀴즈 시작하기", exact=True).click()
            quiz = page.get_by_role("region", name="퀴즈 문항")
            back = quiz.get_by_role("button", name="← 이전 문항")
            expect(back).to_be_disabled()
            expect(page.get_by_role("progressbar")).to_have_attribute("aria-valuenow", "0")
            first_question = quiz.locator(".question").inner_text()
            quiz.locator(".option").first.click()
            expect(quiz).to_contain_text("Q2 / 12")
            expect(page.get_by_role("progressbar")).to_have_attribute("aria-valuenow", "8")
            expect(quiz.locator(".question")).to_be_focused()
            back.click()
            expect(quiz.locator(".question")).to_have_text(first_question)
            self.finish_quiz(page)

            scores = page.get_by_role("region", name="성향 점수")
            expect(scores.locator("li.top")).to_contain_text("진취형")
            expect(scores.locator("li.top")).to_contain_text("4 / 6")
            expect(page.get_by_text("두 번째로 강한 성향은", exact=False)).to_contain_text("탐구형")
            categories = page.get_by_role("region", name="진취형에게 맞는 직종")
            business = categories.locator(".category").filter(has_text="사업관리")
            expect(business).to_contain_text("지금 접수 중 2건")
            expect(categories.locator(".category").filter(has_text="영업판매")).to_contain_text("지금 접수 중 1건")
            expect(categories.get_by_role("button", name="희망 직무로 저장")).to_have_count(0)
            expect(categories.get_by_role("link", name="로그인")).to_have_attribute(
                "href", "/login?redirect=/aptitude")

            business.get_by_role("link", name="공고 보기").click()
            expect(page).to_have_url(re.compile(r"/jobs\?"))
            self.assertEqual(parse_qs(urlsplit(page.url).query), {"job_category": ["사업관리"], "status": ["open"]})
            expect(page.locator("h1")).to_contain_text("2건")
            page.goto(self.base + "/aptitude")
            page.get_by_role("button", name="지난 결과 보기 · 진취형", exact=True).click()
            expect(page.locator("#result-title")).to_have_text(FIRST_OPTION_RESULT)
            self.assertEqual(errors, [])

    def test_member_saves_target_role_with_confirmation_and_recommendations_follow(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page, errors = self.new_page(browser)
            self.login(page, "apt-role")
            page.goto(self.base + "/aptitude")
            page.get_by_role("button", name="퀴즈 시작하기", exact=True).click()
            self.finish_quiz(page)
            business = page.locator(".category").filter(has_text="사업관리")
            business.get_by_role("button", name="희망 직무로 저장").click()
            confirm = business.get_by_role("group", name="희망 직무 변경 확인")
            expect(confirm).to_contain_text("지금 희망 직무 ‘백엔드’을(를) ‘사업관리’(으)로 바꿀까요?")
            confirm.get_by_role("button", name="취소").click()
            expect(confirm).to_have_count(0)
            self.assertEqual(self.target_role(page), "백엔드")

            business.get_by_role("button", name="희망 직무로 저장").click()
            with page.expect_response(lambda r: r.url.endswith("/api/v1/profile/") and
                                      r.request.method == "PATCH") as saved:
                confirm.get_by_role("button", name="바꾸기").click()
            self.assertEqual(saved.value.status, 200)
            expect(business.get_by_text("희망 직무", exact=True)).to_be_visible()
            self.assertEqual(self.target_role(page), "사업관리")
            data = page.request.get(self.base + "/api/v1/job-posting-recommendations/").json()
            self.assertEqual({item["matched_role"] for item in data["results"]}, {"사업관리"})
            self.assertEqual(len(data["results"]), 2)

            # The result belongs to this member, not to the guest slot.
            page.goto(self.base + "/aptitude")
            expect(page.get_by_role("button", name="지난 결과 보기 · 진취형", exact=True)).to_be_visible()
            self.assertEqual(page.evaluate("localStorage.getItem('cz-aptitude-guest')"), None)
            self.assertEqual(errors, [])

    def test_member_without_role_saves_directly_and_mobile_layout_fits(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page, errors = self.new_page(browser, viewport={"width": 320, "height": 720})
            self.login(page, "apt-empty")
            page.goto(self.base + "/aptitude")
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
            page.get_by_role("button", name="퀴즈 시작하기", exact=True).click()
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
            self.finish_quiz(page)
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
            sales = page.locator(".category").filter(has_text="영업판매")
            sales.get_by_role("button", name="희망 직무로 저장").click()
            expect(page.get_by_role("group", name="희망 직무 변경 확인")).to_have_count(0)
            expect(sales.get_by_text("희망 직무", exact=True)).to_be_visible()
            self.assertEqual(self.target_role(page), "영업판매")

            # A broken browser copy is ignored and the account copy brings the result back.
            broken = f"localStorage.setItem('cz-aptitude-{self.no_role_id}', '{{broken')"
            page.evaluate(broken)
            page.reload()
            expect(page.get_by_role("button", name=re.compile("^지난 결과 보기"))).to_be_visible()
            # Without an account copy, broken browser data starts fresh instead of breaking the page.
            token = next(c["value"] for c in page.context.cookies() if c["name"] == "csrftoken")
            removed = page.request.delete(self.base + "/api/v1/storage/aptitude/", headers={"X-CSRFToken": token})
            self.assertEqual(removed.status, 204)
            page.evaluate(broken)
            page.reload()
            expect(page.get_by_role("button", name="퀴즈 시작하기", exact=True)).to_be_visible()
            expect(page.get_by_role("button", name="지난 결과 보기", exact=False)).to_have_count(0)
            self.assertEqual(errors, [])

    def test_home_floating_bubble_links_shows_result_and_closes(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            # The bubble bobs; reduced motion stops it so clicks land on a stable target.
            page, errors = self.new_page(browser, reduced_motion="reduce")
            self.login(page, "apt-empty")
            page.goto(self.base + "/")
            bubble = page.get_by_role("complementary", name="직무 성향 퀴즈 안내")
            expect(bubble).to_contain_text("나랑 잘 맞는 직무는?")
            bubble.get_by_role("link").click()
            expect(page).to_have_url(self.base + "/aptitude")
            page.get_by_role("button", name="퀴즈 시작하기", exact=True).click()
            self.finish_quiz(page)
            page.goto(self.base + "/")
            expect(bubble).to_contain_text(FIRST_OPTION_RESULT)
            expect(bubble).to_contain_text("결과 다시 보기")
            bubble.get_by_role("button", name="퀴즈 안내 닫기").click()
            expect(bubble).to_have_count(0)
            page.reload()
            expect(page.get_by_role("heading", name="나의 경험 보관함")).to_be_visible()
            expect(bubble).to_have_count(0)
            self.assertEqual(errors, [])

    def test_records_follow_the_account_to_another_browser(self):
        owner = get_user_model().objects.get(username="apt-empty")
        application = Application.objects.create(owner=owner, company="다른 컴퓨터 기업", role="개발")
        essays_url = self.base + f"/applications/{application.pk}/essays"

        def storage_put(name):
            return lambda r: f"/api/v1/storage/{name}" in r.url and r.request.method == "PUT"

        with sync_playwright() as pw, pw.chromium.launch() as browser:
            first, errors = self.new_page(browser)
            self.login(first, "apt-empty")
            first.goto(self.base + "/aptitude")
            first.get_by_role("button", name="퀴즈 시작하기", exact=True).click()
            with first.expect_response(storage_put("aptitude/")) as saved:
                self.finish_quiz(first)
            self.assertEqual(saved.value.status, 200)
            first.goto(self.base + "/goals")
            with first.expect_response(lambda r: "/api/v1/goal-planner/" in r.url and r.request.method == "PUT") as saved:
                first.get_by_role("button", name="예시로 시작하기", exact=True).click()
            self.assertEqual(saved.value.status, 200)
            first.goto(essays_url)
            first.locator("#essay-question").fill("다른 컴퓨터에서 이어 쓸 문항")
            with first.expect_response(storage_put("essay-draft-")) as saved:
                first.get_by_label("초안", exact=True).fill("첫 번째 컴퓨터에서 쓰던 초안")
            self.assertEqual(saved.value.status, 200)

            # A new browser page has its own empty storage, like another computer.
            second, second_errors = self.new_page(browser)
            self.login(second, "apt-empty")
            second.goto(self.base + "/aptitude")
            expect(second.get_by_role("button", name=re.compile("^지난 결과 보기 · 진취형"))).to_be_visible()
            second.goto(self.base + "/goals")
            expect(second.get_by_role("checkbox", name="채용공고 확인")).to_be_visible()
            expect(second.get_by_role("region", name="예시로 시작하기")).to_have_count(0)
            second.goto(essays_url)
            expect(second.locator("#essay-question")).to_have_value("다른 컴퓨터에서 이어 쓸 문항")
            expect(second.get_by_label("초안", exact=True)).to_have_value("첫 번째 컴퓨터에서 쓰던 초안")
            expect(second.get_by_text("자동 저장해 둔 초안을 복구했어요.")).to_be_visible()

            # Logging out removes this browser's copies while the account keeps the records.
            second.get_by_role("button", name="로그아웃", exact=True).click()
            expect(second.get_by_role("button", name="로그아웃", exact=True)).to_have_count(0)
            copies = second.evaluate("""Object.keys(localStorage).filter((key) =>
                key.startsWith('cz-essay-draft:') ||
                (key.startsWith('cz-aptitude-') && key !== 'cz-aptitude-guest'))""")
            self.assertEqual(copies, [])
            self.login(second, "apt-empty")
            second.goto(self.base + "/goals")
            expect(second.get_by_role("checkbox", name="채용공고 확인")).to_be_visible()
            self.assertEqual(errors + second_errors, [])

