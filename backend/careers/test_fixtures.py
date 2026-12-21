"""ALIO fixture reproducibility, validation and empty migrated DB load checks."""
from copy import deepcopy
from datetime import date, datetime, timezone as datetime_timezone
import hashlib
from io import StringIO
import json
from pathlib import Path
import tempfile
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command, CommandError
from django.db.migrations.recorder import MigrationRecorder
from django.test import SimpleTestCase
from django.utils.encoding import iri_to_uri
from rest_framework.test import APITestCase

from .fixture_builder import build_alio_fixture, normalized_identity
from .models import JobPosting


ROOT = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).parent / "fixtures/job_postings_alio.json"
REPORT = ROOT / "data/job_fixture_report.json"


class FixtureBuilderTests(SimpleTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="careerzip-fixture-input-")
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "snapshot.json"
        self.row = {
            "source": "alio", "provider_id": "123", "title": "검증 공고", "organization": "검증기관",
            "job_category": "개발", "region": "부산", "career": "신입", "keywords": ["Python"],
            "open_date": "2026-12-01", "deadline": "2026-12-31",
            "source_url": "https://example.com/jobs/한글", "fetched_at": "2026-12-10T17:07:05+09:00",
        }

    def build(self, rows, **kwargs):
        self.path.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        return build_alio_fixture(self.path, minimum=kwargs.pop("minimum", 1), as_of=date(2026, 12, 21), **kwargs)

    def test_conservative_grouping_keeps_lowest_original_id_and_ignores_other_sources(self):
        variant = {**self.row, "provider_id": "456", "title": "검 증 공고", "organization": "검증 기관"}
        other_source = {**self.row, "source": "cleaneye"}
        serialized, report = self.build([variant, other_source, self.row])
        fixture = json.loads(serialized)
        self.assertEqual(len(fixture), 1)
        self.assertEqual(fixture[0]["pk"], 123)
        self.assertEqual(fixture[0]["fields"]["title"], self.row["title"])
        self.assertEqual(fixture[0]["fields"]["source_url"], iri_to_uri(self.row["source_url"]))
        self.assertEqual(report["source_id_unique"], 2)
        self.assertEqual(report["ignored_non_alio_rows"], 1)
        self.assertEqual(report["excluded_candidates"], [{"kept_provider_id": "123", "excluded_provider_id": "456"}])
        self.assertFalse(report["live_source_revalidated"])
        self.assertEqual(report["generated_synthetic_rows"], 0)

    def test_invalid_values_and_credential_urls_are_rejected_without_outputting_values(self):
        changes = [
            {"provider_id": "00123"}, {"provider_id": "0"}, {"provider_id": "-1"},
            {"provider_id": "１２３"}, {"title": " "}, {"region": ""}, {"career": None},
            {"source_url": "javascript:alert(1)"},
            {"source_url": "https://private-user:private-password@example.com/job"},
            {"source_url": "https://example.com/job?%73erviceKey=private-test-value"},
            {"source_url": "https://example.com/job?ACCESS_TOKEN=private-test-value"},
            {"deadline": None}, {"deadline": "2026-01-01"}, {"open_date": "2026-02-30"},
            {"fetched_at": "2026-12-10T17:07:05"}, {"keywords": {"Python": True}},
            {"keywords": [1]}, {"title": "a" * 256}, {"extra_field": "not allowed"},
        ]
        for change in changes:
            with self.subTest(fields=list(change)):
                with self.assertRaises(ValueError) as result:
                    self.build([{**self.row, **change}])
                self.assertNotIn("private-test-value", str(result.exception))
                self.assertNotIn("private-password", str(result.exception))

    def test_repeated_ids_and_too_few_conservative_groups_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "repeated ALIO"):
            self.build([self.row, deepcopy(self.row)])
        with self.assertRaisesRegex(ValueError, "expected at least 2"):
            self.build([self.row, {**self.row, "provider_id": "456"}], minimum=2)
        with self.assertRaises(ValueError):
            self.build([self.row], minimum=0)

    def test_lf_and_crlf_inputs_have_identical_fixture_and_report_hashes(self):
        self.path.write_bytes((json.dumps([self.row], ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        lf_fixture, lf_report = build_alio_fixture(self.path, minimum=1, as_of=date(2026, 12, 21))
        self.path.write_bytes(self.path.read_bytes().replace(b"\n", b"\r\n"))
        crlf_fixture, crlf_report = build_alio_fixture(self.path, minimum=1, as_of=date(2026, 12, 21))
        self.assertEqual(lf_fixture, crlf_fixture)
        self.assertEqual(lf_report, crlf_report)

    def test_failed_command_preserves_existing_files_and_protects_input_path(self):
        self.path.write_text("[]", encoding="utf-8")
        output = Path(self.temp.name) / "fixture.json"
        report = Path(self.temp.name) / "report.json"
        output.write_text("previous fixture", encoding="utf-8")
        report.write_text("previous report", encoding="utf-8")
        with self.assertRaises(CommandError):
            call_command("build_job_fixture", str(self.path), output=output, report=report, stdout=StringIO())
        self.assertEqual(output.read_text(encoding="utf-8"), "previous fixture")
        self.assertEqual(report.read_text(encoding="utf-8"), "previous report")
        with self.assertRaises(CommandError):
            call_command("build_job_fixture", str(self.path), output=self.path, report=report, stdout=StringIO())
        self.assertEqual(self.path.read_text(encoding="utf-8"), "[]")

    def test_committed_fixture_and_report_reproduce_exactly_from_preserved_snapshot(self):
        serialized, report = build_alio_fixture(
            ROOT / "data/job_postings_partial.json", as_of=date(2026, 12, 21),
        )
        self.assertEqual(serialized, FIXTURE.read_text(encoding="utf-8"))
        self.assertEqual(report, json.loads(REPORT.read_text(encoding="utf-8")))
        self.assertEqual(report["source_id_unique"], 565)
        self.assertEqual(report["fixture_count"], 529)
        self.assertEqual(len(report["excluded_candidates"]), 36)
        self.assertEqual(report["fixture_sha256"], hashlib.sha256(FIXTURE.read_text(encoding="utf-8").encode("utf-8")).hexdigest())
        original = json.loads((ROOT / "data/job_postings_partial.json").read_text(encoding="utf-8"))
        original = {row["provider_id"]: row for row in original if row["source"] == "alio"}
        for record in json.loads(serialized):
            expected = {**original[record["fields"]["provider_id"]]}
            expected["source_url"] = iri_to_uri(expected["source_url"].strip())
            self.assertEqual(record["fields"], expected)


class EmptyDatabaseFixtureTests(APITestCase):
    def setUp(self):
        # The Django test runner has just migrated this isolated test database.
        self.assertIn(("careers", "0001_initial"), MigrationRecorder.Migration.objects.values_list("app", "name"))
        self.assertEqual(JobPosting.objects.count(), 0)
        call_command("loaddata", str(FIXTURE), stdout=StringIO())
        self.assertEqual(JobPosting.objects.count(), 529)

    def test_fixture_load_reload_and_all_pages_have_529_unique_original_records(self):
        fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        expected_ids = {row["pk"] for row in fixture}
        actual_ids = set(JobPosting.objects.values_list("pk", flat=True))
        self.assertEqual(actual_ids, expected_ids)
        self.assertEqual(JobPosting.objects.values("source", "provider_id").distinct().count(), 529)
        groups = {normalized_identity({**row["fields"]}) for row in fixture}
        self.assertEqual(len(groups), 529)
        self.assertEqual(set(JobPosting.objects.values_list("source", flat=True)), {"alio"})
        call_command("loaddata", str(FIXTURE), stdout=StringIO())
        self.assertEqual(JobPosting.objects.count(), 529)
        listed_ids = []
        for page in range(1, 28):
            result = self.client.get("/api/v1/job-postings/", {"page": page})
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.data["count"], 529)
            listed_ids.extend(row["id"] for row in result.data["results"])
        self.assertEqual(len(listed_ids), 529)
        self.assertEqual(set(listed_ids), expected_ids)

    def test_actual_fixture_search_detail_status_and_filters(self):
        now = datetime(2026, 12, 21, 3, 0, tzinfo=datetime_timezone.utc)
        with patch("django.utils.timezone.now", return_value=now):
            for status, expected in (("open", 211), ("closed", 318), ("upcoming", 0), ("unknown", 0)):
                response = self.client.get("/api/v1/job-postings/", {"status": status})
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data["count"], expected)
                self.assertTrue(all(item["status"] == status for item in response.data["results"]))
            posting = JobPosting.objects.order_by("pk").first()
            detail = self.client.get(f"/api/v1/job-postings/{posting.pk}/")
            self.assertEqual(detail.status_code, 200)
            self.assertEqual(detail.data["source_url"], posting.source_url)
            self.assertEqual(detail.data["title"], posting.title)
            for parameter in ("q", "search"):
                response = self.client.get("/api/v1/job-postings/", {parameter: posting.title})
                self.assertEqual(response.status_code, 200)
                self.assertGreater(response.data["count"], 0)
                self.assertIn(posting.pk, [item["id"] for item in response.data["results"]])
            response = self.client.get("/api/v1/job-postings/", {
                "region": posting.region.split(",")[0],
                "career": posting.career,
                "job_category": posting.job_category,
            })
            self.assertEqual(response.status_code, 200)
            self.assertGreater(response.data["count"], 0)

    def test_recommendations_use_actual_fixture_and_only_date_open_records(self):
        now = datetime(2026, 12, 21, 3, 0, tzinfo=datetime_timezone.utc)
        today = now.date()
        posting = JobPosting.objects.filter(open_date__lte=today, deadline__gte=today).first()
        owner = get_user_model().objects.create_user(username="fixture-owner", target_role=posting.job_category)
        self.assertEqual(self.client.get("/api/v1/job-posting-recommendations/").status_code, 403)
        self.client.force_authenticate(owner)
        with patch("django.utils.timezone.now", return_value=now):
            response = self.client.get("/api/v1/job-posting-recommendations/")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["needs_profile"])
        self.assertGreater(len(response.data["results"]), 0)
        self.assertLessEqual(len(response.data["results"]), 5)
        for result in response.data["results"]:
            actual = JobPosting.objects.get(pk=result["id"])
            self.assertEqual(actual.source, "alio")
            self.assertLessEqual(actual.open_date, today)
            self.assertGreaterEqual(actual.deadline, today)
