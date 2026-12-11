import json
import os
import re
import time
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import unquote, urlsplit

import requests
from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / '.env', override=True)
API_KEY = unquote(os.getenv('DATA_GO_KR_API_KEY', '').strip())
ALIO_URL = 'https://apis.data.go.kr/1051000/recruitment/list'
CLEANEYE_URL = 'https://apis.data.go.kr/B551982/openApiEmployInfo/openXmlEmployInfo'
# 후보 코드: 공식 시도코드 조회 결과와 대조 필요. .env에서 수정 가능.
CODES = list(dict.fromkeys(x.strip() for x in os.getenv('CLEANEYE_REGION_CODES', ','.join(f'007{i:03d}' for i in range(1, 18))).split(',') if x.strip()))
KST = timezone(timedelta(hours=9))
TODAY = datetime.now(KST).date()
FETCHED_AT = datetime.now(KST).isoformat(timespec='seconds')
TARGET = 500
PAGE_SIZE = 100
SESSION = requests.Session()
TERMS = ('Python', 'SQL', 'Java', 'JavaScript', 'Django', 'Vue', 'AI', '데이터 분석', '데이터분석', '정보통신', '회계', '재무', '사무', '행정', '연구', '품질관리', '생산관리', '안전관리', '화학', '환경', '전기', '기계', '보건', '간호', '운전', '시설관리', '사회복지', '경비', '청소', '사업관리', 'ADsP', 'SQLD', '컴퓨터활용능력', '정보처리기사', '화공기사')


def text(value):
    if isinstance(value, list):
        return ', '.join(filter(None, (text(v) for v in value)))
    if value is None:
        return ''
    s = str(value).strip()
    return '' if s.lower() in {'', '-', 'null', 'none', 'nan'} else s


def day(value):
    s = text(value)
    for fmt in ('%Y%m%d', '%Y-%m-%d', '%Y.%m.%d'):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def url(value):
    s = text(value)
    try:
        p = urlsplit(s)
        return s if p.scheme in ('https', 'http') and p.netloc and not p.username and not p.password else ''
    except ValueError:
        return ''


def keywords(*values):
    s = ' '.join(text(v) for v in values)
    result = []
    for term in TERMS:
        pattern = (r'(?<![a-zA-Z0-9])' + re.escape(term) + r'(?![a-zA-Z0-9])') if term.isascii() else re.escape(term)
        if re.search(pattern, s, re.I):
            result.append(term)
    return result


def normalized(source, provider_id, title, organization, category, region, career, start, end, link, *extras):
    return dict(source=source, provider_id=text(provider_id), title=text(title), organization=text(organization), job_category=text(category), region=text(region), career=text(career), open_date=day(start), deadline=day(end), source_url=url(link), keywords=keywords(title, category, *extras), fetched_at=FETCHED_AT)


def alio_row(j):
    return normalized('alio', j.get('recrutPblntSn'), j.get('recrutPbancTtl'), j.get('instNm'), j.get('ncsCdNmLst'), j.get('workRgnNmLst'), j.get('recrutSeNm'), j.get('pbancBgngYmd'), j.get('pbancEndYmd'), j.get('srcUrl'), j.get('aplyQlfcCn'), j.get('prefCn'), j.get('prefCondCn'))


def cleaneye_row(j):
    return normalized('cleaneye', j.get('NO'), j.get('ENT_TITLE'), j.get('ENT_NAME'), j.get('ENT_RECRUIT'), j.get('SIDO_CD'), j.get('EMPLOY_GB'), j.get('PUB_DATE'), j.get('PUB_END_DATE'), j.get('URL'), j.get('DUTY_DETAIL'), *(j.get(f'ENT_LICENSE{i}') for i in range(1, 5)))


def request(api_url, params):
    # 예외에 인증키가 포함된 URL이 나올 수 있으므로 외부에는 오류 종류만 출력.
    r = SESSION.get(api_url, params=params, timeout=30)
    r.raise_for_status()
    return r


def fetch_alio(rows, report):
    if not API_KEY:
        report['errors'].append('잡알리오 인증키 미설정')
        return
    seen = set()
    fetched = 0
    for page in range(1, 201):
        try:
            data = request(ALIO_URL, dict(serviceKey=API_KEY, pageNo=page, numOfRows=PAGE_SIZE, resultType='json', ongoingYn='Y')).json()
            if str(data.get('resultCode')) != '200':
                raise ValueError('API 응답 오류')
            items = data.get('result')
            if not isinstance(items, list):
                raise ValueError('응답 구조 오류')
            total = int(data.get('totalCount') or 0)
            report['alio_reported_total'] = total
            fetched += len(items)
            count_before = len(seen)
            for j in items:
                row = alio_row(j)
                rows.append(row)
                if row['provider_id']:
                    seen.add(row['provider_id'])
            print(f'잡알리오 {page}페이지: {len(items)}건 / 고유 ID {len(seen)}건')
            if fetched >= total:
                return
            if not items or len(seen) == count_before:
                report['errors'].append('잡알리오 페이지 조기 종료: 전체 건수 미도달')
                return
            time.sleep(0.4)
        except (requests.RequestException, ValueError, TypeError, AttributeError) as e:
            report['errors'].append(f'잡알리오 {page}페이지: {type(e).__name__}')
            return
    report['errors'].append('잡알리오 최대 페이지 도달')


def fetch_cleaneye(rows, report):
    if not API_KEY:
        report['errors'].append('클린아이 인증키 미설정')
        return
    for code in CODES:
        try:
            r = request(CLEANEYE_URL, dict(serviceKey=API_KEY, sidoCd=code, type='xml'))
            root = ET.fromstring(r.content)
            for node in root.iter():
                node.tag = node.tag.split('}')[-1]
            if root.findtext('.//resultCode') != '0':
                raise ValueError('API 응답 오류')
            items = [{c.tag: c.text for c in item} for item in root.findall('.//item')]
            active = [j for j in items if text(j.get('STATUS')) in ('모집중', '모집 중', '접수중', '접수 중')]
            rows.extend(cleaneye_row(j) for j in active)
            names = sorted({text(j.get('SIDO_CD')) for j in items} - {''})
            report['cleaneye_regions'][code] = dict(returned=len(items), active=len(active), regions=names)
            print(f'클린아이 {code} {", ".join(names) or "지역명 미확인"}: {len(items)}건 / 모집중 {len(active)}건')
        except (requests.RequestException, ET.ParseError, ValueError, TypeError) as e:
            report['errors'].append(f'클린아이 {code}: {type(e).__name__}')
            print(f'클린아이 {code}: 조회 실패 ({type(e).__name__})')
        time.sleep(0.4)


def validate(rows, report):
    unique = {}
    rejected = Counter()
    duplicates = 0
    missing = Counter()
    for row in rows:
        for field in ('provider_id', 'title', 'organization', 'job_category', 'region', 'career', 'open_date', 'deadline', 'source_url'):
            if not row[field]:
                missing[field] += 1
        if not all(row[k] for k in ('provider_id', 'title', 'organization')):
            rejected['ID/제목/기관 누락'] += 1
            continue
        if not row['deadline'] or row['deadline'] < TODAY.isoformat():
            rejected['마감일 누락 또는 마감'] += 1
            continue
        if row['open_date'] and row['open_date'] > TODAY.isoformat():
            rejected['접수 시작 전'] += 1
            continue
        if not row['source_url']:
            rejected['원문 링크 누락'] += 1
            continue
        key = (row['source'], row['provider_id'])
        if key in unique:
            duplicates += 1
            # 서로 다른 지역·직무 행이 동일 공고로 돌아오면 값을 합친다.
            old = unique[key]
            for f in ('region', 'job_category', 'career'):
                old[f] = ', '.join(dict.fromkeys(x.strip() for x in (old[f] + ',' + row[f]).split(',') if x.strip()))
            old['keywords'] = sorted(set(old['keywords'] + row['keywords']))
        else:
            unique[key] = row
    # 출처가 다른 공고 중 제목·기관·마감일이 정확히 일치하는 경우만 제거.
    result = []
    cross = {}
    cross_count = 0
    for row in unique.values():
        k = tuple(re.sub(r'\s+', '', row[f]).casefold() for f in ('organization', 'title', 'deadline'))
        if k in cross and cross[k] != row['source']:
            cross_count += 1
            continue
        cross.setdefault(k, row['source'])
        result.append(row)
    result.sort(key=lambda x: (x['deadline'], x['source'], x['provider_id']))
    report.update(raw_rows=len(rows), missing_fields=dict(missing), rejected=dict(rejected), within_source_duplicates=duplicates, exact_cross_source_duplicates=cross_count, valid_count=len(result), by_source=dict(Counter(r['source'] for r in result)), target_met=len(result) >= TARGET)
    return result


def main():
    if not API_KEY:
        raise SystemExit('오류: .env 파일의 DATA_GO_KR_API_KEY를 확인하세요.')
    print('공공데이터포털 공통 인증키: 설정 완료')
    print('잡알리오 / 클린아이: 동일한 인증키 사용')
    rows = []
    report = dict(fetched_at=FETCHED_AT, errors=[], cleaneye_regions={}, requested_region_codes=CODES, target=TARGET)
    fetch_alio(rows, report)
    fetch_cleaneye(rows, report)
    jobs = validate(rows, report)
    out = BASE / 'data'
    out.mkdir(exist_ok=True)
    # 실패한 재수집으로 정상적인 이전 파일을 덮어쓰지 않음.
    complete = not report['errors'] and report['target_met']
    name = 'job_postings.json' if complete else 'job_postings_partial.json'
    (out / name).write_text(json.dumps(jobs, ensure_ascii=False, indent=2), encoding='utf-8')
    report['output'] = name
    report['all_requested_calls_succeeded'] = not report['errors']
    (out / 'collection_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print('\n=== 수집 결과 ===')
    print('유효 고유 공고:', len(jobs))
    print('출처별:', report['by_source'])
    print('500건 목표:', '충족' if report['target_met'] else '미충족')
    print('호출 오류:', report['errors'] or '없음')
    print('저장 위치:', out / name)
    print('검증 보고서:', out / 'collection_report.json')
    print('참고: 시도코드 후보의 전국 커버리지와 배포 권한은 별도 확인 필요.')


if __name__ == '__main__':
    main()
