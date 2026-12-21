# 김민지 minji-day2 — 세 번째 단위: GMS·STAR·자소서 API

2026-12-21. 첫 F08 단위는 로컬 커밋 `d3e9496`, [두 번째 fixture 단위](minji-day2-fixtures.md)는 `34f37f6`이다. 사용자가 지금까지의 작업을 순서대로 커밋하도록 명시적으로 승인해 이번 AI API를 세 번째 로컬 커밋 단위로 기록한다. Push·MR 생성·리뷰·병합은 실행하지 않았다.

## 구현 및 영향

| 영역 / 변경 파일 | 구현 결과 |
|---|---|
| `insights/gms.py`, `validation.py`, `__init__.py` | 서버 전용 GMS JSON 호출, 연결·읽기 제한시간, 재시도·리다이렉트 없음, 엄격한 JSON·응답 검증, 502/504 오류 매핑 |
| `experiences/ai.py`, `views.py`, `serializers.py` | 본인 경험 STAR 생성·조회·수정, 최초 201·재생성 200, 실패 시 기존 분석과 사용자 수정 보존 |
| `applications/models.py`, `migrations/0002_*.py` | ERD의 Essay·EssayExperience·유일 연결 제약, 지원 삭제 시 하위 자소서/연결 CASCADE |
| `applications/ai.py`, `views.py`, `serializers.py` | 본인 지원의 문항·초안·경험 연결 CRUD, 최대 3건 매칭, 후보 소유권·ID 검증, 같은 회사의 다른 문항 사용 경험 중복 계산 |
| `config/settings.py`, `urls.py`, `.env.example` | 서버 GMS 설정과 명세의 자소서 경로 등록. 실제 키·모델명은 저장소에 미포함 |
| `insights/tests.py`, `experiences/test_analysis.py`, `applications/test_essays.py` | 새 모의 AI·STAR·자소서 API 검증 26개 |
| `insights/browser_checks.py` | 실제 브라우저 세션·CSRF로 STAR·초안·매칭 API 호출 및 오류 후 보존 확인. GMS HTTP는 모의 응답 |
| `insights/live_checks.py` | 명시적 실행 동의 플래그가 있을 때만 실제 GMS를 호출하는 가상 데이터 기반 검증. 일반 테스트 검색 대상에서 제외 |
| API 명세·백엔드 구성·이번 문서 | 응답 계약, 후보·중복 기준, 설정·마이그레이션·검증·남은 의존성 기록 |

모델·설정·URL·API 명세 수정 이유와 영향을 먼저 사용자에게 공유했다. 기존 F01·F02·F05·F08·F09 응답과 프런트엔드 코드는 변경하지 않았다. 마이그레이션은 자소서 관련 테이블·연결만 추가하며, 이번 검증에서는 개발 DB에 migrate를 실행하지 않았다.

성공한 STAR 재생성은 기존 사용자 수정을 새 분석으로 교체한다. 오류나 구조 검증 실패가 발생하면 기존 분석을 갱신하지 않는다. 매칭 호출은 초안이나 실제 사용 경험 연결을 자동으로 저장하지 않는다. 추천에서 선택한 경험은 문항 PATCH로 별도 저장한다.

AI에 보내는 STAR 입력은 제목·분류·역할·설명·성과·키워드이다. 매칭 입력은 회사·직무·인재상·문항과 본인 후보의 관련 설명·키워드·저장된 역량이다. 계정명·이메일·다른 사용자 데이터·자소서 초안은 보내지 않는다. 응답 형식만으로 생성 내용의 사실성을 보증할 수 없으므로 프롬프트에서 원문 사실만 쓰고 부족한 정보는 확인 대상으로 남기도록 지시한다.

## 검증 결과

- 새 AI 테스트 26개를 포함한 API·데이터 회귀 테스트 **82개 통과**. 최초 81개 검증 후 fixture의 CRLF/LF 재현성 테스트 1개를 추가해 전체를 재실행했다. 테스트 DB를 새로 생성·마이그레이션하고 종료 후 폐기했다.
- 인증·CSRF·관리자 포함 소유권, 상위 지원과 문항의 소속, 허용 메서드, 200/201/204/400/403/404/405/502/504를 검증했다.
- GMS 모의 정상 응답, 연결 오류·시간 초과, HTTP 오류·리다이렉트, 잘못된 JSON·중복 키·NaN·누락 필드·자료형·잘린 응답·거부 응답을 검증했다. 제공자 응답·가짜 테스트 키가 오류에 노출되지 않는지 확인했다.
- STAR 생성 실패 때 신규 기록 없음, 재생성 실패 때 사용자 수정 유지, 역량 수정 후 기존 F02 역량 필터 반영을 확인했다.
- 자소서의 잘못된 경험 연결 시 초안·연결 보존, 최대 3건 매칭, 같은 회사의 다른 문항 중복, 다른 회사·다른 사용자 제외, 없는/타인/전송 후보 외 ID와 도중에 삭제된 경험 ID 거부를 확인했다.
- Django check, makemigrations --check --dry-run 통과. 개발 DB·실제 공고 수집본·간트차트 원본은 보존했다.
- Chromium **9개 통과**: 기존 F08·F09 및 경험 역량 추천 7개, 실제 fixture 흐름 1개, 모의 GMS HTTP 응답을 사용한 브라우저 API 흐름 1개. 로그인 세션·CSRF, STAR 생성·사용자 수정·실패 후 보존, 문항 생성·매칭·선택 저장·다른 문항 중복·오류 후 초안 보존을 확인했다. GMS 실제 호출과 F03/F04 화면 구현 완료를 의미하지 않는다.
- `git diff --check` 통과. 이번 단위에서 Vue 소스는 변경하지 않았다.

### 실제 GMS 후속 확인 (2026-12-21)

사용자가 `.env` 저장을 마친 뒤 새 Django 프로세스에서 키·모델의 설정 여부만 다시 확인해 두 값 모두 읽히는 것을 확인했다. 키 값은 출력하지 않았고 Git 제외 상태를 유지했다. 이어서 개인 데이터 대신 가상 경험·회사·문항을 별도 테스트 DB에 만들어 실제 호출 두 건을 검증했다.

| 실제 호출 | 확인 결과 |
|---|---|
| STAR 생성 1회 | API 201. 설정한 모델에서 JSON 응답을 받아 일곱 분석 필드 검증·저장·조회 통과. 역량 태그 3개. 후속 사용자 수정 PATCH 200 및 재조회 확인 |
| 자소서 매칭 1회 | API 200. 본인 후보 경험 1건 추천. 추천 ID·duplicate 검증, 기존 초안 유지, 선택 경험 PATCH 저장 확인 |

샌드박스 내 첫 STAR 시도는 외부 연결에 실패해 502였고, 네트워크 접근을 승인받아 실행한 실제 STAR·매칭 검증은 각각 통과했다. 테스트 DB는 종료 후 폐기했으며 개발 DB에 가상 데이터를 저장하지 않았다. 실제 API 오류·시간 초과는 추가 비용이나 서비스 장애를 유발해 재현하지 않고 위 모의 테스트 결과로 구분했다.

이 결과는 설정한 모델의 인증 및 이번 JSON object 호출 성공을 확인한 것이다. 전체 허용 모델 목록·잔여 크레딧·계정별 호출 한도·GMS 사용 조건의 확인까지 완료한 것은 아니다. F03/F04 Vue 화면도 아직 연결되지 않았다.

```powershell
# 저장소 루트
.\.venv\Scripts\python.exe backend/manage.py test careers accounts experiences applications insights community.tests community.test_integration --noinput

# 기존 화면 흐름 + 실제 fixture + 모의 AI 브라우저 API 흐름
.\.venv\Scripts\python.exe backend/manage.py test careers.ui_checks.ExperienceRecommendationUITests careers.fixture_ui_checks.CollectedFixtureUITests.test_real_fixture_public_search_detail_recommendations_and_application insights.browser_checks.AIAPIThroughBrowserTests.test_browser_session_csrf_star_edits_matching_and_failure_preservation --settings=config.browser_test_settings --noinput
```

## 설정과 실행

저장소 루트의 로컬 `.env`에 입력한다. `.env`는 Git 제외 대상으로 확인했고 내용을 로그에 출력하지 않았다.

```dotenv
GMS_API_KEY=발급받은_실제_키
GMS_MODEL=계정에서_허용된_정확한_텍스트_모델명
GMS_TIMEOUT_SECONDS=25
```

모델 기본값은 추측해서 넣지 않았다. 두 값이 비면 분석·매칭 생성만 502 `ai_not_configured`를 반환한다. 기존 분석 조회·수정, 자소서 CRUD, 공고·게시판 기능은 외부 AI 없이 동작한다. 후속 실제 호출에서 설정한 모델의 JSON object 지원과 GMS OpenAI 호환 Chat Completions 경로 사용을 확인했다. 계정별 전체 모델 목록·사용 조건·크레딧·호출 한도는 별도 계정 확인이 남아 있다.

서버를 재시작해야 새 설정을 읽는다. 개발 DB를 직접 실행할 때는 먼저 추가 마이그레이션을 적용한다. 기존 서버 실행과 Vue 설정은 [첫 단위 안내](minji-day2-f08.md)를 따른다.

```powershell
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py runserver
# 다른 터미널
cd frontend
npm.cmd run dev -- --host 127.0.0.1
```

`http://127.0.0.1:5173/signup`에서 직접 계정을 만들고 로그인한 뒤 경험·지원을 등록한다. 자동 테스트 계정은 임시 DB에만 존재하며 실행 후 폐기한다. Vue의 STAR 생성·수정과 자소서 작성 화면은 아직 연결되지 않았다. 브라우저에서 실제 API를 직접 확인할 때는 로그인한 것과 같은 호스트의 `/api/v1/...`를 사용하고, 변경 요청에는 로그인 후 갱신된 CSRF 쿠키 값을 헤더로 보낸다.

| API 경로(접두사 `http://127.0.0.1:5173/api/v1`) | 요청 / 확인 |
|---|---|
| `/experiences/<경험ID>/analysis/` GET | 분석 전 404, 생성 후 본인 분석 200 |
| 같은 경로 POST | 본문 `{}`. 최초 201·재생성 200. 최초 생성은 실제 GMS로 확인했고 재생성 상태·실패 보존은 모의 테스트로 확인 |
| 같은 경로 PATCH | 예: `{"result":"직접 확인한 성과","competency_tags":["협업"]}` |
| `/applications/<지원ID>/essays/` GET/POST | 생성 예: `{"question":"협업 경험을 설명하세요","draft":"초안","experience_ids":[1]}`. 경험 ID는 본인 데이터에 맞춰 입력 |
| `/applications/<지원ID>/essays/<문항ID>/` GET/PATCH/DELETE | 문항·초안·사용 경험 조회/변경/삭제. `experience_ids:[]`는 연결 해제 |
| `/applications/<지원ID>/essay-matches/` POST | `{"essay_id":1}`. 최대 3건과 duplicate 반환. 초안 저장과 분리 |

코드의 정상·실패·보존 검증은 위 자동 테스트로 외부 비용 없이 재현할 수 있다. 실제 호출을 할 때는 사용자에게 표시된 모의 테스트 결과와 구분해 날짜·모델·상태 코드·검증 결과만 기록하고 키·개인 원문은 남기지 않는다.

실제 호출을 다시 확인하려면 아래 명령을 사용한다. 각 테스트는 GMS 요청 1회와 크레딧을 사용하므로 일반 회귀 검증에서는 실행하지 않는다. 실제 테스트는 가상 데이터만 보내며 완료 후 테스트 DB를 폐기한다.

```powershell
$env:CAREERZIP_RUN_LIVE_GMS='1'
.\.venv\Scripts\python.exe backend/manage.py test insights.live_checks.LiveGMSChecks.test_live_star_generation --noinput
.\.venv\Scripts\python.exe backend/manage.py test insights.live_checks.LiveGMSChecks.test_live_essay_matching --noinput
Remove-Item Env:CAREERZIP_RUN_LIVE_GMS
```

## 미완료와 담당 의존성

| 항목 | 현재 상태 |
|---|---|
| 실제 GMS 인증·모델·크레딧·한도 | 설정한 모델의 STAR·매칭 실제 호출 통과. 전체 허용 모델·잔여 크레딧·계정별 호출 한도·사용 조건은 미확인 |
| F03/F04 Vue 화면 | 김소정 WBS 3.2 의존. 경험 상세는 안내 문구, 자기소개서는 준비 중 화면. 화면 사용자 흐름은 미완료 |
| F08 필터 컨트롤·상태 표시 | 권현주 WBS 3.3 연계 항목, API만 구현·검증 |
| 4.1·4.2 전체 통합 | 실제 AI 기본 API 호출은 확인. STAR 재생성·오류 보존은 모의 검증이며 자소서 화면 흐름이 남아 전체 완료 아님 |
| F06 대시보드 | 필수 통합 검증 선행 조건이 충족되지 않아 보류 |
| 간트차트 | 기존 인쇄 서식 보존 문제로 원본 미수정. 1.2·2.2·2.3·4.2 행에 모의 오류 검증·실제 GMS 기본 호출 통과·계정 한도 및 화면 미완료를 구분해 기록해야 함 |
| Git | 사용자 순차 커밋 승인으로 fixture `34f37f6` 이후 AI API를 별도 로컬 커밋. Push·MR 생성·리뷰·병합은 별도 단계 |

제안 커밋 메시지: `feat: GMS STAR 분석과 자소서 경험 매칭 API 구현`

## WBS 1.2 완료

잡알리오 데이터 이용 조건을 확인했고, 설정한 GMS 모델로 STAR 분석과 경험 매칭의 실제 호출에 성공했다. 2026-12-21에 사용자가 GMS 계정 화면에서 총 크레딧 한도 **30,000**과 사용 크레딧 **7**을 확인했다. 계산한 잔여 크레딧은 **29,993**이다.

WBS 1.2의 한도 확인 기준은 계정의 총 크레딧 한도다. 이 기준으로 1.2를 완료 처리했다.
