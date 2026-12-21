from datetime import date, datetime, timedelta, timezone as utc
from io import StringIO
from unittest.mock import Mock, patch

import requests
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import override_settings
from rest_framework.test import APIClient, APITestCase

from applications.models import Application
from .models import JobPosting, JobPostingSync
from .sync import PostingSyncError, sync_alio


BEFORE_MIDNIGHT = datetime(2026, 12, 21, 14, 59, tzinfo=utc.utc)
AFTER_MIDNIGHT = BEFORE_MIDNIGHT + timedelta(minutes=1)


def alio_record(identifier, **fields):
    return {
        "recrutPblntSn": identifier, "recrutPbancTtl": "Python 개발 채용",
        "instNm": "잡알리오 기관", "workRgnNmLst": "부산", "ncsCdNmLst": "개발",
        "recrutSeNm": "신입", "pbancBgngYmd": "20261221", "pbancEndYmd": "20261231",
        "srcUrl": f"https://example.com/jobs/{identifier}", **fields,
    }


def api_response(*items, total=None):
    return Mock(
        status_code=200,
        json=Mock(return_value={"resultCode": "200", "result": list(items), "totalCount": len(items) if total is None else total}),
    )


class DailyJobSyncTests(APITestCase):
    key = "fake-key%2B"

    @patch("careers.sync.requests.Session.get")
    @patch("careers.sync.timezone.now", return_value=BEFORE_MIDNIGHT)
    def test_sync_updates_once_per_korean_date_and_preserves_existing_support_records(self, now, fetch):
        fetch.side_effect = [api_response(alio_record(101), total=2), api_response(alio_record(102), total=2)]
        self.assertEqual(sync_alio(self.key), 2)
        previous = JobPosting.objects.get(provider_id="101")
        stayed_open = JobPosting.objects.get(provider_id="102")
        owner = get_user_model().objects.create_user(username="sync-owner", skills=["Python"])
        application = Application.objects.create(owner=owner, job_posting=previous, company="기관", role="개발")
        JobPosting.objects.create(
            source="cleaneye", provider_id="101", title="클린아이 공고", organization="지방공공기관",
            open_date=date(2026, 12, 21), deadline=date(2026, 12, 31), fetched_at=BEFORE_MIDNIGHT,
        )
        self.assertEqual(fetch.call_args_list[0].kwargs["params"]["serviceKey"], "fake-key+")
        self.assertEqual(fetch.call_args_list[1].kwargs["params"]["pageNo"], 2)
        self.assertIsNone(sync_alio(self.key))
        self.assertEqual(fetch.call_count, 2)

        now.return_value = AFTER_MIDNIGHT
        fetch.side_effect = None
        fetch.return_value = api_response(
            alio_record(102, recrutPbancTtl="Python 수정 공고"),
            alio_record(103, pbancBgngYmd="20261222"),
        )
        self.assertEqual(sync_alio(self.key), 2)
        stayed_open.refresh_from_db()
        self.assertEqual(stayed_open.title, "Python 수정 공고")
        self.assertEqual(application.job_posting_id, previous.pk)
        self.assertFalse(JobPosting.objects.get(source="cleaneye").source_inactive)
        detail = self.client.get(f"/api/v1/job-postings/{previous.pk}/").json()
        self.assertEqual(detail["deadline"], "2026-12-31")
        self.assertEqual(detail["status"], "closed")
        listing = self.client.get("/api/v1/job-postings/", {"status": "open"}).json()
        self.assertEqual(listing["as_of"], "2026-12-22")
        self.assertTrue(listing["last_synced_at"].startswith("2026-12-21T15:00:00"))
        self.assertEqual(listing["count"], 3)
        self.client.force_login(owner)
        results = self.client.get("/api/v1/job-posting-recommendations/").json()["results"]
        self.assertNotIn(previous.pk, {posting["id"] for posting in results})

        fetch.return_value = api_response(alio_record(101))
        self.assertEqual(sync_alio(self.key, force=True), 1)
        self.assertEqual(self.client.get(f"/api/v1/job-postings/{previous.pk}/").json()["status"], "open")

    @patch("careers.sync.requests.Session.get")
    @patch("careers.sync.timezone.now", return_value=BEFORE_MIDNIGHT)
    def test_failed_later_page_does_not_publish_partial_snapshot_and_can_retry(self, now, fetch):
        fetch.return_value = api_response(alio_record(101))
        sync_alio(self.key)
        now.return_value = AFTER_MIDNIGHT
        fetch.side_effect = [
            api_response(alio_record(102), total=2),
            requests.Timeout("https://example.com/?serviceKey=fake-key"),
        ]
        with self.assertRaises(PostingSyncError) as failure:
            sync_alio(self.key)
        self.assertNotIn("fake-key", str(failure.exception))
        self.assertEqual(JobPosting.objects.count(), 1)
        self.assertFalse(JobPosting.objects.get().source_inactive)
        state = JobPostingSync.objects.get(pk="alio")
        self.assertEqual(state.last_success_at, BEFORE_MIDNIGHT)
        self.assertIsNone(state.lease_until)

        fetch.side_effect = None
        fetch.return_value = api_response()
        self.assertEqual(sync_alio(self.key), 0)
        self.assertTrue(JobPosting.objects.get().source_inactive)

    @patch("careers.sync.requests.Session.get")
    @patch("careers.sync.timezone.now", return_value=AFTER_MIDNIGHT)
    def test_repeated_page_is_rejected_and_existing_claim_prevents_double_fetch(self, now, fetch):
        JobPostingSync.objects.create(source="alio", lease_until=now.return_value + timedelta(minutes=1))
        self.assertIsNone(sync_alio(self.key, force=True))
        fetch.assert_not_called()

        now.return_value += timedelta(minutes=2)
        fetch.return_value = api_response(alio_record(101), total=2)
        with self.assertRaisesMessage(PostingSyncError, "같은 페이지"):
            sync_alio(self.key)
        self.assertEqual(fetch.call_count, 2)
        self.assertIsNone(JobPostingSync.objects.get().last_success_at)
        self.assertEqual(JobPosting.objects.count(), 0)

    @override_settings(DATA_GO_KR_API_KEY="fake-key")
    @patch("careers.sync.requests.Session.get")
    @patch("careers.sync.timezone.now", return_value=AFTER_MIDNIGHT)
    def test_page_refresh_reuses_recent_sync_then_updates_on_same_day(self, now, fetch):
        client = APIClient(enforce_csrf_checks=True)
        endpoint = "/api/v1/job-postings/refresh/"
        self.assertEqual(client.get(endpoint).json()["status"], "recent")
        self.assertEqual(client.post(endpoint).status_code, 403)
        fetch.assert_not_called()
        client.get("/api/v1/auth/csrf/")
        headers = {"HTTP_X_CSRFTOKEN": client.cookies["csrftoken"].value}

        fetch.return_value = api_response(alio_record(101))
        response = client.post(endpoint, **headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "updated")
        self.assertEqual(client.post(endpoint, **headers).json()["status"], "recent")
        self.assertEqual(fetch.call_count, 1)

        now.return_value += timedelta(minutes=1)
        fetch.return_value = api_response(alio_record(102))
        self.assertEqual(client.post(endpoint, **headers).json()["status"], "updated")
        self.assertEqual(fetch.call_count, 2)
        self.assertEqual(JobPosting.objects.count(), 2)
        self.assertTrue(JobPosting.objects.get(provider_id="101").source_inactive)

    @override_settings(DATA_GO_KR_API_KEY="fake-key")
    @patch("careers.sync.requests.Session.get", side_effect=requests.Timeout)
    @patch("careers.sync.timezone.now", return_value=AFTER_MIDNIGHT)
    def test_page_refresh_reports_failure_and_checks_running_request(self, now, fetch):
        endpoint = "/api/v1/job-postings/refresh/"
        JobPostingSync.objects.create(source="alio", lease_until=now.return_value + timedelta(seconds=10))
        self.assertEqual(self.client.post(endpoint).json()["status"], "pending")
        fetch.assert_not_called()

        now.return_value += timedelta(seconds=10)
        self.assertEqual(self.client.post(endpoint).status_code, 503)
        self.assertEqual(self.client.get(endpoint).json()["status"], "unavailable")
        self.assertEqual(self.client.post(endpoint).json()["status"], "unavailable")
        self.assertEqual(fetch.call_count, 1)

    @override_settings(DATA_GO_KR_API_KEY="")
    def test_command_explains_missing_key(self):
        with self.assertRaisesMessage(CommandError, "DATA_GO_KR_API_KEY"):
            call_command("sync_job_postings", "--watch")

    @override_settings(DATA_GO_KR_API_KEY="fake-key")
    @patch("careers.management.commands.sync_job_postings.timezone.now", side_effect=[BEFORE_MIDNIGHT, AFTER_MIDNIGHT])
    @patch("careers.management.commands.sync_job_postings.sleep", side_effect=[None, KeyboardInterrupt])
    @patch("careers.management.commands.sync_job_postings.sync_alio", side_effect=[PostingSyncError("조회 실패"), 2])
    def test_watcher_retries_at_korean_midnight_instead_of_waiting_past_it(self, sync, sleep, _now):
        stdout, stderr = StringIO(), StringIO()
        # The real watcher closes unused connections before each wait.
        with patch("careers.management.commands.sync_job_postings.connections.close_all"):
            call_command("sync_job_postings", "--watch", stdout=stdout, stderr=stderr)
        self.assertIn("재시도", stderr.getvalue())
        self.assertIn("2건을 동기화", stdout.getvalue())
        self.assertEqual(sync.call_count, 2)
        self.assertEqual([call.args[0] for call in sleep.call_args_list], [60, 300])
