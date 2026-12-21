"""Real browser session + Django APIs; GMS HTTP is mocked, F03/F04 UI is pending."""
import json
from unittest.mock import Mock, patch

from django.test import override_settings
from playwright.sync_api import expect, sync_playwright
import requests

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
            expect(page.get_by_text("STAR 분석(F03)은 GMS 연동 후 연결돼요.", exact=False)).to_be_visible()
            page.goto(self.base + f"/applications/{application_id}/essays")
            expect(page.get_by_role("heading", name="자기소개서", exact=True)).to_be_visible()
            expect(page.get_by_text("F04 경험 매칭은", exact=False)).to_be_visible()
            self.assertEqual(errors, [])
