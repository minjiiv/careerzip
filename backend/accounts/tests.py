from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase


class SessionFlowTests(APITestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.credentials = {"username": "session-user", "password": "CareerZip!2026-long"}

    def token(self):
        response = self.client.get("/api/v1/auth/csrf/")
        self.assertEqual(response.status_code, 200)
        return response.data["csrfToken"]

    def test_signup_login_rotated_csrf_profile_and_logout(self):
        token = self.token()
        response = self.client.post(
            "/api/v1/auth/signup/", self.credentials, format="json", HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.data)
        response = self.client.post(
            "/api/v1/auth/login/", self.credentials, format="json", HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)
        rotated = self.client.cookies["csrftoken"].value
        self.assertEqual(self.client.get("/api/v1/profile/").status_code, 200)
        payload = {"target_role": "백엔드", "skills": ["Python"], "is_staff": True}
        response = self.client.patch(
            "/api/v1/profile/", payload, format="json", HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["code"], "csrf_failed")
        response = self.client.patch(
            "/api/v1/profile/", payload, format="json", HTTP_X_CSRFTOKEN=rotated,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["skills"], ["Python"])
        self.assertFalse(response.data["is_staff"])
        # Session authentication must enforce CSRF on every private write too.
        response = self.client.post("/api/v1/experiences/", {
            "title": "CSRF 경험", "category": "project", "started_on": "2026-12-01",
        }, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["code"], "csrf_failed")
        response = self.client.post("/api/v1/applications/", {
            "company": "CSRF 기업", "role": "개발",
        }, format="json", HTTP_X_CSRFTOKEN=rotated)
        self.assertEqual(response.status_code, 201)
        stages = f'/api/v1/applications/{response.data["id"]}/stages/'
        response = self.client.post(stages, {"stage": "interview"}, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["code"], "csrf_failed")
        response = self.client.post("/api/v1/auth/logout/", HTTP_X_CSRFTOKEN=rotated)
        self.assertEqual(response.status_code, 204)
        response = self.client.get("/api/v1/profile/")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["code"], "not_authenticated")

    def test_public_auth_posts_require_csrf(self):
        for endpoint in ("signup", "login"):
            with self.subTest(endpoint=endpoint):
                response = self.client.post(
                    f"/api/v1/auth/{endpoint}/", self.credentials, format="json",
                )
                self.assertEqual(response.status_code, 403)
                self.assertEqual(response.json()["code"], "csrf_failed")
        self.assertFalse(get_user_model().objects.filter(username="session-user").exists())

    def test_weak_password_and_invalid_login_return_400(self):
        token = self.token()
        for endpoint, password in (("signup", "123"), ("login", "wrong-password")):
            with self.subTest(endpoint=endpoint):
                response = self.client.post(
                    f"/api/v1/auth/{endpoint}/",
                    {"username": "session-user", "password": password},
                    format="json", HTTP_X_CSRFTOKEN=token,
                )
                self.assertEqual(response.status_code, 400)

    @override_settings(CSRF_TRUSTED_ORIGINS=["http://localhost:5173"])
    def test_proxy_origin_requires_trust_and_a_valid_token(self):
        token = self.token()
        response = self.client.post(
            "/api/v1/auth/signup/", self.credentials, format="json",
            HTTP_ORIGIN="https://untrusted.example", HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["code"], "csrf_failed")
        response = self.client.post(
            "/api/v1/auth/signup/", self.credentials, format="json",
            HTTP_ORIGIN="http://localhost:5173",
        )
        self.assertEqual(response.status_code, 403)
        response = self.client.post(
            "/api/v1/auth/signup/", self.credentials, format="json",
            HTTP_ORIGIN="http://localhost:5173", HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 201)

    def test_profiles_are_isolated_and_reject_invalid_skill_arrays(self):
        user = get_user_model().objects.create_user(username="first", skills=["Python"])
        other = get_user_model().objects.create_user(username="second", skills=["Java"])
        self.client.force_authenticate(user)
        self.assertEqual(self.client.get("/api/v1/profile/").data["skills"], ["Python"])
        self.assertEqual(
            self.client.patch("/api/v1/profile/", {"skills": "invalid"}, format="json").status_code,
            400,
        )
        self.client.force_authenticate(other)
        self.assertEqual(self.client.get("/api/v1/profile/").data["skills"], ["Java"])
