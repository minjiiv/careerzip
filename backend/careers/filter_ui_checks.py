"""Real Vue/API filter flows, isolated SQLite and dynamically allocated ports.

Run: python backend/manage.py test careers.filter_ui_checks --settings=config.browser_test_settings
"""
from datetime import timedelta
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import tempfile
import time
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import urlopen

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import LiveServerTestCase, override_settings
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from .models import JobPosting


@override_settings(DEBUG=True, SESSION_COOKIE_SECURE=False, CSRF_COOKIE_SECURE=False)
class JobFilterUITests(LiveServerTestCase):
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
        with tempfile.NamedTemporaryFile(mode="w", suffix=".mjs", prefix=".filter-test-",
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
        for index in range(25):
            self.posting(str(index), title=f"개발 공고 {index:02d}",
                         open_date=today - timedelta(days=1), deadline=today + timedelta(days=5))
        self.posting("future", title="예정 공고", open_date=today + timedelta(days=1),
                     deadline=today + timedelta(days=8), region="서울", career="경력", job_category="행정")
        self.posting("closed", title="마감 공고", open_date=today - timedelta(days=3),
                     deadline=today - timedelta(days=1), region="대전")
        self.posting("unknown", title="미상 공고", open_date=None, deadline=today + timedelta(days=5))

    def posting(self, identifier, **fields):
        values = dict(source="filter-ui", provider_id=identifier, organization="검증기관",
                      region="부산, 경남", career="신입·경력", job_category="개발·전산",
                      fetched_at=timezone.now(), source_url="https://example.com/" + identifier)
        values.update(fields)
        return JobPosting.objects.create(**values)

    def open_page(self, browser, query=None, **options):
        page = browser.new_page(**options)
        # No collection service is called; refresh requests are independent of filter tests.
        page.route("**/api/v1/job-postings/refresh/", lambda route: route.fulfill(json={"status": "unavailable"}))
        page.goto(self.base + "/jobs" + ("?" + urlencode(query) if query else ""))
        return page

    def test_each_filter_and_combination_history_pagination(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = self.open_page(browser)
            for query, expected in (({"status": "upcoming"}, 1), ({"region": "서울"}, 1),
                                    ({"career": "신입"}, 27), ({"job_category": "행정"}, 1)):
                page.goto(self.base + "/jobs?" + urlencode(query))
                expect(page.locator("h1")).to_contain_text(f"{expected}건")
                for key, value in query.items():
                    expect(page.locator(f"#job-{key}")).to_have_value(value)
            conditions = {"q": "개발", "status": "open", "region": "부산", "career": "신입", "job_category": "전산"}
            page.goto(self.base + "/jobs?" + urlencode(conditions))
            expect(page.locator(".job")).to_have_count(20)
            with page.expect_response(lambda r: "/job-postings/?" in r.url and "page=2" in r.url) as response:
                page.get_by_role("button", name="다음", exact=True).click()
            self.assertEqual(response.value.json()["count"], 25)
            self.assertEqual(parse_qs(urlsplit(response.value.url).query),
                             {**{("search" if k == "q" else k): [v] for k, v in conditions.items()}, "page": ["2"]})
            expect(page.locator(".job")).to_have_count(5)
            page.reload()
            expect(page.locator(".job")).to_have_count(5)
            # A shared URL can put keys in any order; it must still fetch results.
            page.goto(self.base + "/jobs?" + urlencode({"page": "2", **dict(reversed(list(conditions.items())))}))
            expect(page.locator(".job")).to_have_count(5)
            page.get_by_role("combobox", name="지역", exact=True).select_option("서울")
            # Editing does not apply until Enter or the search button.
            expect(page.locator(".job")).to_have_count(5)
            page.get_by_role("button", name="검색", exact=True).click()
            expect(page.get_by_text("조건에 맞는 공고가 없어요.", exact=True)).to_be_visible()
            self.assertNotIn("page=", page.url)
            expect(page.get_by_label("지역", exact=True)).to_have_value("서울")
            page.go_back()
            expect(page.locator(".job")).to_have_count(5)
            expect(page.get_by_label("지역", exact=True)).to_have_value("부산")
            page.go_forward()
            expect(page.get_by_text("조건에 맞는 공고가 없어요.", exact=True)).to_be_visible()
            page.get_by_role("button", name="전체 초기화", exact=True).click()
            expect(page).to_have_url(self.base + "/jobs")
            expect(page.locator(".job")).to_have_count(20)
            for key in conditions:
                expect(page.locator("#job-search" if key == "q" else f"#job-{key}")).to_have_value("")

    def test_status_labels_empty_filter_and_malformed_urls(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = self.open_page(browser, timezone_id="America/Los_Angeles")
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            for value, label in (("open", "접수 중"), ("upcoming", "접수 예정"), ("closed", "마감"), ("unknown", "상태 미상")):
                page.goto(self.base + "/jobs?status=" + value)
                expect(page.locator(".job").first.locator(".chip").first).to_have_text(label)
                if value != "open":
                    expect(page.locator(".job .d-day").first).to_have_text(label)
                else:
                    expect(page.locator(".job .d-day").first).to_have_text("D-5")
                expect(page.get_by_role("region", name="맞춤 채용공고")).to_have_count(0)
                expect(page.get_by_role("heading", name="조건에 맞는 공고", exact=True)).to_be_visible()
            page.goto(self.base + "/jobs?region=없는지역")
            expect(page.get_by_text("조건에 맞는 공고가 없어요.", exact=True)).to_be_visible()
            expect(page.get_by_role("combobox", name="지역", exact=True)).to_have_value("없는지역")
            page.get_by_role("button", name="필터 초기화", exact=True).click()
            expect(page.locator(".job")).to_have_count(20)
            for query in ("status=invalid&page=-1", "status=open&status=closed&region=a&region=b&page=NaN", "page=999999999999999999999"):
                page.goto(self.base + "/jobs?" + query)
                expect(page).to_have_url(self.base + "/jobs")
                expect(page.locator(".job")).to_have_count(20)
            page.goto(self.base + "/jobs?status=open&page=999")
            expect(page).to_have_url(self.base + "/jobs?status=open")
            expect(page.locator(".job")).to_have_count(20)
            self.assertEqual(errors, [])

    def test_mobile_keyboard_and_api_parameters(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = self.open_page(browser, viewport={"width": 375, "height": 812})
            page.get_by_label("상태", exact=True).select_option("open")
            page.get_by_role("combobox", name="지역", exact=True).select_option("부산")
            for label, value in (("경력", " 신입 "), ("직종", " 전산 ")):
                page.get_by_label(label, exact=True).fill(value)
            page.get_by_label("공고 검색", exact=True).fill(" 개발 ")
            with page.expect_response(lambda r: "/job-postings/?" in r.url and "region=" in r.url) as response:
                page.get_by_label("직종", exact=True).press("Enter")
            self.assertEqual(response.value.status, 200)
            self.assertEqual(response.value.json()["count"], 25)
            self.assertEqual(parse_qs(urlsplit(response.value.url).query),
                             {"search": ["개발"], "status": ["open"], "region": ["부산"], "career": ["신입"], "job_category": ["전산"], "page": ["1"]})
            expect(page.locator(".job")).to_have_count(20)
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
            for label in ("공고 검색", "상태", "지역", "경력", "직종"):
                expect(page.get_by_label(label, exact=True)).to_be_visible()

    def test_bookmark_from_listing_open_saved_application_and_remove_from_detail(self):
        get_user_model().objects.create_user(username="bookmark-owner", password="CareerZip!2026-long")
        posting = JobPosting.objects.get(provider_id="0", source="filter-ui")
        applications_url = self.base + "/api/v1/applications/"
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = self.open_page(browser, {"saved": "1"}, viewport={"width": 375, "height": 812})
            expect(page.get_by_text("로그인하면 저장한 관심 공고를 볼 수 있어요.")).to_be_visible()
            page.get_by_role("button", name="로그인", exact=True).click()
            page.locator("#login-username").fill("bookmark-owner")
            page.locator("#login-password").fill("CareerZip!2026-long")
            page.get_by_role("button", name="로그인", exact=True).click()
            expect(page.get_by_text("저장한 관심 공고가 없어요.", exact=False)).to_be_visible()
            page.get_by_role("button", name="전체 공고 보기", exact=True).click()
            card = page.locator(".job").filter(has=page.get_by_role("link", name=posting.title, exact=True))
            star = card.get_by_role("button", name="관심 공고", exact=True)
            expect(star).to_have_attribute("aria-pressed", "false")
            star.click()
            expect(star).to_have_attribute("aria-pressed", "true")
            self.assertEqual(page.request.get(applications_url).json()["count"], 0)

            page.get_by_role("navigation", name="공고 목록 보기").get_by_role("link", name="관심 공고").click()
            expect(page.locator(".job")).to_have_count(1)
            expect(card).to_be_visible()
            page.reload()
            expect(star).to_have_attribute("aria-pressed", "true")
            card.get_by_role("link", name="지원 관리에 추가").click()
            expect(page.get_by_role("heading", name="지원 정보 확인", exact=True)).to_be_visible()
            expect(page.locator("#app-company")).to_have_value(posting.organization)
            expect(page.locator("#app-role")).to_have_value(posting.job_category)
            page.get_by_role("button", name="등록", exact=True).click()
            expect(page).to_have_url(re.compile(r"/applications/\d+$"))
            self.assertEqual(page.request.get(applications_url).json()["results"][0]["job_posting_id"], posting.pk)

            page.goto(self.base + "/jobs?saved=1")
            card.get_by_role("link", name=posting.title, exact=True).click()
            detail_star = page.get_by_role("button", name="관심 공고", exact=True)
            expect(detail_star).to_have_attribute("aria-pressed", "true")
            detail_star.click()
            expect(detail_star).to_have_attribute("aria-pressed", "false")
            page.get_by_role("link", name="← 관심 공고", exact=True).click()
            expect(page.get_by_text("저장한 관심 공고가 없어요.", exact=False)).to_be_visible()
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))

    def test_background_refresh_retry_and_out_of_order_responses(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            page.clock.install()
            page.route("**/job-postings/refresh/", lambda route: route.fulfill(json={"status": "recent"}))
            page.goto(self.base + "/jobs?status=open&region=부산")
            expect(page.locator(".job")).to_have_count(20)
            with page.expect_response(lambda r: "/job-postings/?" in r.url) as refreshed:
                page.clock.fast_forward(60_000)
            self.assertEqual(parse_qs(urlsplit(refreshed.value.url).query),
                             {"status": ["open"], "region": ["부산"], "page": ["1"]})
            page.route("**/job-postings/?*", lambda route: route.abort())
            with page.expect_event("requestfailed", predicate=lambda req: "/job-postings/?" in req.url):
                page.clock.fast_forward(60_000)
            expect(page.locator(".job")).to_have_count(20)
            expect(page.get_by_role("alert")).to_have_count(0)
            page.unroute("**/job-postings/?*")
            pending = []
            def hold(route):
                if "region=" in route.request.url and "status=open" in route.request.url:
                    pending.append(route)
                else:
                    route.continue_()
            page.route("**/job-postings/?*", hold)
            page.get_by_role("combobox", name="지역", exact=True).select_option("서울")
            with page.expect_request(lambda r: "/job-postings/?" in r.url):
                page.get_by_role("button", name="검색", exact=True).click()
            page.get_by_label("상태", exact=True).select_option("upcoming")
            page.get_by_role("button", name="검색", exact=True).click()
            expect(page.get_by_role("link", name="예정 공고", exact=True)).to_be_visible()
            self.assertEqual(len(pending), 1)
            pending[0].fulfill(json={"count": 1, "results": [{"id": 999, "title": "오래된 응답", "status": "open"}], "as_of": str(timezone.localdate())})
            page.wait_for_timeout(150)
            expect(page.get_by_role("link", name="예정 공고", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="오래된 응답", exact=True)).to_have_count(0)
            page.unroute("**/job-postings/?*", hold)
            page.route("**/job-postings/?*", lambda route: route.abort())
            page.get_by_role("button", name="검색", exact=True).click()
            expect(page.get_by_role("alert")).to_be_visible()
            page.unroute("**/job-postings/?*")
            page.get_by_role("button", name="다시 시도", exact=True).click()
            expect(page.get_by_role("link", name="예정 공고", exact=True)).to_be_visible()

    def test_detail_status_calendar_return_filters_and_existing_application(self):
        from applications.models import Application

        owner = get_user_model().objects.create_user(username="detail-owner", password="CareerZip!2026-long")
        posting = JobPosting.objects.get(provider_id="0", source="filter-ui")
        application = Application.objects.create(owner=owner, job_posting=posting, company="기관", role="개발")
        status_jobs = [(JobPosting.objects.get(provider_id=identifier, source="filter-ui").pk, label)
                       for identifier, label in (("future", "접수 예정"), ("unknown", "상태 미상"), ("closed", "마감"))]
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = self.open_page(browser, {"status": "open", "region": "부산", "page": "2"},
                                  timezone_id="America/Los_Angeles", viewport={"width": 375, "height": 812})
            listing_url = page.url
            page.locator(".job").first.get_by_role("link").first.click()
            expect(page.locator(".big-day")).to_have_text("D-5")
            page.reload()
            page.get_by_role("link", name="← 채용공고", exact=True).click()
            expect(page).to_have_url(listing_url)
            expect(page.locator(".job")).to_have_count(5)
            for job_id, label in status_jobs:
                page.goto(self.base + f"/jobs/{job_id}")
                expect(page.locator(".big-day")).to_have_text(label)
                self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
            # The API calendar controls the countdown even when the browser clock is far away.
            page.clock.install(time=2_524_608_000_000)
            page.goto(self.base + f"/jobs/{posting.pk}")
            expect(page.locator(".big-day")).to_have_text("D-5")
            page.get_by_role("link", name="로그인 후 지원 관리에 추가", exact=True).click()
            page.locator("#login-username").fill(owner.username)
            page.locator("#login-password").fill("CareerZip!2026-long")
            page.get_by_role("button", name="로그인", exact=True).click()
            record = page.get_by_role("link", name="지원 기록 보기", exact=True)
            expect(record).to_have_attribute("href", f"/applications/{application.pk}")
            expect(page.get_by_role("heading", name="지원 정보 확인", exact=True)).to_have_count(0)
            page.get_by_role("button", name="추가 등록", exact=True).click()
            expect(page.get_by_text("이미 지원 관리에 등록한 공고예요.", exact=False)).to_be_visible()
            self.assertEqual(page.request.get(self.base + "/api/v1/applications/").json()["count"], 1)
            page.get_by_role("button", name="등록", exact=True).click()
            expect(page).to_have_url(re.compile(r"/applications/\d+$"))
            self.assertEqual(page.request.get(self.base + "/api/v1/applications/").json()["count"], 2)

    def test_community_category_counts_return_and_unsaved_post_guard(self):
        from community.models import Comment, Post

        owner = get_user_model().objects.create_user(username="post-owner", password="CareerZip!2026-long")
        for index in range(21):
            Post.objects.create(author=owner, title=f"분류 질문 {index}", category="question", body="본문")
        Post.objects.create(author=owner, title="분류 후기", category="review", body="본문")
        post = Post.objects.filter(category="question").order_by("-id").last()
        Comment.objects.create(post=post, author=owner, body="댓글")
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page(viewport={"width": 375, "height": 812})
            page.goto(self.base + "/community?" + urlencode({"q": "분류"}))
            page.get_by_role("navigation", name="게시글 분류").get_by_role("link", name="질문", exact=True).click()
            expect(page.locator(".post-item")).to_have_count(20)
            page.get_by_role("button", name="다음", exact=True).click()
            expect(page.locator(".post-item")).to_have_count(1)
            expect(page.locator(".post-item")).to_contain_text("댓글 1개")
            listing_url = page.url
            page.locator(".post-item").get_by_role("link").click()
            expect(page.get_by_role("heading", name=post.title, level=1, exact=True)).to_be_visible()
            page.reload()
            expect(page.get_by_role("heading", name=post.title, level=1, exact=True)).to_be_visible()
            page.get_by_role("link", name="← 커뮤니티", exact=True).click()
            expect(page).to_have_url(listing_url)
            page.get_by_role("link", name="로그인 후 글쓰기", exact=True).click()
            page.locator("#login-username").fill(owner.username)
            page.locator("#login-password").fill("CareerZip!2026-long")
            page.get_by_role("button", name="로그인", exact=True).click()
            page.locator("#post-title").fill("저장 전 제목")
            page.locator("#post-body").fill("저장 전 본문")
            page.get_by_role("button", name="취소", exact=True).click()
            modal = page.get_by_role("dialog")
            expect(modal).to_be_visible()
            modal.get_by_role("button", name="취소", exact=True).click()
            expect(page.locator("#post-body")).to_have_value("저장 전 본문")
            page.get_by_role("button", name="게시글 저장", exact=True).click()
            expect(page.get_by_role("heading", name="저장 전 제목", exact=True)).to_be_visible()
            expect(modal).to_have_count(0)
            page.get_by_role("link", name="게시글 수정", exact=True).click()
            page.locator("#post-body").fill("버릴 수정 내용")
            # Native refresh confirmation is also registered while dirty.
            self.assertFalse(page.evaluate("window.dispatchEvent(new Event('beforeunload', {cancelable: true}))"))
            page.get_by_role("button", name="취소", exact=True).click()
            modal.get_by_role("button", name="저장하지 않고 이동", exact=True).click()
            expect(page.get_by_text("저장 전 본문", exact=True)).to_be_visible()
            page.get_by_role("link", name="← 커뮤니티", exact=True).click()
            expect(page).to_have_url(listing_url)
            self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))

    def test_pending_sync_preserves_conditions_detail_and_empty_database(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            page.clock.install()
            refresh_methods = []
            def refresh(route):
                refresh_methods.append(route.request.method)
                route.fulfill(json={"status": "pending" if route.request.method == "POST" else "updated",
                                    "last_synced_at": None if route.request.method == "POST" else "2026-12-22T00:00:00Z"})
            page.route("**/job-postings/refresh/", refresh)
            page.goto(self.base + "/jobs?status=upcoming&region=서울")
            expect(page.get_by_text("최신 채용공고 확인 중…", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="예정 공고", exact=True)).to_be_visible()
            with page.expect_response(lambda r: "/job-postings/?" in r.url) as refreshed:
                page.clock.fast_forward(1_500)
            self.assertEqual(refresh_methods, ["POST", "GET"])
            self.assertEqual(parse_qs(urlsplit(refreshed.value.url).query),
                             {"status": ["upcoming"], "region": ["서울"], "page": ["1"]})
            expect(page.get_by_text("잡알리오 갱신 완료", exact=True)).to_be_visible()
            page.get_by_role("link", name="예정 공고", exact=True).click()
            expect(page).to_have_url(re.compile(r"/jobs/\d+\?returnTo="))
            expect(page.get_by_role("heading", name="예정 공고", level=1, exact=True)).to_be_visible()
            page.go_back()
            expect(page).to_have_url(self.base + "/jobs?status=upcoming&region=" + "%EC%84%9C%EC%9A%B8")
            expect(page.get_by_label("상태", exact=True)).to_have_value("upcoming")
            expect(page.get_by_role("link", name="예정 공고", exact=True)).to_be_visible()
            page.route("**/job-postings/?*", lambda route: route.fulfill(json={
                "count": 0, "results": [], "as_of": str(timezone.localdate()), "last_synced_at": None}))
            page.get_by_role("button", name="검색", exact=True).click()
            expect(page.get_by_text("조건에 맞는 공고가 없어요.", exact=True)).to_be_visible()
            page.get_by_role("button", name="전체 초기화", exact=True).click()
            expect(page.get_by_text("등록된 채용공고가 없어요.", exact=True)).to_be_visible()
