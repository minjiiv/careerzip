from django.contrib.auth import get_user_model
from rest_framework.test import APIClient, APITestCase

from .models import StoredItem
from .storage import MAX_BYTES

PASSWORD = "CareerZip!2026-long"


class StoredItemTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user("store-user", password=PASSWORD)
        self.other = User.objects.create_user("store-other", password=PASSWORD)
        self.client.force_authenticate(self.user)

    def test_requires_login(self):
        client = APIClient()
        self.assertEqual(client.get("/api/v1/storage/aptitude/").status_code, 403)
        self.assertEqual(client.put("/api/v1/storage/aptitude/", {"value": {}}, format="json").status_code, 403)

    def test_put_get_update_and_delete(self):
        response = self.client.get("/api/v1/storage/aptitude/")
        self.assertEqual((response.status_code, response.data["value"]), (200, None))
        response = self.client.put(
            "/api/v1/storage/aptitude/", {"value": {"main": "E"}}, format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["value"], {"main": "E"})
        self.client.put("/api/v1/storage/aptitude/", {"value": {"main": "I"}}, format="json")
        response = self.client.get("/api/v1/storage/aptitude/")
        self.assertEqual(response.data["value"], {"main": "I"})
        self.assertEqual(StoredItem.objects.filter(user=self.user).count(), 1)
        self.assertEqual(self.client.delete("/api/v1/storage/aptitude/").status_code, 204)
        self.assertIsNone(self.client.get("/api/v1/storage/aptitude/").data["value"])
        # 없는 기록을 지워도 실패하지 않는다.
        self.assertEqual(self.client.delete("/api/v1/storage/aptitude/").status_code, 204)

    def test_records_are_private_per_user(self):
        StoredItem.objects.create(user=self.other, key="aptitude", value={"main": "E"})
        self.assertIsNone(self.client.get("/api/v1/storage/aptitude/").data["value"])
        self.client.put("/api/v1/storage/aptitude/", {"value": {"main": "I"}}, format="json")
        self.assertEqual(StoredItem.objects.get(user=self.other).value, {"main": "E"})
        self.client.delete("/api/v1/storage/aptitude/")
        self.assertTrue(StoredItem.objects.filter(user=self.other).exists())

    def test_only_known_keys_and_valid_values(self):
        for key in ["anything", "goals", "essay-draft-1", "essay-draft-a-new", "goals-1", "essay-draft:1:new"]:
            response = self.client.put(f"/api/v1/storage/{key}/", {"value": 1}, format="json")
            self.assertEqual(response.status_code, 404, key)
        for body in [{}, {"value": None}, []]:
            response = self.client.put("/api/v1/storage/aptitude/", body, format="json")
            self.assertEqual(response.status_code, 400, body)
        big = {"text": "가" * MAX_BYTES}
        response = self.client.put("/api/v1/storage/aptitude/", {"value": big}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(StoredItem.objects.exists())

    def test_list_essay_drafts_by_application(self):
        for key in ["essay-draft-7-new", "essay-draft-7-3", "essay-draft-70-1", "aptitude"]:
            self.client.put(f"/api/v1/storage/{key}/", {"value": {"k": key}}, format="json")
        StoredItem.objects.create(user=self.other, key="essay-draft-7-9", value={})
        response = self.client.get("/api/v1/storage/", {"prefix": "essay-draft-7-"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["key"] for item in response.data], ["essay-draft-7-3", "essay-draft-7-new"])
        for prefix in ["", "aptitude", "essay-draft-", "essay-draft-7", "essay-draft:7:"]:
            response = self.client.get("/api/v1/storage/", {"prefix": prefix})
            self.assertEqual(response.status_code, 400, prefix)

    def test_csrf_is_enforced_for_session_writes(self):
        client = APIClient(enforce_csrf_checks=True)
        client.login(username="store-user", password=PASSWORD)
        response = client.put("/api/v1/storage/aptitude/", {"value": {}}, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data["code"], "csrf_failed")
