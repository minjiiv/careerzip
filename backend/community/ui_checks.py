"""WBS 3.3 Vue + Django flows with synthetic data in a temporary test DB.

Run: manage.py test community.ui_checks --settings=config.browser_test_settings
Requires frontend/node_modules, Playwright Chromium, and free ports 8000/5173.
"""
from datetime import datetime, time as clock_time, timedelta
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.request import urlopen
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import LiveServerTestCase, override_settings
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from careers.models import JobPosting
from applications.models import Application, Essay
from .models import Comment, Post


@override_settings(DEBUG=True, SESSION_COOKIE_SECURE=False, CSRF_COOKIE_SECURE=False)
class JobsCommunityUITests(LiveServerTestCase):
    host = "127.0.0.1"
    port = 8000
    fixtures = ["community_sample"]
    base = "http://127.0.0.1:5173"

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
                with urlopen(cls.base, timeout=1):
                    break
            except OSError:
                time.sleep(0.1)
        else:
            raise RuntimeError("Vite startup timed out.")

    def setUp(self):
        for username, role, skills, staff in (
            ("ui-author", "백엔드", ["Python"], False),
            ("ui-reader", "백엔드", ["Python"], False),
            ("ui-staff", "백엔드", ["Python"], True),
            ("ui-empty", "", [], False),
            ("ui-no-match", "없는검증직무", [], False),
        ):
            user = get_user_model().objects.create_user(
                username=username, password="CareerZip!2026-long", target_role=role,
                skills=skills, is_staff=staff,
            )
            if username == "ui-author":
                self.author = user
        today = timezone.localdate()
        for index in range(23):
            job = JobPosting.objects.create(
                source="ui-test", provider_id=str(index),
                title="전용 검색 공고" if index == 0 else f"브라우저 공고 {index}",
                organization="브라우저기관", job_category="백엔드", region="부산", career="신입",
                open_date=today - timedelta(days=3) if index != 22 else None,
                deadline=today + timedelta(days=7) if index != 21 else today - timedelta(days=1),
                keywords=["Python"], fetched_at=timezone.now(),
                source_url=f"https://example.com/jobs/{index}" if index != 22 else "javascript:alert(1)",
            )
            if index == 0:
                self.job_id = job.pk
            if index == 22:
                self.unsafe_job_id = job.pk
        self.post = Post.objects.create(
            author=self.author, title="작성자 원본", category="free", body="공개 본문",
        )
        for index in range(20):
            Post.objects.create(author=self.author, title=f"페이지 게시글 {index}", category="free", body="본문")
        for index in range(21):
            Comment.objects.create(post=self.post, author=self.author, body=f"페이지 댓글 {index}")

    def login(self, page, username):
        page.goto(self.base + "/login")
        page.locator("#login-username").fill(username)
        page.locator("#login-password").fill("CareerZip!2026-long")
        page.get_by_role("button", name="로그인", exact=True).click()
        expect(page.get_by_role("button", name="로그아웃", exact=True)).to_be_visible()

    def logout(self, page):
        with page.expect_response(lambda r: "/auth/logout/" in r.url) as response:
            page.get_by_role("button", name="로그아웃", exact=True).click()
        self.assertEqual(response.value.status, 204)
        expect(page.get_by_role("button", name="로그아웃", exact=True)).to_have_count(0)

    def test_public_lists_search_pagination_details_and_error_recovery(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(self.base + "/jobs")
            expect(page.get_by_role("link", name="로그인하고 추천받기")).to_be_visible()
            expect(page.locator("article")).to_have_count(20)
            page.get_by_role("button", name="다음", exact=True).click()
            expect(page).to_have_url(self.base + "/jobs?page=2")
            expect(page.locator("article")).to_have_count(3)
            page.reload()
            expect(page.locator("article")).to_have_count(3)
            page.get_by_role("searchbox", name="공고 검색").fill("전용 검색 공고")
            with page.expect_response(lambda r: "/api/v1/job-postings/?" in r.url and "search=" in r.url) as response:
                page.get_by_role("button", name="검색", exact=True).click()
            self.assertEqual(response.value.status, 200)
            self.assertEqual(response.value.json()["count"], 1)
            expect(page.locator("article")).to_have_count(1)
            page.reload()
            expect(page.get_by_role("searchbox", name="공고 검색")).to_have_value("전용 검색 공고")
            page.get_by_role("link", name="전용 검색 공고", exact=True).click()
            expect(page.get_by_role("heading", name="전용 검색 공고", exact=True)).to_be_visible()
            original = page.get_by_role("link", name="공고 원문 보기 ↗")
            expect(original).to_have_attribute("href", "https://example.com/jobs/0")
            expect(original).to_have_attribute("rel", "noopener noreferrer")
            page.get_by_role("link", name="로그인 후 지원 관리에 추가").click()
            expect(page).to_have_url(re.compile(r"/login\?redirect="))
            page.goto(self.base + f"/jobs/{self.unsafe_job_id}")
            expect(page.get_by_role("heading", name="브라우저 공고 22", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="공고 원문 보기 ↗")).to_have_count(0)
            page.goto(self.base + "/jobs/999999")
            expect(page.get_by_role("alert")).to_contain_text("요청한 정보를 찾을 수 없어요.")

            page.goto(self.base + "/community")
            expect(page.locator(".post-item")).to_have_count(20)
            page.get_by_role("button", name="다음", exact=True).click()
            expect(page.locator(".post-item")).to_have_count(3)
            page.get_by_role("searchbox", name="게시글 검색").fill("작성자 원본")
            page.get_by_role("button", name="검색", exact=True).click()
            expect(page.locator(".post-item")).to_have_count(1)
            page.get_by_role("link", name="작성자 원본", exact=True).click()
            expect(page.locator(".comment-item")).to_have_count(20)
            expect(page.get_by_role("button", name="게시글 삭제", exact=True)).to_have_count(0)
            expect(page.get_by_role("link", name="로그인 후 댓글 작성")).to_be_visible()
            page.get_by_role("button", name="다음", exact=True).click()
            expect(page.locator(".comment-item")).to_have_count(1)
            page.reload()
            expect(page.locator(".comment-item")).to_have_count(1)
            page.goto(self.base + "/community/new")
            expect(page).to_have_url(re.compile(r"/login\?redirect="))
            page.goto(self.base + "/community/999999")
            expect(page.get_by_role("alert")).to_contain_text("요청한 정보를 찾을 수 없어요.")

            page.route("**/api/v1/job-postings/?*", lambda route: route.abort())
            page.goto(self.base + "/jobs")
            expect(page.get_by_role("alert")).to_contain_text("서버에 연결할 수 없어요.")
            page.unroute("**/api/v1/job-postings/?*")
            page.get_by_role("button", name="다시 시도", exact=True).click()
            expect(page.locator("article")).to_have_count(20)
            page.get_by_role("searchbox", name="공고 검색").fill("없는공고검증")
            page.get_by_role("button", name="검색", exact=True).click()
            expect(page.get_by_text("조건에 맞는 공고가 없어요.")).to_be_visible()
            page.get_by_role("button", name="필터 초기화", exact=True).click()
            expect(page.locator("article")).to_have_count(20)
            page.route("**/api/v1/posts/?*", lambda route: route.abort())
            page.goto(self.base + "/community")
            expect(page.get_by_role("alert")).to_contain_text("서버에 연결할 수 없어요.")
            page.unroute("**/api/v1/posts/?*")
            page.get_by_role("button", name="다시 시도", exact=True).click()
            expect(page.locator(".post-item")).to_have_count(20)
            self.assertEqual(errors, [])

    def test_recommendations_home_profile_empty_and_job_to_application(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            self.login(page, "ui-author")
            page.goto(self.base + "/jobs")
            recommendations = page.get_by_role("region", name="맞춤 채용공고", exact=True)
            expect(recommendations.locator("li")).to_have_count(5)
            expect(recommendations).to_contain_text("일치 기술·역량: Python")
            expect(recommendations).to_contain_text("직무: 백엔드")
            expect(recommendations.get_by_role("link", name="브라우저 공고 21", exact=True)).to_have_count(0)
            expect(recommendations.get_by_role("link", name="브라우저 공고 22", exact=True)).to_have_count(0)
            page.route("**/api/v1/job-posting-recommendations/", lambda route: route.abort())
            page.reload()
            expect(recommendations.get_by_role("alert")).to_contain_text("서버에 연결할 수 없어요.")
            page.unroute("**/api/v1/job-posting-recommendations/")
            recommendations.get_by_role("button", name="추천 다시 시도").click()
            expect(recommendations.locator("li")).to_have_count(5)
            page.goto(self.base + "/")
            expect(page.get_by_role("region", name="맞춤 채용공고").locator("li")).to_have_count(5)
            page.goto(self.base + f"/jobs/{self.job_id}")
            page.get_by_role("button", name="지원 관리에 추가", exact=True).click()
            expect(page.locator("#app-company")).to_have_value("브라우저기관")
            expect(page.locator("#app-role")).to_have_value("백엔드")
            with page.expect_response(lambda r: "/api/v1/applications/" in r.url and r.request.method == "POST") as response:
                page.get_by_role("button", name="등록", exact=True).click()
            self.assertEqual(response.value.status, 201)
            self.assertEqual(response.value.json()["job_posting_id"], self.job_id)
            expect(page.get_by_role("heading", name="브라우저기관 · 백엔드", exact=True)).to_be_visible()
            self.logout(page)
            self.login(page, "ui-empty")
            page.goto(self.base + "/jobs")
            page.get_by_role("link", name="프로필에서 희망 직무나 기술을 입력해 주세요.").click()
            page.locator("#profile-role").fill("백엔드")
            with page.expect_response(lambda r: "/api/v1/profile/" in r.url and r.request.method == "PATCH") as response:
                page.get_by_role("button", name="저장", exact=True).click()
            self.assertEqual(response.value.status, 200)
            page.goto(self.base + "/jobs")
            expect(page.get_by_role("region", name="맞춤 채용공고").locator("li")).to_have_count(5)
            self.logout(page)
            self.login(page, "ui-no-match")
            page.goto(self.base + "/jobs")
            expect(page.get_by_text("현재 조건에 맞는 접수 중 공고가 없어요.")).to_be_visible()
            self.assertEqual(errors, [])

    def test_post_comment_crud_pagination_and_reader_staff_permissions(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            self.login(page, "ui-author")
            page.goto(self.base + "/community/new")
            page.locator("#post-title").fill("UI 게시글")
            page.locator("#post-body").fill('<img src=x onerror="window.uiInjected=true">공개 내용')
            with page.expect_response(lambda r: "/api/v1/posts/" in r.url and r.request.method == "POST") as response:
                page.get_by_role("button", name="게시글 저장", exact=True).click()
            self.assertEqual(response.value.status, 201)
            expect(page.get_by_role("heading", name="UI 게시글", exact=True)).to_be_visible()
            expect(page.locator(".post-body img")).to_have_count(0)
            expect(page.locator(".post-body")).to_contain_text("<img")
            page.locator("#comment-body-new").fill('<img src=x onerror="window.uiInjected=true">댓글')
            page.get_by_role("button", name="댓글 등록", exact=True).click()
            expect(page.locator(".comment-item")).to_have_count(1)
            expect(page.locator(".comment-body img")).to_have_count(0)
            page.get_by_role("button", name="댓글 수정", exact=True).click()
            page.locator('.comment-item textarea').fill("수정 댓글")
            page.get_by_role("button", name="댓글 저장", exact=True).click()
            expect(page.locator(".comment-body")).to_have_text("수정 댓글")
            page.get_by_role("link", name="게시글 수정", exact=True).click()
            page.locator("#post-title").fill("수정 UI 게시글")
            page.get_by_role("button", name="게시글 저장", exact=True).click()
            expect(page.get_by_role("heading", name="수정 UI 게시글", exact=True)).to_be_visible()
            page.get_by_role("button", name="댓글 삭제", exact=True).click()
            page.get_by_role("dialog").get_by_role("button", name="취소", exact=True).click()
            expect(page.locator(".comment-item")).to_have_count(1)
            page.get_by_role("button", name="댓글 삭제", exact=True).click()
            page.get_by_role("dialog").get_by_role("button", name="삭제", exact=True).click()
            expect(page.locator(".comment-item")).to_have_count(0)
            page.get_by_role("button", name="게시글 삭제", exact=True).click()
            expect(page.get_by_role("dialog")).to_contain_text("게시글과 댓글이 함께 삭제")
            page.get_by_role("dialog").get_by_role("button", name="삭제", exact=True).click()
            expect(page).to_have_url(self.base + "/community")

            page.goto(self.base + f"/community/{self.post.pk}?comment_page=2")
            expect(page.locator(".comment-item")).to_have_count(1)
            page.get_by_role("button", name="댓글 삭제", exact=True).click()
            page.get_by_role("dialog").get_by_role("button", name="삭제", exact=True).click()
            expect(page).to_have_url(self.base + f"/community/{self.post.pk}")
            expect(page.locator(".comment-item")).to_have_count(20)
            page.locator("#comment-body-new").fill("새 마지막 댓글")
            page.get_by_role("button", name="댓글 등록", exact=True).click()
            expect(page).to_have_url(self.base + f"/community/{self.post.pk}?comment_page=2")
            expect(page.locator(".comment-body")).to_have_text("새 마지막 댓글")
            self.logout(page)

            self.login(page, "ui-reader")
            page.goto(self.base + f"/community/{self.post.pk}")
            expect(page.get_by_role("heading", name="작성자 원본", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="게시글 수정", exact=True)).to_have_count(0)
            expect(page.get_by_role("button", name="게시글 삭제", exact=True)).to_have_count(0)
            expect(page.get_by_role("button", name="댓글 수정", exact=True)).to_have_count(0)
            expect(page.get_by_role("button", name="댓글 삭제", exact=True)).to_have_count(0)
            page.goto(self.base + f"/community/{self.post.pk}/edit")
            # 수정 권한이 없으면 상세로 돌려보내며, 목록 복귀용 returnTo 쿼리가 붙을 수 있다.
            expect(page).to_have_url(re.compile(rf"/community/{self.post.pk}(\?returnTo=[^&]*)?$"))
            expect(page.locator("#post-body")).to_have_count(0)
            self.logout(page)

            self.login(page, "ui-staff")
            page.goto(self.base + f"/community/{self.post.pk}")
            expect(page.get_by_role("button", name="게시글 삭제", exact=True)).to_be_visible()
            expect(page.get_by_role("link", name="게시글 수정", exact=True)).to_have_count(0)
            expect(page.get_by_role("button", name="댓글 수정", exact=True)).to_have_count(0)
            expect(page.get_by_role("button", name="댓글 삭제", exact=True)).to_have_count(20)
            page.get_by_role("button", name="게시글 삭제", exact=True).click()
            page.get_by_role("dialog").get_by_role("button", name="삭제", exact=True).click()
            expect(page).to_have_url(self.base + "/community")
            self.assertIsNone(page.evaluate("window.uiInjected ?? null"))
            self.assertEqual(errors, [])

    def test_failed_logout_preserves_session_and_can_be_retried(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            self.login(page, "ui-author")
            page.goto(self.base + "/profile")
            page.route("**/api/v1/auth/logout/", lambda route: route.abort())
            page.get_by_role("button", name="로그아웃", exact=True).click()
            expect(page.get_by_role("button", name="로그아웃", exact=True)).to_be_visible()
            expect(page.get_by_text("서버에 연결할 수 없어요.", exact=True)).to_be_visible()
            self.assertEqual(page.request.get(self.base + "/api/v1/profile/").status, 200)
            page.unroute("**/api/v1/auth/logout/")
            self.logout(page)
            self.assertEqual(page.request.get(self.base + "/api/v1/profile/").status, 403)
            self.assertEqual(errors, [])

    def test_home_upcoming_includes_older_pages_and_uses_local_calendar_date(self):
        today = timezone.localdate()
        nearest = Application.objects.create(
            owner=self.author, company="오래된 등록 임박 지원", role="개발",
            deadline=today + timedelta(days=1),
        )
        Essay.objects.create(application=nearest, question="지원 동기", draft="작성 중인 지원 동기")
        for index in range(20):
            Application.objects.create(
                owner=self.author, company=f"나중 마감 {index}", role="개발",
                deadline=today + timedelta(days=30),
            )
        Application.objects.create(
            owner=self.author, company="어제 마감 지원", role="개발", deadline=today - timedelta(days=1),
        )
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            context = browser.new_context(timezone_id="Asia/Seoul")
            page = context.new_page()
            page.clock.install(time=datetime.combine(today, clock_time(0, 30), ZoneInfo("Asia/Seoul")))
            self.login(page, "ui-author")
            page.goto(self.base + "/")
            upcoming = page.get_by_role("region", name="마감 임박 지원", exact=True)
            rows = upcoming.get_by_role("listitem")
            expect(rows).to_have_count(5)
            expect(rows.first.get_by_role("heading")).to_have_text("오래된 등록 임박 지원 · 개발")
            expect(upcoming.get_by_role("heading", name="어제 마감 지원 · 개발")).to_have_count(0)
            expect(upcoming.get_by_role("link", name="자소서 열기", exact=True)).to_have_count(1)
            rows.first.get_by_role("link", name="자소서 열기", exact=True).click()
            expect(page).to_have_url(self.base + f"/applications/{nearest.pk}/essays")
            expect(page.get_by_label("초안", exact=True)).to_have_value("작성 중인 지원 동기")
            page.goto(self.base + "/")
            rows.first.get_by_role("link", name="지원 상세 · 오래된 등록 임박 지원 · 개발", exact=True).click()
            expect(page).to_have_url(self.base + f"/applications/{nearest.pk}")
            page.goto(self.base + "/")
            upcoming.get_by_role("link", name="전체 일정").click()
            expect(page).to_have_url(self.base + "/applications?view=calendar")
            page.goto(self.base + "/")
            page.route("**/api/v1/applications/?page=2", lambda route: route.abort())
            page.reload()
            expect(upcoming.get_by_role("alert")).to_contain_text("서버에 연결할 수 없어요.")
            expect(upcoming.get_by_text("다가오는 마감이 없어요.")).to_have_count(0)
            page.unroute("**/api/v1/applications/?page=2")
            upcoming.get_by_role("button", name="지원 일정 다시 시도").click()
            expect(rows.first.get_by_role("heading")).to_have_text("오래된 등록 임박 지원 · 개발")
            page.goto(self.base + "/applications")
            expired = page.get_by_role("row").filter(has=page.get_by_role("link", name="어제 마감 지원", exact=True))
            expect(expired.locator(".text-danger")).to_have_count(0)
            expect(expired.locator(".text-muted-cz")).to_contain_text("D+1")

    def test_essay_browser_drafts_recover_by_application_and_question(self):
        application = Application.objects.create(owner=self.author, company="초안 복구 기업", role="개발")
        another = Application.objects.create(owner=self.author, company="다른 지원 기업", role="개발")
        Essay.objects.create(application=application, question="첫 번째 문항", draft="서버에 저장한 첫 글")
        Essay.objects.create(application=application, question="두 번째 문항", draft="서버에 저장한 둘째 글")
        Essay.objects.create(application=another, question="다른 지원 문항", draft="다른 지원 초안")
        editor_url = self.base + f"/applications/{application.pk}/essays"
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            context = browser.new_context()
            page = context.new_page()
            self.login(page, "ui-author")
            page.goto(editor_url)
            draft = page.get_by_label("초안", exact=True)
            draft.fill("첫 문항에서 수정 중인 글")
            expect(page.get_by_text("초안을 자동 저장했어요.")).to_be_visible()
            page.get_by_role("button", name=re.compile("두 번째 문항")).click()
            expect(draft).to_have_value("서버에 저장한 둘째 글")
            page.get_by_role("button", name="+ 문항 추가", exact=True).click()
            page.locator("#essay-question").fill("저장하기 전 새 문항")
            draft.fill("새 문항에서 작성 중인 글")
            page.close()

            page = context.new_page()
            page.goto(self.base + f"/applications/{another.pk}/essays")
            draft = page.get_by_label("초안", exact=True)
            expect(draft).to_have_value("다른 지원 초안")
            page.goto(editor_url)
            expect(page.locator("#essay-question")).to_have_value("저장하기 전 새 문항")
            expect(draft).to_have_value("새 문항에서 작성 중인 글")
            expect(page.get_by_text("자동 저장해 둔 초안을 복구했어요.")).to_be_visible()
            page.get_by_role("button", name="저장", exact=True).click()
            expect(page.get_by_text("자기소개서를 저장했어요.")).to_be_visible()
            page.reload()
            expect(draft).to_have_value("첫 문항에서 수정 중인 글")
            page.get_by_role("button", name=re.compile("저장하기 전 새 문항")).click()
            expect(draft).to_have_value("새 문항에서 작성 중인 글")
            expect(page.get_by_role("button", name="임시 초안 지우기", exact=True)).to_have_count(0)
            entries = page.request.get(self.base + f"/api/v1/applications/{application.pk}/essays/").json()["results"]
            self.assertEqual([entry["draft"] for entry in entries], [
                "서버에 저장한 첫 글", "서버에 저장한 둘째 글", "새 문항에서 작성 중인 글",
            ])

    def test_essay_draft_does_not_replace_newer_server_save_and_storage_failure_warns(self):
        application = Application.objects.create(owner=self.author, company="초안 충돌 기업", role="개발")
        essay = Essay.objects.create(application=application, question="저장 충돌 문항", draft="기존 저장본")
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            self.login(page, "ui-author")
            page.goto(self.base + f"/applications/{application.pk}/essays")
            draft = page.get_by_label("초안", exact=True)
            expect(draft).to_have_value("기존 저장본")
            draft.fill("브라우저의 미완성 초안")
            expect(page.get_by_text("초안을 자동 저장했어요.")).to_be_visible()
            token = next(cookie["value"] for cookie in page.context.cookies() if cookie["name"] == "csrftoken")
            saved = page.request.patch(
                self.base + f"/api/v1/applications/{application.pk}/essays/{essay.pk}/",
                data={"draft": "다른 곳에서 편집한 서버 저장본"}, headers={"X-CSRFToken": token},
            )
            self.assertEqual(saved.status, 200)
            page.reload()
            expect(draft).to_have_value("다른 곳에서 편집한 서버 저장본")
            expect(draft).to_be_disabled()
            page.get_by_role("button", name="초안 복구", exact=True).click()
            expect(draft).to_have_value("브라우저의 미완성 초안")
            page.get_by_role("button", name="임시 초안 지우기", exact=True).click()
            page.get_by_role("dialog").get_by_role("button", name="임시 초안 지우기", exact=True).click()
            page.reload()
            expect(draft).to_have_value("다른 곳에서 편집한 서버 저장본")
            expect(page.get_by_role("button", name="초안 복구", exact=True)).to_have_count(0)

            draft.fill("이미 브라우저에 저장한 수정 내용")
            expect(page.get_by_text("초안을 자동 저장했어요.")).to_be_visible()
            page.evaluate("""() => {
                const setItem = Storage.prototype.setItem;
                Storage.prototype.setItem = function (key, value) {
                    if (key.startsWith('cz-essay-draft:')) throw new Error('Storage unavailable');
                    return setItem.call(this, key, value);
                };
            }""")
            draft.fill("자동 저장이 막힌 수정 내용")
            expect(page.get_by_text("자동 저장에 실패했어요. 저장 버튼을 눌러 주세요.")).to_be_visible()
            page.get_by_role("button", name="+ 문항 추가", exact=True).click()
            expect(page.get_by_role("dialog").get_by_role("heading", name="저장하지 않은 내용이 있어요")).to_be_visible()
            page.get_by_role("dialog").get_by_role("button", name="취소", exact=True).click()
            expect(draft).to_have_value("자동 저장이 막힌 수정 내용")
            page.get_by_role("button", name="저장", exact=True).click()
            expect(page.get_by_text("자기소개서를 저장했어요.")).to_be_visible()
            page.reload()
            expect(draft).to_have_value("자동 저장이 막힌 수정 내용")
            expect(page.get_by_role("button", name="초안 복구", exact=True)).to_have_count(0)

    def test_lost_session_redirects_write_to_login_without_creating_application(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            self.login(page, "ui-author")
            page.goto(self.base + f"/jobs/{self.job_id}")
            page.get_by_role("button", name="지원 관리에 추가", exact=True).click()
            page.context.clear_cookies(name="sessionid")
            with page.expect_response(lambda r: "/api/v1/applications/" in r.url and r.request.method == "POST") as response:
                page.get_by_role("button", name="등록", exact=True).click()
            self.assertEqual(response.value.status, 403)
            self.assertEqual(response.value.json()["code"], "not_authenticated")
            expect(page).to_have_url(re.compile(r"/login\?redirect="))
            expect(page.get_by_role("button", name="로그아웃", exact=True)).to_have_count(0)
            page.goto(self.base + "/jobs")
            expect(page.get_by_role("link", name="로그인하고 추천받기")).to_be_visible()
            self.assertEqual(errors, [])
        self.assertEqual(Application.objects.count(), 0)
