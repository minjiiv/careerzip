# 채용공고 수집본과 제출용 fixture

제출용 Django fixture는 `backend/careers/fixtures/job_postings_alio.json`이다. 기존 `job_postings_partial.json`은 정규화 수집본이며 Django loaddata 형식이 아니다. 원본과 `collection_report.json`은 변경하지 않았다.

## 출처와 이용 범위

- 원천: [공공데이터포털 공공기관 채용정보 조회서비스(15125273)](https://www.data.go.kr/data/15125273/openapi.do), 잡알리오 공공기관 채용공시 API.
- 확인일: 2026-12-21. 공식 목록의 이용허락 표시는 **이용허락범위 제한 없음**, 비용은 무료다. [포털 이용정책](https://www.data.go.kr/ugs/selectPortalPolicyView.do)은 제3자 권리가 있는 자료의 별도 권리 확인을 요구한다.
- 이번 fixture는 기존 API의 제목·기관·직종·지역·경력·접수 기간·공고 ID·원문 링크·수집 시각과 파생 키워드만 사용한다. 이 공개 API 필드의 로컬 저장·표시·정규화·교육 제출용 공유에 위 목록의 허락범위를 적용했다. 기관별 원문 페이지 본문·이미지·첨부파일은 복제하지 않았다. 외부 원문 링크는 해당 자료 전체의 재배포 허락을 뜻하지 않는다.
- 공공누리 유형 번호는 지정하지 않았다. 포털의 허락 표시를 임의로 CC 라이선스나 특정 공공누리 유형으로 바꾸지 않는다. 제출 시 이 출처 문서와 개별 `source_url`, `fetched_at`을 함께 보존한다.
- 클린아이 626건은 이번 fixture에서 제외했다. 클린아이의 이용 조건이나 전국 지역 커버리지는 이번 단위에서 확인하지 않았다.

## 실제 데이터와 중복 기준

수집본은 2026-12-10 17:07:05 +09:00에 기록된 1,191건(잡알리오 565건·클린아이 626건)이다. 수집 코드의 `recrutPblntSn` → `provider_id` 매핑과 원본 필드를 대조했다. 이번 작업에서 실시간 재수집이나 원천 API 응답 재대조는 하지 않았다.

잡알리오의 `(source, provider_id)` 고유 건수는 565건이다. 그 안에서 **기관·제목·마감일의 공백 제거·대소문자 정규화** 기준으로 529개 그룹이 확인되어, 그룹마다 가장 작은 원천 ID 한 건을 선택했다. 제외 후보 36건은 경력·접수 시작일 등이 다른 별도 모집일 수도 있으므로 실제 중복으로 확정한 것이 아니다. 중복 가능성을 과대 집계하지 않도록 제출 건수에서 보수적으로 제외했다. 원천 값을 병합하거나 새 공고·날짜를 만들어내지 않았다.

필수 필드·모델 길이·HTTP(S) URL·날짜 순서·수집 시각의 시간대·키워드 형식을 검증한다. URL에 계정 정보나 알려진 인증 파라미터(serviceKey 등)가 있으면 내보내기를 거부한다. `job_fixture_report.json`에는 입력·fixture SHA-256, 선택 건수, 제외 ID, 출처·허락범위 근거, 날짜별 상태 집계를 기록했다. 해시는 Windows Git 줄바꿈 변환에 영향받지 않도록 UTF-8 텍스트의 줄바꿈을 LF로 정규화해 계산하며 원본 파일은 변경하지 않는다. 고정 PK는 원천 잡알리오 ID의 정수값이다.

2026-12-21 한국 날짜 기준 저장된 접수 기간으로 계산하면 접수 중 211건·마감 318건이다. 날짜는 원본 그대로이며, 실제 원천의 취소·조기 마감·링크 접근 가능 여부를 전수 확인한 것은 아니다. 브라우저 테스트는 서버 날짜를 이 기준일로 고정하고 저장 공고를 변경하지 않는다.

## 재생성과 검증

저장소 루트에서:

```powershell
.\.venv\Scripts\python.exe backend/manage.py build_job_fixture data/job_postings_partial.json --output backend/careers/fixtures/job_postings_alio.json --report data/job_fixture_report.json --as-of 2026-12-21
.\.venv\Scripts\python.exe backend/manage.py test careers.test_fixtures --noinput --verbosity 2
```

생성 명령은 DB를 읽거나 쓰지 않는다. 검증 명령은 별도 빈 테스트 DB를 만들고 모든 마이그레이션을 적용한 뒤 fixture를 loaddata로 로드·재로드한다. 529개 고유 공고, 27페이지 전체 조회, 검색·필터·상세·추천을 검증하고 테스트 DB를 폐기한다. 실제 fixture를 사용한 Vue 검증 명령은 [두 번째 작업 단위 기록](../docs/verification/minji-day2-fixtures.md)에 있다.

별도로 준비한 **빈 로컬 DB**에 직접 로드할 때만 아래 명령을 사용한다. 이미 import 명령으로 데이터를 넣은 DB는 원천 ID와 PK가 다를 수 있으므로 기존 개발 DB에 중복 로드하지 않는다.

```powershell
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py loaddata backend/careers/fixtures/job_postings_alio.json
```

API 목록 `http://127.0.0.1:8000/api/v1/job-postings/`의 count는 빈 DB 로드 후 529가 되어야 한다. 기존 개발 DB를 보존하면서 확인하려면 위 자동 테스트를 권장한다. API 키는 로드에 필요하지 않으며, fixture나 검증 보고서에 포함하지 않는다.
