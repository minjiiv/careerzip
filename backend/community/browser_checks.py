"""Explicit real-browser API check; Vue board screens are covered in WBS 3.3."""
from django.contrib.auth import get_user_model
from django.test import LiveServerTestCase, override_settings
from playwright.sync_api import sync_playwright


@override_settings(DEBUG=True, SESSION_COOKIE_SECURE=False, CSRF_COOKIE_SECURE=False)
class CommunityBrowserTests(LiveServerTestCase):
    fixtures = ["community_sample"]

    def setUp(self):
        for username, is_staff in (("browser-writer", False), ("browser-reader", False), ("browser-staff", True)):
            get_user_model().objects.create_user(
                username=username, password="CareerZip!2026-long", is_staff=is_staff,
            )

    def test_public_fixture_and_session_author_reader_staff_api_flow(self):
        with sync_playwright() as pw, pw.chromium.launch() as browser:
            page = browser.new_page()
            page_errors = []
            page.on("pageerror", lambda error: page_errors.append(str(error)))
            response = page.goto(self.live_server_url + "/api/v1/posts/?format=json")
            self.assertEqual(response.status, 200)
            self.assertIn("공공기관", page.locator("body").inner_text())

            def request(method, path, payload=None, token=None):
                return page.evaluate("""async ({ method, path, payload, token }) => {
                    const headers = { Accept: 'application/json', 'Content-Type': 'application/json' }
                    if (token) headers['X-CSRFToken'] = token
                    const response = await fetch(path, {
                        method, headers, credentials: 'same-origin',
                        body: payload === null ? undefined : JSON.stringify(payload),
                    })
                    return {
                        status: response.status,
                        data: response.status === 204 ? null : await response.json(),
                    }
                }""", {"method": method, "path": "/api/v1" + path, "payload": payload, "token": token})

            def login(username):
                token = request("GET", "/auth/csrf/")["data"]["csrfToken"]
                response = request("POST", "/auth/login/", {
                    "username": username, "password": "CareerZip!2026-long",
                }, token)
                self.assertEqual(response["status"], 200)
                return request("GET", "/auth/csrf/")["data"]["csrfToken"]

            def logout(token):
                self.assertEqual(request("POST", "/auth/logout/", {}, token)["status"], 204)

            self.assertEqual(request("GET", "/posts/100002/comments/")["data"]["count"], 2)
            response = request("POST", "/posts/", {"title": "글", "category": "free", "body": "본문"})
            self.assertEqual(response["status"], 403)
            self.assertEqual(response["data"]["code"], "not_authenticated")
            token = login("browser-writer")
            response = request("POST", "/posts/", {"title": "브라우저 글", "category": "free", "body": "본문"}, token)
            self.assertEqual(response["status"], 201)
            self.assertEqual(set(response["data"]["author"]), {"id", "username"})
            post = f'/posts/{response["data"]["id"]}/'
            response = request("PATCH", post, {"title": "토큰 없는 수정"})
            self.assertEqual(response["status"], 403)
            self.assertEqual(response["data"]["code"], "csrf_failed")
            self.assertEqual(request("PATCH", post, {"title": "수정 글"}, token)["status"], 200)
            response = request("POST", post + "comments/", {"body": "브라우저 댓글"}, token)
            self.assertEqual(response["status"], 201)
            comment_id = response["data"]["id"]
            comment = f"{post}comments/{comment_id}/"
            self.assertEqual(request("PATCH", comment, {"body": "수정 댓글"}, token)["status"], 200)
            self.assertEqual(request("GET", post + "comments/")["data"]["results"][0]["body"], "수정 댓글")
            logout(token)

            token = login("browser-reader")
            for method, url, payload in (("PATCH", post, {"title": "변조"}), ("DELETE", comment, None)):
                response = request(method, url, payload, token)
                self.assertEqual(response["status"], 403)
                self.assertEqual(response["data"]["code"], "permission_denied")
            logout(token)

            token = login("browser-staff")
            for url, payload in ((post, {"title": "관리자 수정"}), (comment, {"body": "관리자 수정"})):
                self.assertEqual(request("PATCH", url, payload, token)["status"], 403)
            self.assertEqual(request("DELETE", f"/posts/100001/comments/{comment_id}/", None, token)["status"], 404)
            self.assertEqual(request("DELETE", comment, None, token)["status"], 204)
            self.assertEqual(request("DELETE", post, None, token)["status"], 204)
            self.assertEqual(request("GET", post)["status"], 404)
            logout(token)
            page.reload()
            self.assertIn("공공기관", page.locator("body").inner_text())
            self.assertEqual(request("GET", "/posts/")["data"]["count"], 2)
            self.assertEqual(page_errors, [])
