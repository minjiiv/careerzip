# 13-pjt



## Career.zip 기획·설계 산출물

최신 필수 QA 결과는 [WBS 4.2 잡알리오·AI 오류 검증](docs/verification/minji-wbs42.md)에서 확인할 수 있습니다.

최근 김민지 작업: [F08 API 보완·검증 및 실행 안내](docs/verification/minji-day2-f08.md)(`d3e9496`) · [잡알리오 fixture 529건·빈 DB 검증](docs/verification/minji-day2-fixtures.md)(`34f37f6`) · [STAR·자소서 API 및 실제 GMS 검증](docs/verification/minji-day2-ai.md)(세 번째 단위, 사용자 승인으로 로컬 커밋). 모두 `minji-day2`의 로컬 작업이며 Push·MR 리뷰·병합은 미완료입니다. 아래 권현주 작업 기록은 당시의 검증 이력이며, 김민지 후속 구현 상태는 연결된 최신 문서를 기준으로 확인합니다.

| WBS | 산출물 |
|---|---|
| 1.1 | [요구사항·우선순위·Git 협업 규칙](docs/planning/requirements-git.md) |
| 1.3 | [Django 백엔드 구성](docs/backend/django-structure.md) · [ERD](docs/design/erd/README.md) · [REST API 명세](docs/backend/api-spec.md) |
| 1.4 | [Vue 프런트엔드 구성](docs/frontend/vue-structure.md) · [유스케이스](docs/design/usecase/README.md) · [화면 설계](docs/design/wireframes/README.md) |

## 백엔드 실행

저장소 루트에서 Python 3.11로 실행합니다.

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r backend/requirements.txt
./.venv/Scripts/python.exe backend/manage.py migrate
./.venv/Scripts/python.exe backend/manage.py runserver
```

필요한 경우 루트의 `.env.example`을 `.env`로 복사해 값을 설정합니다. 잡알리오·클린아이 수집의 인증키는 `DATA_GO_KR_API_KEY`입니다. `collect_jobs.py`의 수집본은 정규화된 JSON이며, 제출용 Django fixture는 로드 검증 후 준비합니다.

Vue는 개발 중 `/api`를 Django로 프록시합니다. `GET /api/v1/auth/csrf/`로 토큰을 받은 뒤 변경 요청에 `X-CSRFToken`을 보냅니다. 로그인 후에는 갱신된 CSRF 쿠키의 값을 사용합니다. 현재 API는 인증·프로필, 경험 CRUD·분류·텍스트 검색·역량 필터, 지원·전형 기록을 제공합니다. 역량 필터(`?competency=협업`)는 저장된 분석의 역량 태그와 정확히 일치하는 경험을 찾습니다. STAR 분석 생성 API는 아직 구현되지 않았습니다.

개발 모드에서는 `http://localhost:5173`, `http://127.0.0.1:5173`을 CSRF 허용 출처로 설정합니다. 다른 포트 또는 운영 출처는 서버 환경변수 `DJANGO_CSRF_TRUSTED_ORIGINS`에 쉼표로 구분해 지정합니다.

기존 수집본에서 잡알리오 공고 500건 이상을 검증하고 로컬 DB에 적재하려면 마이그레이션 후 아래 명령을 실행합니다.

```powershell
./.venv/Scripts/python.exe backend/manage.py import_job_postings data/job_postings_partial.json --source alio
```

공고 목록과 상세는 `/api/v1/job-postings/`에서 조회합니다. 목록은 `?search=검색어`를 지원합니다. 로그인한 사용자는 `/api/v1/job-posting-recommendations/`에서 접수 중인 공고 추천을 최대 5건 받을 수 있습니다. 현재 추천은 프로필의 희망 직무와 기술을 사용합니다.

### 잡알리오 공고 자동 갱신

루트 `.env`의 `DATA_GO_KR_API_KEY`에 [잡알리오 채용정보 API](https://www.data.go.kr/data/15125273/openapi.do) 이용 키를 설정합니다. 서버와 별도로 터미널을 열고 저장소 루트에서 실행합니다.

```powershell
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py sync_job_postings --watch
```

수집 프로세스가 오늘 수집한 기록을 확인하고, 오늘 수집 전이면 즉시 실행합니다. 이후 한국 시간 자정마다 하루 한 번 동기화합니다. API에 실패하면 기존 목록을 유지하며 5분 이내 재시도합니다. 공고 목록을 열어 둔 동안에는 1분 간격으로 갱신 결과를 확인합니다.

`sync_job_postings`를 옵션 없이 실행하면 한 번만 확인하고 종료합니다. 같은 날 수동으로 다시 수집할 때는 `sync_job_postings --force`를 사용합니다. PC가 꺼져 있거나 수집 프로세스가 종료된 동안에는 예약 수집이 멈추며, 다시 실행하면 해당 날짜의 수집을 확인합니다.

## 프런트엔드 실행

Node.js 20 이상에서 실행합니다. 백엔드(`runserver`, 8000번 포트)를 먼저 켜 둡니다.

```bash
cd frontend
npm install
npm run dev    # http://localhost:5173
```

개발 서버가 `/api`를 `http://127.0.0.1:8000`으로 프록시하므로 세션 쿠키와 CSRF가 그대로 동작합니다. 구성은 [Vue 프런트엔드 구성](docs/frontend/vue-structure.md)을 따릅니다. 현재 회원가입·로그인·프로필(F01), 경험 보관함 CRUD·검색·분류·역량 필터(F02), 지원 관리·전형 타임라인(F05), 채용공고 조회·검색·상세·추천(F08), 게시글·댓글(F09) 화면이 API와 연동되어 있습니다. STAR·자소서·대시보드·리포트·면접 화면에는 미구현 부분이 남아 있습니다.

## WBS 2.1 검증 및 확인 방법

2026-12-21, `feature/experience-competency-filter`에서 검증했습니다. Python 3.12.7·Django 5.2.19·Node 24.18.0·Chromium 156 환경이며, Python 3.11 실행은 이번에 검증하지 않았습니다.

| 검증 | 결과 |
|---|---|
| 회원·프로필, 경험·역량 필터, 지원·전형 API 테스트 17개 | 통과 |
| 빈 테스트 DB migration, Django check, migration 누락 검사 | 통과 |
| Vue 빌드, ESLint | 통과 |
| 실제 Chromium 사용자 흐름 1개 | 통과 |

API 테스트에서 CSRF·허용 출처·소유권, 200/201/204/400/403/404/405 응답, 역량 정확 일치·한글 검색·복합 필터·페이지네이션을 확인했습니다. 브라우저에서는 가입·로그인, 프로필 저장·새로고침, 경험 필터·URL 유지·CRUD, 지원·전형 CRUD와 새로고침, 타인 데이터 차단, 로그아웃 후 접근 차단을 확인했습니다.

자동 검증은 의존성 설치 후 루트에서 실행합니다. 아래 Python 명령은 가상환경을 활성화한 상태를 기준으로 합니다.

```powershell
python backend/manage.py test accounts experiences applications
python backend/manage.py check
python backend/manage.py makemigrations --check --dry-run
cd frontend
npm.cmd run build
npx.cmd eslint .
cd ..
```

브라우저 검증은 8000·5173 포트를 비워 두고 실행합니다. 임시 파일 DB와 Vite를 자동으로 생성·정리하며 로컬 개발 DB는 사용하지 않습니다. 동시 요청을 검증하므로 전용 DB 설정이 필요합니다.

```powershell
python -m pip install playwright
python -m playwright install chromium
python backend/manage.py test experiences.browser_checks --settings=config.browser_test_settings
```

직접 확인하려면 위 실행 방법으로 Django와 Vue를 켠 뒤 `http://localhost:5173/signup`에서 가입하고, `/profile`에서 프로필을 저장합니다. `/experiences`에서 경험 등록·검색·수정·삭제를, `/applications`와 지원 상세에서 지원·전형 등록·수정·삭제를 확인합니다. 로그아웃 후 개인 화면은 로그인으로 이동해야 합니다. 역량 필터에는 저장된 분석 태그가 필요합니다. 자동 브라우저 테스트는 합성 분석 데이터로 이 흐름을 검증하며 GMS를 호출하지 않습니다.

2.4 API·fixture, 3.3 화면 및 4.1·4.2의 권현주 담당 범위 연계 검증 결과는 아래에 정리했습니다. 팀 전체 통합 검증은 아직 완료하지 않았습니다. 김민지 담당 STAR 생성·자소서 매칭 API는 미구현이며, F08 API는 현재 `search` 검색과 프로필 직무·기술 기반 추천을 지원합니다. 명세의 필터·status 필드, 경험 역량 추천, 이용 허용 확인 및 제출용 공고 500건 fixture의 빈 DB 검증은 별도 확인이 필요합니다.

2.1 작업 브랜치는 `feature/experience-competency-filter`이며 사용자 승인으로 로컬 커밋 `909de04`를 만들었습니다. Push는 전체 담당 작업 종료 후 별도 승인으로 진행하고, MR 리뷰·병합도 대기 상태입니다. 간트차트 2.1은 진행 중으로 유지합니다.

## WBS 2.4 게시글·댓글 API 및 fixture

2026-12-21 / `feature/community-api`. 앞선 2.1 커밋을 기반으로 작업했습니다. 아래 구현과 검증은 로컬에서 통과했으며 사용자 승인으로 커밋 `092a8cc`를 만들었습니다. Push·MR 리뷰·병합은 대기 상태입니다. Vue 게시판 화면은 아래 3.3 단위에서 연결했습니다.

| 메서드 | API (`/api/v1` 기준) | 동작·권한 |
|---|---|---|
| GET / POST | `/posts/` | 공개 목록·검색 / 로그인 사용자 작성 |
| GET / PATCH / DELETE | `/posts/{id}/` | 공개 상세 / 작성자 수정 / 작성자·관리자 삭제 |
| GET / POST | `/posts/{id}/comments/` | 공개 댓글 목록 / 로그인 사용자 작성 |
| PATCH / DELETE | `/posts/{id}/comments/{comment_id}/` | 작성자 수정 / 작성자·관리자 삭제 |

목록은 기존과 동일한 페이지당 20건의 `{count,next,previous,results}` 구조입니다. 게시글은 최신순, 댓글은 작성순이며 같은 시각에는 ID로 정렬합니다. 게시글 제목·본문 검색은 `?q=검색어`, 페이지 이동은 `?page=2`를 사용합니다. 게시글은 `{title,category,body}`, 댓글은 `{body}`를 전송합니다. 분류는 ERD대로 필수 문자열(최대 50자)이며 `information`, `review`, `question`, `free` 등을 사용할 수 있습니다.

작성자 응답은 `{id,username}`만 공개합니다. 작성자·ID·작성 시각·댓글의 상위 게시글은 서버가 정하며 요청으로 바꿀 수 없습니다. 관리자는 다른 사람의 글·댓글을 삭제할 수 있지만 수정할 수 없습니다. 게시글 삭제 시 그 게시글의 댓글만 함께 삭제합니다. 세션 미인증·CSRF 실패·권한 부족은 각각 구분되는 code와 403을 반환하고, 없는 객체나 다른 게시글에 속한 댓글은 404입니다. 생성 201, 조회·수정 200, 삭제 204, 잘못된 입력 400, 미지원 메서드 405를 확인했습니다.

예시 fixture는 `backend/community/fixtures/community_sample.json`입니다. 예시 계정 2개·게시글 2개·댓글 3개를 포함하며, 모두 가상 데이터입니다. 예시 계정은 사용 가능한 비밀번호와 관리자 권한이 없습니다. 작성자 연결은 username 자연키를 사용합니다. 글·댓글은 100001~100003의 고정 ID를 사용하므로 같은 ID가 있는 DB에 로드하면 해당 레코드가 갱신됩니다. 기존 개발 데이터와 분리해 확인하려면 다음 임시 테스트 DB 검증을 사용합니다.

```powershell
python backend/manage.py test community.tests.CommunityFixtureTests
python backend/manage.py test accounts experiences applications community
python backend/manage.py check
python backend/manage.py makemigrations --check --dry-run
```

| 검증 | 결과 |
|---|---|
| 게시판·댓글 API·권한·CSRF·입력·페이지네이션·fixture 테스트 13개 | 통과 |
| 기존 회원·경험·지원 테스트 포함 총 30개 | 통과 |
| 빈 테스트 DB migration 및 fixture 로드·재로드 | 계정 2·글 2·댓글 3, 공개 조회·검색 통과 |
| Django check / migration 누락 검사 | 문제 없음 |
| 실제 Chromium API 흐름 1개 | 통과 |

Chromium 검증은 브라우저의 세션 쿠키·fetch로 예시 데이터 공개 조회, 로그인, 글·댓글 작성·수정, CSRF 없는 수정 거부, 타인 변경 거부, 관리자 수정 거부·삭제 허용, 잘못된 상위 게시글의 댓글 삭제 404, 로그아웃을 확인합니다. Vue 화면 검증과는 별개이며, 이 흐름에서 pageerror는 없었습니다. 앞선 브라우저 검증과 같은 Playwright·Chromium 설치 환경에서 실행합니다.

```powershell
python backend/manage.py test community.browser_checks --settings=config.browser_test_settings
```

직접 API를 확인하려면 비어 있는 개발 DB에 다음 명령으로 예시 데이터를 로드하고 서버를 실행합니다. 이 명령은 실행하는 개발 DB에 데이터를 저장합니다.

```powershell
python backend/manage.py migrate
python backend/manage.py loaddata community_sample
python backend/manage.py runserver 8000
```

- 목록: `http://127.0.0.1:8000/api/v1/posts/`
- 검색: `http://127.0.0.1:8000/api/v1/posts/?q=공공기관`
- 상세: `http://127.0.0.1:8000/api/v1/posts/100002/`
- 댓글 2건: `http://127.0.0.1:8000/api/v1/posts/100002/comments/`

조회는 비로그인으로 가능합니다. 쓰기·권한 흐름은 위 브라우저 테스트로 재현할 수 있습니다. GMS나 외부 공고 API 없이 이 단위의 검증을 실행할 수 있습니다. 간트차트 2.4는 MR 병합 전이므로 진행 중으로 유지하며 완료율을 별도로 산정하지 않았습니다.

## WBS 3.3 채용공고·게시판 화면 연동

2026-12-21 / `feature/jobs-community-ui`, 2.4 커밋 `092a8cc` 기반. 현재 제공되는 API와의 연동·로컬 검증을 마쳤으며 사용자 승인으로 커밋 `269cfe1`을 만들었습니다. Push·MR 리뷰·병합은 대기 상태입니다. 기존 API 계약·라우터·다른 담당자의 백엔드 코드는 변경하지 않았습니다. 홈은 기존 마감 임박 지원을 보존하고 추천 영역을 추가했습니다.

| 화면 | 주소 | 구현 동작 |
|---|---|---|
| 채용공고 목록 | `/jobs` | 공개 목록·검색·페이지 이동, 로그인 시 추천 최대 5개·점수·일치 직무·기술 |
| 채용공고 상세 | `/jobs/:id` | 공개 상세·접수 기간·원문 링크, 로그인 후 지원 정보 확인·지원 관리 등록 |
| 홈 | `/` | 로그인 시 맞춤 추천과 기존 마감 임박 지원 |
| 게시판 | `/community` | 공개 목록·제목/본문 검색·페이지 이동·글쓰기 진입 |
| 게시글 상세 | `/community/:id` | 공개 본문·댓글, 로그인 사용자 댓글 작성, 작성자 수정·삭제·관리자 삭제 |
| 글 작성·수정 | `/community/new`, `/community/:id/edit` | 서버 입력 오류 표시, 비로그인 로그인 이동, 타인 수정 화면 진입 차단 |

공고 화면의 검색어는 URL의 `q`와 동기화하고 기존 API에는 `search`로 보냅니다. 미구현된 서버 필터를 화면에 추가하지 않았으며 API에 없는 status를 표시하지 않습니다. 추천은 현재 프로필의 직무·기술에 근거하며 경험 역량은 아직 반영되지 않습니다. 프로필 입력이 없을 때는 설정 링크를, 입력은 있지만 추천 후보가 없을 때는 빈 결과를 보여 줍니다. 목록·검색·댓글 페이지는 URL 및 새로고침과 동기화하고, 없는 페이지는 첫 페이지로 복귀합니다.

댓글은 작성순으로 페이지를 표시합니다. 새 댓글은 마지막 페이지로 이동해 확인하고, 마지막 페이지의 마지막 댓글을 삭제하면 이전 페이지로 돌아갑니다. 삭제 전 확인 모달을 표시하고, 글 삭제 시 댓글도 함께 삭제됨을 안내합니다. 본문·댓글은 HTML로 실행하지 않고 텍스트로 표시하며, 공고 원문은 HTTP(S) 주소만 새 창으로 연결합니다. 네트워크 오류는 빈 결과와 구분해 재시도 버튼을 제공합니다.

검증은 실제 Django API·Vue·Chromium과 임시 파일 DB를 사용했습니다. 공고 23건(접수 중 21·마감 1·시작일 미상 1)과 게시글·댓글·프로필 데이터는 합성 데이터이며, 실제 공고 500건이나 외부 GMS 검증을 대신하지 않습니다.

| 검증 | 결과 |
|---|---|
| API 회귀 테스트 | 기존 30개 통과 |
| Vue 화면 Chromium 테스트 | 새 3개 통과 |
| 기존 2.1 브라우저 흐름·2.4 브라우저 API 흐름 포함 | 총 5개 함께 실행하여 통과 |
| Vue 빌드·ESLint·Django check·migration 누락 검사 | 통과 |

새 화면 테스트는 공개 조회·검색·페이지 이동·새로고침, 공고 원문·없는 ID·안전하지 않은 링크 제외, 비로그인 쓰기 접근, 목록·추천 네트워크 실패 후 재시도, 프로필 설정 후 추천, 홈 추천·공고에서 지원 등록, 게시글·댓글 CRUD·삭제 취소·페이지 경계, 타인 수정 화면 접근 차단, 관리자 삭제 버튼, HTML 문자열의 텍스트 표시를 확인했습니다. 브라우저 pageerror는 없었습니다.

```powershell
# 의존성은 위 실행 및 Playwright 설치 방법 참고. 8000·5173 포트를 비워 둡니다.
python backend/manage.py test community.ui_checks --settings=config.browser_test_settings
# 기존 흐름을 함께 검증하려면:
python backend/manage.py test experiences.browser_checks community.browser_checks community.ui_checks --settings=config.browser_test_settings
```

직접 확인은 Django를 8000번, Vue를 5173번 포트로 실행한 뒤 다음 순서로 진행합니다. 화면 주소의 기준은 `http://localhost:5173`입니다.

1. 공고 데이터는 위 `import_job_postings` 명령으로 개발 DB에 적재합니다. `/jobs`에서 검색·페이지 이동·새로고침·상세·원문 링크를 확인합니다.
2. `/signup` 또는 `/login`에서 로그인하고 `/profile`에 희망 직무·기술을 입력합니다. `/jobs`와 홈의 추천·근거를 확인합니다. 접수 중 공고가 없거나 일치 조건이 없으면 추천이 비는 것이 정상입니다.
3. 공고 상세의 ‘지원 관리에 추가’를 눌러 기업·직무·마감일을 확인하고 등록합니다. 이동한 지원 상세 화면을 확인합니다.
4. 예시 게시판 데이터가 필요하면 앞서 안내한 fixture를 로드합니다. `/community`에서 검색·글쓰기·상세·댓글을 확인합니다. 예시 계정은 로그인 불가이므로 직접 가입한 계정으로 글·댓글을 작성해 수정·삭제합니다.
5. 로그아웃 후 공개 열람은 유지되고 글쓰기·댓글 작성은 로그인을 안내하는지 확인합니다. 다른 작성자와 관리자 버튼·권한은 자동 테스트로도 재현할 수 있습니다.

남은 의존성은 F08 서버의 상태·지역·경력·직종 필터와 status 응답, 경험 역량 추천, 실제 공고 fixture·이용 허용 확인, F03·F04 GMS 구현·실패 검증입니다. 간트차트 3.3은 진행 중·완료율 미산정으로 기록합니다. 4.1·4.2 중 위 흐름은 검증했지만 다른 담당자의 전체 통합 작업을 완료로 표시하지 않습니다.

## WBS 4.1·4.2 권현주 담당 범위 연계 검증

2026-12-21 / `fix/hyeonju-integration-qa`, 3.3 커밋 `269cfe1` 기반. F01·F02·F05·F09 구현과 F08 화면의 기존 API 연동을 검증했습니다. 전체 팀의 4.1·4.2 완료를 의미하지 않으며, 이 단위의 수정 커밋은 사용자 확인 대기입니다.

추가 검사에서 재현해 수정한 오류는 다음과 같습니다.

- 로그아웃 요청이 실패해도 인증 스토어가 사용자를 지우고 헤더가 오류를 처리하지 않던 문제: 서버 응답 성공 후 상태를 지우고, 실패 시 세션·화면 상태를 유지하며 오류 안내와 재시도를 제공합니다. 중복 로그아웃 요청도 막습니다.
- 홈이 지원 목록 첫 20건만 확인해 오래전에 등록한 임박 지원을 빠뜨리던 문제: 모든 페이지를 조회한 뒤 마감일순 최대 5건을 표시합니다. 조회 실패를 ‘다가오는 마감 없음’과 구분하고 재시도할 수 있습니다.
- 한국 시간 자정 직후 홈·지원 목록이 UTC 날짜를 사용해 어제 마감을 아직 남은 것으로 처리하던 문제: 기존 날짜 유틸리티로 사용자 현지 날짜를 비교합니다. Asia/Seoul 00:30으로 브라우저 시계를 설정해 검증했습니다.

API 계약·모델·마이그레이션은 바꾸지 않았습니다. 변경 전 공통 인증 스토어·헤더·홈·지원 목록 수정 이유와 영향을 공유했습니다. 다른 팀원의 구현은 보존했습니다.

| 검증 항목 | 실제 결과 |
|---|---|
| 회원·프로필·경험·지원·전형·게시판 API와 연계 검사 | 총 35개 통과 |
| 기존 Chromium 흐름 및 추가 경계·실패 검사 | 총 8개 함께 실행하여 통과 |
| `/profile`, `/experiences`, `/applications`, `/jobs`, `/community` | 실제 브라우저에서 접근·동작 확인 |
| 200·201·204·400·403·404·405, 허용 메서드·CSRF·작성자·관리자 권한 | 통과 |
| 관리자에 의한 타인 개인 경험·지원·전형 접근 차단 | 통과, 공개 게시판 삭제 권한과 구분 |
| 프로필 → 공고 추천 → 공고 연결 지원 → 전형 결과, 경험·공개 글의 데이터 분리 | 세션·CSRF를 적용한 API 연계 흐름 통과 |
| 세션 쿠키가 사라진 뒤 쓰기 | 403 not_authenticated → 로그인 이동, 지원 레코드 생성 안 됨 |
| 공고 삭제 후 지원·전형 보존 | 공고 연결만 해제됨, 유효하지 않은 공고 ID 등록은 400 |
| F09 fixture | 빈 DB에 예시 계정 2·글 2·댓글 3 로드·재로드·공개 조회 통과 |
| 기존 공고 원본의 잡알리오 import | 빈 테스트 DB에 고유 565건 가져오기·공개 목록·상세 조회 통과 |
| Django check·migration 누락 검사·Vue 빌드·ESLint | 통과 |

공고 원본 JSON은 `(source, provider_id)` 기준 고유 1,191건(잡알리오 565·클린아이 626)입니다. 이 중 기존 import 명령의 잡알리오 565건 적재를 검증했습니다. **Django 제출용 fixture의 loaddata 검증이나 이용 허용 확인이 완료된 것은 아닙니다.** 브라우저 추천 검증은 접수 중·마감·날짜 미상 상태를 가진 합성 공고를 사용했습니다.

자동 재현은 가상환경과 프런트엔드·Playwright 의존성을 준비하고 8000·5173 포트를 비운 뒤 실행합니다. 데이터 검사는 임시 DB를 사용하며 개발 DB와 원본 파일을 수정하지 않습니다.

```powershell
python backend/manage.py test accounts experiences applications community
python backend/manage.py test experiences.browser_checks community.browser_checks community.ui_checks --settings=config.browser_test_settings
python backend/manage.py check
python backend/manage.py makemigrations --check --dry-run
cd frontend
npm.cmd run build
npx.cmd eslint .
```

직접 확인은 위 실행 방법으로 Django·Vue를 켠 뒤 `http://localhost:5173`에서 진행합니다. `/signup` → `/profile` → `/jobs`의 추천·상세 → 지원 관리 등록 → 지원 상세의 전형 기록, `/experiences`의 CRUD·필터, `/community`의 글·댓글 CRUD를 확인합니다. 로그아웃 후 공개 조회는 유지되고 개인 화면·쓰기는 로그인을 요구해야 합니다. 네트워크 실패·세션 소실·자정 경계는 위 자동 브라우저 검사로 재현할 수 있습니다.

| 다른 담당자·외부 의존 항목 | 현재 상태 |
|---|---|
| 김민지 F08 | 현재 search·목록·상세·직무/기술 추천은 연동·검증. 서버 필터·status 응답·경험 역량 추천은 미구현 |
| 김민지 공고 제출 자료 | 원본 565건 import 검증과 별개로 이용 허용 확인·제출용 Django fixture·빈 DB loaddata 검증 필요 |
| 김민지 F03·F04 | STAR 생성·자소서 매칭 API·GMS 외부 연동·실패 시 기존 데이터 보존 검증 미완료 |
| 김소정 전체 4.1 QA | 위 권현주 범위는 검증했지만 자소서 등 미구현 흐름을 포함한 전체 통합 완료 아님 |
| F06·F07·F10·F11 | 권장·심화 기능으로 이번 완료 범위에서 제외 |
| Git 협업 | 아래 로컬 커밋만 실행. 원격 동기화·push·MR 리뷰·병합·증빙은 미완료 |

| 작업 단위 | 브랜치 | 로컬 커밋 |
|---|---|---|
| 2.1 | `feature/experience-competency-filter` | `909de04` |
| 2.4 | `feature/community-api` | `092a8cc` |
| 3.3 | `feature/jobs-community-ui` | `269cfe1` |
| 4.1·4.2 담당 범위 QA·수정 | `fix/hyeonju-integration-qa` | 승인 대기 |

브랜치는 직전 담당 작업 커밋을 기반으로 이어집니다. Push는 전체 담당 작업 종료 후 사용자 별도 승인으로 진행합니다. 간트차트에는 3.3 로컬 커밋과 공동 QA 행의 권현주 검증 메모만 추가하고, 다른 담당자의 상태·진행률을 변경하거나 미완료 기능을 완료로 표시하지 않았습니다.

## Getting started

To make it easy for you to get started with GitLab, here's a list of recommended next steps.

Already a pro? Just edit this README.md and make it your own. Want to make it easy? [Use the template at the bottom](#editing-this-readme)!

## Add your files

* [Create](https://docs.gitlab.com/user/project/repository/web_editor/#create-a-file) or [upload](https://docs.gitlab.com/user/project/repository/web_editor/#upload-a-file) files
* [Add files using the command line](https://docs.gitlab.com/topics/git/add_files/#add-files-to-a-git-repository) or push an existing Git repository with the following command:

```
cd existing_repo
git remote add origin https://lab.ssafy.com/rlathwjd4744/12-pjt.git
git branch -M master
git push -uf origin master
```

## Integrate with your tools

* [Set up project integrations](https://lab.ssafy.com/rlathwjd4744/12-pjt/-/settings/integrations)

## Collaborate with your team

* [Invite team members and collaborators](https://docs.gitlab.com/user/project/members/)
* [Create a new merge request](https://docs.gitlab.com/user/project/merge_requests/creating_merge_requests/)
* [Automatically close issues from merge requests](https://docs.gitlab.com/user/project/issues/managing_issues/#closing-issues-automatically)
* [Enable merge request approvals](https://docs.gitlab.com/user/project/merge_requests/approvals/)
* [Set auto-merge](https://docs.gitlab.com/user/project/merge_requests/auto_merge/)

## Test and Deploy

Use the built-in continuous integration in GitLab.

* [Get started with GitLab CI/CD](https://docs.gitlab.com/ci/quick_start/)
* [Analyze your code for known vulnerabilities with Static Application Security Testing (SAST)](https://docs.gitlab.com/user/application_security/sast/)
* [Deploy to Kubernetes, Amazon EC2, or Amazon ECS using Auto Deploy](https://docs.gitlab.com/topics/autodevops/requirements/)
* [Use pull-based deployments for improved Kubernetes management](https://docs.gitlab.com/user/clusters/agent/)
* [Set up protected environments](https://docs.gitlab.com/ci/environments/protected_environments/)

***

# Editing this README

When you're ready to make this README your own, just edit this file and use the handy template below (or feel free to structure it however you want - this is just a starting point!). Thanks to [makeareadme.com](https://www.makeareadme.com/) for this template.

## Suggestions for a good README

Every project is different, so consider which of these sections apply to yours. The sections used in the template are suggestions for most open source projects. Also keep in mind that while a README can be too long and detailed, too long is better than too short. If you think your README is too long, consider utilizing another form of documentation rather than cutting out information.

## Name
Choose a self-explaining name for your project.

## Description
Let people know what your project can do specifically. Provide context and add a link to any reference visitors might be unfamiliar with. A list of Features or a Background subsection can also be added here. If there are alternatives to your project, this is a good place to list differentiating factors.

## Badges
On some READMEs, you may see small images that convey metadata, such as whether or not all the tests are passing for the project. You can use Shields to add some to your README. Many services also have instructions for adding a badge.

## Visuals
Depending on what you are making, it can be a good idea to include screenshots or even a video (you'll frequently see GIFs rather than actual videos). Tools like ttygif can help, but check out Asciinema for a more sophisticated method.

## Installation
Within a particular ecosystem, there may be a common way of installing things, such as using Yarn, NuGet, or Homebrew. However, consider the possibility that whoever is reading your README is a novice and would like more guidance. Listing specific steps helps remove ambiguity and gets people to using your project as quickly as possible. If it only runs in a specific context like a particular programming language version or operating system or has dependencies that have to be installed manually, also add a Requirements subsection.

## Usage
Use examples liberally, and show the expected output if you can. It's helpful to have inline the smallest example of usage that you can demonstrate, while providing links to more sophisticated examples if they are too long to reasonably include in the README.

## Support
Tell people where they can go to for help. It can be any combination of an issue tracker, a chat room, an email address, etc.

## Roadmap
If you have ideas for releases in the future, it is a good idea to list them in the README.

## Contributing
State if you are open to contributions and what your requirements are for accepting them.

For people who want to make changes to your project, it's helpful to have some documentation on how to get started. Perhaps there is a script that they should run or some environment variables that they need to set. Make these steps explicit. These instructions could also be useful to your future self.

You can also document commands to lint the code or run tests. These steps help to ensure high code quality and reduce the likelihood that the changes inadvertently break something. Having instructions for running tests is especially helpful if it requires external setup, such as starting a Selenium server for testing in a browser.

## Authors and acknowledgment
Show your appreciation to those who have contributed to the project.

## License
For open source projects, say how it is licensed.

## Project status
If you have run out of energy or time for your project, put a note at the top of the README saying that development has slowed down or stopped completely. Someone may choose to fork your project or volunteer to step in as a maintainer or owner, allowing your project to keep going. You can also make an explicit request for maintainers.
