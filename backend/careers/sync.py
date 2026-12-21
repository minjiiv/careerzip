"""Fetch and publish a complete snapshot of ALIO's ongoing postings."""
from datetime import datetime, time, timedelta
from time import monotonic
from urllib.parse import unquote
from zoneinfo import ZoneInfo

import requests
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.encoding import iri_to_uri

from .models import JobPosting, JobPostingSync
from .posting_fields import ALIO_URL, alio_row, merge_posting_metadata


SOURCE = "alio"
KOREA = ZoneInfo("Asia/Seoul")
PAGE_SIZE = 100
MAX_PAGES = 200
COLLECTION_LIMIT_SECONDS = 120
LEASE_DURATION = timedelta(minutes=5)
REFRESH_COOLDOWN = timedelta(minutes=1)


class PostingSyncError(Exception):
    """An actionable message that never contains a provider URL or API key."""


def fetch_page(session, key, page):
    try:
        response = session.get(
            ALIO_URL,
            params={
                "serviceKey": key, "pageNo": page, "numOfRows": PAGE_SIZE,
                "resultType": "json", "ongoingYn": "Y",
            },
            timeout=(5, 15),
            allow_redirects=False,
        )
        if response.status_code != 200:
            raise PostingSyncError(f"잡알리오 {page}페이지 HTTP {response.status_code}")
        data = response.json()
    except (requests.RequestException, ValueError):
        raise PostingSyncError(f"잡알리오 {page}페이지에 연결하지 못했거나 응답 형식이 올바르지 않습니다.") from None
    if not isinstance(data, dict) or str(data.get("resultCode")) != "200":
        raise PostingSyncError(f"잡알리오 {page}페이지 조회에 실패했습니다. API 키와 활용 승인을 확인하세요.")
    items = data.get("result")
    total = str(data.get("totalCount"))
    if not isinstance(items, list) or not total.isascii() or not total.isdigit() or len(total) > 8:
        raise PostingSyncError(f"잡알리오 {page}페이지의 목록 또는 전체 건수가 올바르지 않습니다.")
    return items, int(total)


def fetch_postings(api_key, fetched_at):
    records = {}
    pages_seen = set()
    fetched_count = 0
    total = None
    started = monotonic()
    with requests.Session() as session:
        for page in range(1, MAX_PAGES + 1):
            if monotonic() - started >= COLLECTION_LIMIT_SECONDS:
                raise PostingSyncError("잡알리오 공고 수집 제한 시간을 넘겼습니다.")
            items, page_total = fetch_page(session, api_key, page)
            if total is None:
                total = page_total
            if page_total != total or fetched_count + len(items) > total or (not items and fetched_count < total):
                raise PostingSyncError("잡알리오 목록이 수집 중 변경되었거나 일부 페이지가 누락되었습니다.")
            page_ids = []
            for item in items:
                if not isinstance(item, dict):
                    raise PostingSyncError(f"잡알리오 {page}페이지에 올바르지 않은 공고가 있습니다.")
                row = alio_row(item, fetched_at=fetched_at)
                provider_id = row["provider_id"]
                if not provider_id or not row["title"] or not row["organization"]:
                    raise PostingSyncError(f"잡알리오 {page}페이지 공고에 필수 항목이 누락되었습니다.")
                page_ids.append(provider_id)
                if provider_id in records:
                    merge_posting_metadata(records[provider_id], row)
                else:
                    records[provider_id] = row
            page_identity = tuple(page_ids)
            if page_identity in pages_seen:
                raise PostingSyncError("잡알리오에서 같은 페이지를 반복해서 반환했습니다.")
            pages_seen.add(page_identity)
            fetched_count += len(items)
            if fetched_count == total:
                break
        else:
            raise PostingSyncError("잡알리오 전체 공고를 수집하기 전에 페이지 제한에 도달했습니다.")

    postings = []
    for row in records.values():
        row["source_url"] = iri_to_uri(row["source_url"])
        for field in ("region", "job_category", "career"):
            row[field] = row[field][:JobPosting._meta.get_field(field).max_length]
        posting = JobPosting(**row)
        try:
            posting.full_clean(validate_unique=False, validate_constraints=False)
        except ValidationError as exc:
            if set(exc.error_dict) != {"source_url"}:
                raise PostingSyncError("잡알리오 공고에 저장할 수 없는 필드가 있습니다.") from None
            posting.source_url = ""
        postings.append(posting)
    return postings


def sync_alio(api_key, *, force=False, from_page=False):
    key = unquote(api_key.strip())
    if not key:
        raise PostingSyncError("루트 .env에 DATA_GO_KR_API_KEY를 설정하세요.")
    now = timezone.now()
    today = timezone.localdate(now, KOREA)
    day_start = datetime.combine(today, time.min, tzinfo=KOREA)
    lease_until = now + LEASE_DURATION
    state, _ = JobPostingSync.objects.get_or_create(source=SOURCE)
    available = JobPostingSync.objects.filter(pk=state.pk).filter(
        Q(lease_until__isnull=True) | Q(lease_until__lte=now),
    )
    if from_page:
        cutoff = now - REFRESH_COOLDOWN
        available = available.filter(
            Q(last_attempt_at__isnull=True) | Q(last_attempt_at__lte=cutoff),
            Q(last_success_at__isnull=True) | Q(last_success_at__lte=cutoff),
        )
    elif not force:
        available = available.filter(Q(last_success_at__isnull=True) | Q(last_success_at__lt=day_start))
    if not available.update(lease_until=lease_until, last_attempt_at=now):
        return None

    claim = JobPostingSync.objects.filter(pk=state.pk, lease_until=lease_until)
    try:
        postings = fetch_postings(key, now)
        with transaction.atomic():
            finished_at = timezone.now()
            if not claim.filter(lease_until__gt=finished_at).update(
                last_success_at=finished_at, lease_until=None,
            ):
                raise PostingSyncError("수집 작업의 갱신 권한이 만료되었습니다. 다음 실행에서 다시 수집합니다.")
            # Ongoing posts absent from a complete snapshot remain available by ID.
            finished_on = timezone.localdate(finished_at, KOREA)
            JobPosting.objects.filter(
                source=SOURCE, source_inactive=False, open_date__lte=finished_on,
                deadline__gte=finished_on,
            ).update(source_inactive=True)
            JobPosting.objects.bulk_create(
                postings,
                update_conflicts=True,
                unique_fields=["source", "provider_id"],
                update_fields=[
                    field.name for field in JobPosting._meta.fields
                    if not field.primary_key and field.name not in {"source", "provider_id"}
                ],
            )
    finally:
        claim.update(lease_until=None)
    return len(postings)
