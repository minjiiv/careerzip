"""Build a conservative ALIO fixture from the existing normalized snapshot.

No network requests or database writes. Attachments and linked pages are not copied.
"""
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

from django.core.exceptions import ValidationError
from django.core.serializers.json import DjangoJSONEncoder
from django.utils import timezone
from django.utils.encoding import iri_to_uri

from .models import JobPosting


LICENSE_URL = "https://www.data.go.kr/data/15125273/openapi.do"
POLICY_URL = "https://www.data.go.kr/ugs/selectPortalPolicyView.do"
LICENSE_CHECKED_ON = "2026-12-21"


def normalized_identity(row):
    return tuple("".join(row[field].casefold().split()) for field in ("organization", "title", "deadline"))


def build_alio_fixture(snapshot_path, *, minimum=500, as_of=None):
    if minimum < 1:
        raise ValueError("minimum must be at least 1.")
    as_of = as_of or timezone.localdate()
    if not isinstance(as_of, date):
        raise ValueError("as_of must be a date.")
    snapshot_path = Path(snapshot_path)
    # Git may check JSON out as CRLF on Windows. Hash canonical UTF-8/LF text
    # without rewriting the collected snapshot, so the report is portable.
    raw = snapshot_path.read_text(encoding="utf-8").encode("utf-8")
    rows = json.loads(raw.decode("utf-8"))
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON array of normalized postings.")
    fields = {field.name for field in JobPosting._meta.fields if field.editable and not field.primary_key}
    by_id = {}
    non_alio = 0
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValueError(f"Row {index}: expected an object.")
        if row.get("source") != "alio":
            non_alio += 1
            continue
        if row.keys() != fields:
            raise ValueError(f"Row {index}: missing or unexpected normalized fields.")
        identifier = row["provider_id"]
        if not isinstance(identifier, str) or not identifier.isascii() or not identifier.isdigit() or not 0 < int(identifier) <= 9223372036854775807:
            raise ValueError(f"Row {index}: ALIO ID must be a positive ASCII integer.")
        if identifier != str(int(identifier)):
            raise ValueError(f"Row {index}: ALIO ID must use canonical decimal form.")
        if identifier in by_id:
            raise ValueError(f"Row {index}: repeated ALIO provider ID.")
        if not all(isinstance(row[name], str) and row[name].strip() for name in (
            "title", "organization", "job_category", "region", "career", "source_url",
        )):
            raise ValueError(f"Row {index}: required text field is empty or invalid.")
        parts = urlsplit(row["source_url"])
        # Generic CMS navigation parameters such as `key` are not API credentials.
        sensitive = {"servicekey", "api_key", "apikey", "access_token", "token", "authorization"}
        if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username or parts.password:
            raise ValueError(f"Row {index}: source URL must be public HTTP(S) without credentials.")
        if any(key.casefold() in sensitive for key, _ in parse_qsl(parts.query, keep_blank_values=True)):
            raise ValueError(f"Row {index}: source URL contains a credential query parameter.")
        # Model validation also catches lengths, field types, dates and URL syntax.
        posting = JobPosting(**{**row, "source_url": iri_to_uri(row["source_url"].strip())})
        try:
            posting.full_clean(validate_unique=False, validate_constraints=False)
        except ValidationError as exc:
            # Field values and URLs are deliberately omitted from diagnostic logs.
            raise ValueError(f"Row {index}: invalid model fields.") from exc
        if not posting.open_date or not posting.deadline or posting.open_date > posting.deadline:
            raise ValueError(f"Row {index}: valid opening date and deadline are required.")
        if not timezone.is_aware(posting.fetched_at):
            raise ValueError(f"Row {index}: fetched_at must contain a timezone.")
        if not isinstance(posting.keywords, list) or not all(isinstance(item, str) for item in posting.keywords):
            raise ValueError(f"Row {index}: keywords must be a list of strings.")
        by_id[identifier] = {
            name: getattr(posting, name) for name in sorted(fields)
        }

    groups = {}
    excluded = []
    for identifier, values in sorted(by_id.items(), key=lambda item: int(item[0])):
        # Compare the original normalized date text, while retaining the original
        # field values and original source IDs in the exported representative.
        key = normalized_identity({**values, "deadline": values["deadline"].isoformat()})
        if key in groups:
            excluded.append({"kept_provider_id": groups[key]["provider_id"], "excluded_provider_id": identifier})
        else:
            groups[key] = values
    if len(groups) < minimum:
        raise ValueError(f"Found {len(groups)} conservative unique postings; expected at least {minimum}.")
    fixture = [
        {"model": "careers.jobposting", "pk": int(values["provider_id"]), "fields": values}
        for values in groups.values()
    ]
    # Match Django dumpdata's date encoding and produce a stable, reviewable file.
    fixture_json = json.dumps(fixture, cls=DjangoJSONEncoder, ensure_ascii=False, indent=2) + "\n"
    statuses = Counter()
    for values in groups.values():
        statuses["upcoming" if as_of < values["open_date"] else "closed" if as_of > values["deadline"] else "open"] += 1
    report = {
        "snapshot_file": snapshot_path.name,
        "snapshot_sha256": hashlib.sha256(raw).hexdigest(),
        "fixture_sha256": hashlib.sha256(fixture_json.encode("utf-8")).hexdigest(),
        "hash_text_encoding": "UTF-8 with line endings normalized to LF",
        "source": "alio",
        "source_rows": len(by_id),
        "ignored_non_alio_rows": non_alio,
        "source_id_unique": len(by_id),
        "fixture_count": len(fixture),
        "minimum": minimum,
        "conservative_grouping": "organization/title/deadline, casefolded with whitespace removed; lowest numeric provider_id retained",
        "excluded_candidates": excluded,
        "candidate_note": "Same-title records may be distinct positions or re-advertisements. Excluded conservatively, not proven duplicates.",
        "fetched_at_values": sorted({values["fetched_at"].isoformat() for values in groups.values()}),
        "as_of": as_of.isoformat(),
        "status_counts": dict(sorted(statuses.items())),
        "status_basis": "Stored opening/deadline dates in Asia/Seoul; no live closure or cancellation verification.",
        "license": {
            "catalog_url": LICENSE_URL,
            "policy_url": POLICY_URL,
            "catalog_label": "이용허락범위 제한 없음",
            "checked_on": LICENSE_CHECKED_ON,
            "scope": "Normalized public API fields and derived keyword tags only; no linked attachments, images, or page bodies.",
            "kogl_type": None,
        },
        "generated_synthetic_rows": 0,
        "live_source_revalidated": False,
    }
    return fixture_json, report
