# 김민지 minji-day2 — 두 번째 단위: 이용 조건과 실제 공고 fixture

2026-12-21. 첫 단위 로컬 커밋은 `d3e9496`이다. 같은 `minji-day2` 브랜치에서 진행했고 사용자가 두 번째 fixture 단위와 세 번째 AI API 단위의 순차 로컬 커밋을 승인했다. Push·MR 생성·리뷰·병합은 실행하지 않았다.

## 결과물

| 파일 | 용도 |
|---|---|
| `backend/careers/fixtures/job_postings_alio.json` | 기존 잡알리오 수집본에서 선택한 529건의 Django fixture |
| `backend/careers/fixture_builder.py` | DB 접근 없는 입력 검증·보수적 중복 후보 제외·일관된 fixture 변환 |
| `backend/careers/management/commands/build_job_fixture.py` | fixture·검증 보고서 재생성 명령 |
| `backend/careers/test_fixtures.py` | 생성 실패·원본 보존·줄바꿈별 재현성·빈 DB loaddata·검색·추천 검증 9개 |
| `backend/careers/fixture_ui_checks.py` | 실제 fixture의 Vue 검색·상세·추천·지원 등록 브라우저 시나리오 |
| `data/job_fixture_report.json` | 입력·출력 해시, 565개 원천 ID에서 529건 선택, 제외 후보 36개, 기준일별 상태 |
| `data/README.md` | 공식 출처·이용 범위·중복 기준·로드 방법·원천 재확인의 한계 |
| `README.md` | 첫 단위 커밋 및 최신 fixture 검증 문서 연결 |

공통 README 수정 이유와 영향을 먼저 공유했다. API·모델·설정·라우터·기존 import 명령·수집 원본·다른 팀원의 코드는 변경하지 않았다. 기존 원본 565 ID와 제출용 보수적 선택 529건은 다른 집계이며, 이전 검증 이력을 덮어쓰지 않았다.

## 1.2 외부 서비스 확인 상태

| 항목 | 확인 결과 |
|---|---|
| 잡알리오 API 이용 범위 | [공식 포털 상세 목록](https://www.data.go.kr/data/15125273/openapi.do)의 제한 없음 표시를 확인. 정규화된 공개 API 필드의 저장·표시·교육 제출용 fixture 공유에 적용 |
| 원문·첨부파일 | [포털 정책](https://www.data.go.kr/ugs/selectPortalPolicyView.do)의 제3자 권리 조건을 확인. 이번 fixture에는 원문 페이지 본문·이미지·첨부파일을 넣지 않음 |
| API 요청 조건 | 공개 명세에서 serviceKey, resultType, pageNo, numOfRows, ongoingYn 등과 기존 수집 코드 대조 |
| 개인 개발계정 호출 한도·잔여량 | 공식 공개 조회 결과와 현재 로컬 환경만으로 확인 못함. 계정별 이용현황 확인 필요. 제3자 사이트에 적힌 한도를 확정값으로 옮기지 않음 |
| 현재 API 키 설정 | 값 출력 없이 존재 여부만 검사. 검사 당시 `DATA_GO_KR_API_KEY`, `GMS_API_KEY`, `GMS_MODEL` 모두 미설정 |
| GMS 키 발급 | 사용자가 발급 완료를 알려 줌. 루트 `.env`에 빈 입력란을 준비하고 Git 제외 확인. 키 값은 전달받거나 로그에 출력하지 않음 |
| GMS 모델·구조화 응답 지원·크레딧·호출 한도·사용 조건 | 실제 계정 화면 및 인증 호출 미확인. 공개 GMS 홈페이지는 웹 조회 도구로 접근 불가. 다른 프로젝트의 모델명·예산을 우리 계정의 값으로 사용하지 않음 |

GMS 설정은 로컬 루트 `.env`의 `GMS_API_KEY=` 뒤에 값을 입력하고, GMS 계정에 표시된 정확한 모델명을 `GMS_MODEL=` 뒤에 입력한다. `.env`는 Git에서 제외되어 이번 커밋 대상이 아니다. 계정 정보 확인이 남았으므로 WBS 1.2 전체를 완료로 판단하지 않았다.

## 검증 결과와 재현

- API·데이터 검증: fixture 테스트 9개 + 기존 테스트 47개 = **56개 통과**. 최초 55개 검증 후 커밋 전 Windows CRLF/LF 재현성 테스트 1개를 추가했다.
- 별도 빈 DB에 전체 migrate 후 loaddata·재로드, 원천 ID 고유성 및 보수적 그룹 고유성 529건, 27페이지 전수 조회, 검색·상세·상태·지역/경력/직종 필터·추천 확인.
- 원본 필드와 fixture의 각 항목을 대조. source_url의 Django 호환 URI 인코딩 외 원천 값·접수 기간·수집일을 유지. 출처가 다른 클린아이 및 합성 공고는 미포함.
- 실제 fixture를 쓴 Chromium 브라우저 **1개 통과**: 529건 목록 → 검색 → 원문 링크를 가진 상세 → 로그인·프로필 → 추천 최대 5건 → 지원 등록 201. 개인정보 계정·지원 기록은 임시 테스트 데이터이고 공고는 실제 fixture만 사용.
- Django check 및 git diff --check 통과. 실행 중인 임시 테스트 서버·DB는 종료·폐기. 개발 DB에는 fixture나 테스트 데이터를 쓰지 않았다.

```powershell
# 루트: 모든 API·데이터 회귀 검증
.\.venv\Scripts\python.exe backend/manage.py test careers accounts experiences applications community.tests community.test_integration --noinput

# 루트: 빈 DB migrate·loaddata가 보이는 상세 실행
.\.venv\Scripts\python.exe backend/manage.py test careers.test_fixtures --noinput --verbosity 2

# 루트: 실제 fixture Vue 흐름 한 개만 실행. 포트 8000·5173이 비어 있어야 함.
.\.venv\Scripts\python.exe backend/manage.py test careers.fixture_ui_checks.CollectedFixtureUITests.test_real_fixture_public_search_detail_recommendations_and_application --settings=config.browser_test_settings --noinput
```

Python·Playwright·Vue 의존성 준비와 서버 실행은 [첫 단위 실행 안내](minji-day2-f08.md)를 따른다. 외부 키 없이 fixture 검증이 가능하다. 자동 브라우저 테스트는 `fixture-ui` 계정을 임시 DB에 만들고 종료 시 폐기한다. 수동으로 확인하려면 `/signup`에서 직접 계정을 만든 뒤 `/profile`에서 예를 들어 희망 직무 `행정`을 저장하고 `/jobs` 및 `/jobs/<공고ID>`에서 확인한다. 실제 마감일이 지나면 추천이 비어 있을 수 있다. 재현 가능한 자동 검증에서는 서버 날짜만 2026-12-21로 고정한다.

## 간트차트 반영 상태

스프레드시트 도구로 편집 후보를 만들어 원본과 비교했다. 수정 대상 외 셀 값·수식은 보존되었지만 도구 내보내기에서 기존 인쇄 여백·방향이 유지되지 않았다. 다른 팀원의 서식을 보존하기 위해 **원본 XLSX는 덮어쓰지 않았으며 간트차트 업데이트는 미완료**다. 후보와 미리보기는 무시되는 로컬 작업 폴더에만 있고 커밋 대상이 아니다.

다음 내용을 김민지 담당 행에 반영할 필요가 있다. 다른 담당자의 상태·진행률·일정은 변경 대상이 아니다.

| WBS / 행 | 필요한 검증 메모 | 상태 / 진행률 |
|---|---|---|
| 1.2 / 12 | 포털 이용 조건 확인. GMS 키 발급은 사용자 확인, 모델·한도·실제 인증 검증 남음 | 기존 완료를 진행 중으로 정정 필요 / 미산정 |
| 2.2 / 17 | F08 보완 로컬 커밋 d3e9496. 기존 565 ID에서 보수적으로 선택한 529건 fixture 빈 DB·Vue 검증 통과. 원천 재확인 및 push·MR 병합 미완료 | 진행 중 유지 / 미산정 |
| 4.2 / 27 | 실제 fixture loaddata·조회·추천·지원 연계 검증 통과. GMS·AI 오류 및 전체 통합 검증 미완료 | 진행 중으로 갱신 필요 / 미산정 |

## 남은 의존성

GMS 계정 모델·한도·인증 호출과 F03·F04 API·오류 보존 검증은 다음 작업이다. F03·F04의 Vue 화면은 김소정 3.2에 의존하며, F08 새 필터 컨트롤·상태 표시는 권현주 3.3 연계 항목이다. 전체 4.1·4.2 검증이 끝나지 않아 권장 F06은 보류한다. 이번 fixture 로드 성공을 WBS 전체 또는 MR 병합 완료로 표시하지 않았다.

제안 커밋 메시지: `feat: 잡알리오 공고 fixture와 빈 DB 검증 추가`
