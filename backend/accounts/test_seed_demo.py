from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase

from experiences.models import Experience

from .models import StoredItem


class SeedDemoTests(TestCase):
    def seed(self, *args):
        call_command("seed_demo", *args, stdout=StringIO())
        return get_user_model().objects.get(username="demo")

    def test_if_missing_keeps_existing_demo_records(self):
        user = self.seed()
        Experience.objects.create(owner=user, category="project", title="발표 중 추가한 경험",
                                  started_on="2026-12-01")
        StoredItem.objects.create(user=user, key="goals", value={"goals": [], "routines": []})
        same = self.seed("--if-missing")
        self.assertEqual(same.pk, user.pk)
        self.assertTrue(Experience.objects.filter(owner=same, title="발표 중 추가한 경험").exists())
        self.assertTrue(StoredItem.objects.filter(user=same, key="goals").exists())

    def test_plain_run_resets_demo_records(self):
        user = self.seed()
        StoredItem.objects.create(user=user, key="goals", value={"goals": [], "routines": []})
        fresh = self.seed()
        self.assertNotEqual(fresh.pk, user.pk)
        self.assertFalse(StoredItem.objects.exists())
        self.assertEqual(Experience.objects.filter(owner=fresh).count(), 4)

    def test_if_missing_creates_demo_when_absent(self):
        user = self.seed("--if-missing")
        self.assertTrue(user.check_password("careerzip2026!"))
