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


class GoalPlannerTests(APITestCase):
    def setUp(self):
        users = get_user_model().objects
        self.owner = users.create_user(username="planner-owner")
        self.other = users.create_user(username="planner-other")
        self.url = f"/api/v1/goal-planner/{self.owner.pk}/"
        self.record = {
            "nextId": 5,
            "routines": [{"id": 1, "title": "회사 조사"}],
            "checks": {"2026-12-21": [1]},
            "goals": [{"id": 2, "month": "2026-12", "title": "첫 목표", "done": True}],
            "weekGoals": [{"id": 3, "week": "2026-12-21", "title": "주간 목표", "done": False}],
            "bonus": 10,
            "reviews": {"2026-12-21": {"hours": "4", "good": "  회고\n", "done": True}},
            "goalHours": "6",
            "companies": [{"id": 4, "name": "목표 기업", "type": "etc", "role": "", "memo": ""}],
        }

    def save(self, revision, record, **kwargs):
        return self.client.put(self.url, {"revision": revision, "data": record}, format="json", **kwargs)

    def test_record_is_private_and_survives_a_new_session(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(self.url).data, {"revision": 0, "data": None})
        self.assertEqual(self.save(0, self.record).status_code, 403)
        token = self.client.get("/api/v1/auth/csrf/").data["csrfToken"]
        self.assertEqual(self.save(0, self.record, HTTP_X_CSRFTOKEN=token).data, {"revision": 1})

        new_session = APIClient()
        new_session.force_login(self.owner)
        self.assertEqual(new_session.get(self.url).data, {"revision": 1, "data": self.record})
        new_session.force_login(self.other)
        self.assertEqual(new_session.get(self.url).status_code, 404)
        self.assertEqual(
            new_session.put(self.url, {"revision": 1, "data": self.record}, format="json").status_code,
            404,
        )
        self.assertEqual(
            new_session.get(f"/api/v1/goal-planner/{self.other.pk}/").data,
            {"revision": 0, "data": None},
        )

    def test_retry_is_idempotent_and_stale_records_never_replace_newer_data(self):
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.save(0, self.record).data, {"revision": 1})
        self.assertEqual(self.save(0, self.record).data, {"revision": 1})
        updated = {**self.record, "goalHours": "12"}
        self.assertEqual(self.save(0, updated).status_code, 409)
        self.assertEqual(self.save(1, updated).data, {"revision": 2})
        response = self.save(1, self.record)
        self.assertEqual((response.status_code, response.data), (409, {"revision": 2}))
        self.assertEqual(self.client.get(self.url).data["data"], updated)

    def test_invalid_record_is_not_saved(self):
        self.client.force_authenticate(self.owner)
        invalid = {**self.record, "checks": {"2026-02-30": [1]}}
        self.assertEqual(self.save(0, invalid).status_code, 400)
        self.assertIsNone(self.client.get(self.url).data["data"])
