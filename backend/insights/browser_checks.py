"""Real browser session + Django APIs and F03/F04 screens; GMS HTTP is mocked."""
import json
from unittest.mock import Mock, patch

from django.test import override_settings
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright
import requests

from applications.models import Application, StageRecord
from community.ui_checks import JobsCommunityUITests
from experiences.test_analysis import STAR


def response(payload):
    return Mock(status_code=200, json=Mock(return_value={"choices": [{
        "finish_reason": "stop", "message": {"content": json.dumps(payload, ensure_ascii=False)},
    }]}))


@override_settings(GMS_API_KEY="fake-browser-key", GMS_MODEL="fake-browser-model", GMS_TIMEOUT_SECONDS=25)
class AIAPIThroughBrowserTests(JobsCommunityUITests):
    @patch("insights.gms.requests.post")
    def test_browser_session_csrf_star_edits_matching_and_failure_preservation(self, post):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            self.login(page, "ui-author")
            token = next(cookie["value"] for cookie in page.context.cookies() if cookie["name"] == "csrftoken")

            def write(method, url, payload):
                return getattr(page.request, method)(self.base + "/api/v1/" + url, data=payload, headers={"X-CSRFToken": token})

            experience = write("post", "experiences/", {
                "title": "AI API 브라우저 경험", "category": "project", "started_on": "2026-12-01",
                "description": "역할을 나누고 시연을 준비했다.", "outcomes": "기능을 시연했다.",
            })
            self.assertEqual(experience.status, 201)
            experience_id = experience.json()["id"]
            analysis_url = f"experiences/{experience_id}/analysis/"
            self.assertEqual(page.request.post(self.base + "/api/v1/" + analysis_url, data={}).status, 403)
            post.assert_not_called()
            post.return_value = response(STAR)
            self.assertEqual(write("post", analysis_url, {}).status, 201)
            self.assertEqual(write("patch", analysis_url, {"result": "사용자가 확인한 결과"}).status, 200)
            post.side_effect = requests.Timeout("fake timeout")
            self.assertEqual(write("post", analysis_url, {}).status, 504)
            self.assertEqual(page.request.get(self.base + "/api/v1/" + analysis_url).json()["result"], "사용자가 확인한 결과")
            application = write("post", "applications/", {"company": "브라우저 AI기업", "role": "개발", "values": "협업"})
            self.assertEqual(application.status, 201)
            application_id = application.json()["id"]
            base = f"applications/{application_id}/"
            essay = write("post", base + "essays/", {"question": "협업 경험을 적으세요", "draft": "보존할 초안"})
            self.assertEqual(essay.status, 201)
            essay_id = essay.json()["id"]
            match_payload = {"required_skills": ["협업"], "matches": [{
                "experience_id": experience_id, "reason": "팀 경험이 있음", "direction": "수행 역할을 설명", "keywords": ["협업"],
            }]}
            post.side_effect = None
            post.return_value = response(match_payload)
            matches = write("post", base + "essay-matches/", {"essay_id": essay_id})
            self.assertEqual(matches.status, 200)
            self.assertFalse(matches.json()["matches"][0]["duplicate"])
            self.assertEqual(write("patch", base + f"essays/{essay_id}/", {"experience_ids": [experience_id]}).status, 200)
            next_essay = write("post", base + "essays/", {"question": "두 번째 문항", "draft": "다른 초안"})
            matches = write("post", base + "essay-matches/", {"essay_id": next_essay.json()["id"]})
            self.assertTrue(matches.json()["matches"][0]["duplicate"])
            post.return_value = response({"invalid": "schema"})
            self.assertEqual(write("post", base + "essay-matches/", {"essay_id": essay_id}).status, 502)
            saved = page.request.get(self.base + "/api/v1/" + base + f"essays/{essay_id}/").json()
            self.assertEqual(saved["draft"], "보존할 초안")
            self.assertEqual(saved["experience_ids"], [experience_id])
            page.goto(self.base + f"/experiences/{experience_id}")
            expect(page.get_by_role("heading", name="AI API 브라우저 경험", exact=True)).to_be_visible()
            edited_result = page.get_by_text("사용자가 확인한 결과", exact=True)
            expect(edited_result).to_be_visible()
            post.side_effect = [
                requests.Timeout("fake timeout"),
                response({"invalid": "schema"}),
                response(STAR),
            ]
            with page.expect_response(
                lambda res: res.url.endswith(analysis_url) and res.request.method == "POST",
            ) as timed_out:
                page.get_by_role("button", name="다시 분석", exact=True).click()
                page.get_by_role("dialog").get_by_role("button", name="다시 분석", exact=True).click()
            self.assertEqual(timed_out.value.status, 504)
            star_alert = page.get_by_role("alert").filter(has_text="기존 분석 결과는 그대로 있어요.")
            expect(star_alert).to_contain_text("AI 응답 시간이 초과되었습니다.")
            expect(edited_result).to_be_visible()
            star_alert.get_by_role("button", name="다시 시도").click()
            expect(star_alert).to_contain_text("AI 응답을 확인하지 못했습니다.")
            expect(edited_result).to_be_visible()
            self.assertEqual(
                page.request.get(self.base + "/api/v1/" + analysis_url).json()["result"],
                "사용자가 확인한 결과",
            )
            star_alert.get_by_role("button", name="다시 시도").click()
            expect(star_alert).to_have_count(0)
            expect(page.get_by_text(STAR["result"], exact=True)).to_be_visible()

            page.goto(self.base + f"/applications/{application_id}/essays")
            expect(page.get_by_role("heading", name="자기소개서", exact=True)).to_be_visible()
            draft = page.get_by_label("초안")
            expect(draft).to_have_value("보존할 초안")
            draft.fill("저장 전 작성 중인 초안")
            post.side_effect = [
                response({"invalid": "schema"}),
                requests.Timeout("fake timeout"),
                response(match_payload),
            ]
            recommendations = page.get_by_role("region", name="AI 경험 추천")
            recommendations.get_by_role("button", name="추천 받기").click()
            match_alert = recommendations.get_by_role("alert")
            expect(match_alert).to_contain_text("AI 응답을 확인하지 못했습니다.")
            expect(match_alert).to_contain_text("작성 중인 초안은 그대로 있어요.")
            expect(draft).to_have_value("저장 전 작성 중인 초안")
            match_alert.get_by_role("button", name="다시 시도").click()
            expect(match_alert).to_contain_text("AI 응답 시간이 초과되었습니다.")
            expect(draft).to_have_value("저장 전 작성 중인 초안")
            match_alert.get_by_role("button", name="다시 시도").click()
            expect(match_alert).to_have_count(0)
            expect(recommendations.get_by_text("팀 경험이 있음", exact=True)).to_be_visible()
            expect(recommendations.get_by_role("button", name="사용 중")).to_be_disabled()
            expect(draft).to_have_value("저장 전 작성 중인 초안")
            self.assertEqual(page.request.get(self.base + "/api/v1/" + base + f"essays/{essay_id}/").json(), saved)
            self.assertEqual(errors, [])


class DashboardUITests(JobsCommunityUITests):
    def test_dashboard_navigation_empty_state_retry_and_upcoming_link(self):
        application = Application.objects.create(
            owner=self.author, company="대시보드 회사", role="개발",
            status=Application.Status.INTERVIEW, deadline=timezone.localdate(),
        )
        StageRecord.objects.create(application=application, stage="document", outcome="pass")
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page(viewport={"width": 390, "height": 844})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(self.base + "/dashboard")
            expect(page.get_by_role("button", name="로그인", exact=True)).to_be_visible()
            self.login(page, "ui-empty")
            menu = page.get_by_role("navigation", name="주요 메뉴")
            menu.get_by_role("link", name="대시보드").click()
            expect(page.get_by_role("heading", name="취업 활동 대시보드")).to_be_visible()
            expect(page.get_by_text("등록한 지원 기록이 없어요.")).to_be_visible()

            self.logout(page)
            self.login(page, "ui-author")
            page.route("**/api/v1/dashboard/", lambda route: route.abort())
            menu.get_by_role("link", name="대시보드").click()
            error = page.get_by_role("alert").filter(has_text="서버에 연결할 수 없어요.")
            expect(error).to_be_visible()
            page.unroute("**/api/v1/dashboard/")
            error.get_by_role("button", name="다시 시도").click()
            expect(page.get_by_text("100% 1/1건", exact=True)).to_be_visible()
            page.get_by_role("region", name="7일 이내 마감").get_by_role(
                "link", name="대시보드 회사 · 개발",
            ).click()
            expect(page).to_have_url(self.base + f"/applications/{application.pk}")
            self.assertEqual(errors, [])
