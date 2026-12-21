"""Normalize fields shared by the snapshot collector and live ALIO sync."""
import re
from datetime import datetime
from urllib.parse import parse_qsl, urlsplit


TERMS = (
    "Python", "SQL", "Java", "JavaScript", "Django", "Vue", "AI", "데이터 분석",
    "데이터분석", "정보통신", "회계", "재무", "사무", "행정", "연구", "품질관리",
    "생산관리", "안전관리", "화학", "환경", "전기", "기계", "보건", "간호", "운전",
    "시설관리", "사회복지", "경비", "청소", "사업관리", "ADsP", "SQLD", "컴퓨터활용능력",
    "정보처리기사", "화공기사",
)
ALIO_URL = "https://apis.data.go.kr/1051000/recruitment/list"
CREDENTIAL_FIELDS = {"servicekey", "api_key", "apikey", "access_token", "token", "authorization"}


def text(value):
    if isinstance(value, list):
        return ", ".join(filter(None, (text(item) for item in value)))
    if value is None:
        return ""
    value = str(value).strip()
    return "" if value.lower() in {"", "-", "null", "none", "nan"} else value


def day(value):
    value = text(value)
    for pattern in ("%Y%m%d", "%Y-%m-%d", "%Y.%m.%d"):
        try:
            return datetime.strptime(value, pattern).date().isoformat()
        except ValueError:
            pass
    return None


def public_url(value):
    value = text(value)
    try:
        parts = urlsplit(value)
    except ValueError:
        return ""
    if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username or parts.password:
        return ""
    if any(name.casefold() in CREDENTIAL_FIELDS for name, _ in parse_qsl(parts.query)):
        return ""
    return value


def keywords(*values):
    combined = " ".join(text(value) for value in values)
    result = []
    for term in TERMS:
        pattern = re.escape(term)
        if term.isascii():
            pattern = rf"(?<![a-zA-Z0-9]){pattern}(?![a-zA-Z0-9])"
        if re.search(pattern, combined, re.IGNORECASE):
            result.append(term)
    return result


def normalized(source, provider_id, title, organization, category, region, career, start, end, link, *extras, fetched_at):
    return {
        "source": source, "provider_id": text(provider_id), "title": text(title),
        "organization": text(organization), "job_category": text(category), "region": text(region),
        "career": text(career), "open_date": day(start), "deadline": day(end),
        "source_url": public_url(link), "keywords": keywords(title, category, *extras),
        "fetched_at": fetched_at,
    }


def alio_row(row, *, fetched_at):
    return normalized(
        "alio", row.get("recrutPblntSn"), row.get("recrutPbancTtl"), row.get("instNm"),
        row.get("ncsCdNmLst"), row.get("workRgnNmLst"), row.get("recrutSeNm"),
        row.get("pbancBgngYmd"), row.get("pbancEndYmd"), row.get("srcUrl"),
        row.get("aplyQlfcCn"), row.get("prefCn"), row.get("prefCondCn"), fetched_at=fetched_at,
    )


def merge_posting_metadata(existing, other):
    for field in ("region", "job_category", "career"):
        values = f"{existing[field]},{other[field]}".split(",")
        existing[field] = ", ".join(dict.fromkeys(value.strip() for value in values if value.strip()))
    existing["keywords"] = sorted(set(existing["keywords"]) | set(other["keywords"]))
