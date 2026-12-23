# Career.zip · 13-pjt

경험을 기록하고, 자기소개서와 지원 준비에 다시 활용하는 취업 준비 서비스입니다. Vue와 Django를 연결하고, 잡알리오 공고와 GMS 기반 AI 기능을 제공합니다.

## 팀과 역할

부울경1반 8조 · 기획 2026-12-10 · 구현 12-11, 12-21~24 · 발표 예정 12-24

| 팀원   | 주 담당                                                                                                       |
| ------ | ------------------------------------------------------------------------------------------------------------- |
| 권현주 | 백엔드·데이터 설계, 회원·경험·지원·커뮤니티 API, 채용공고·게시판 화면 연동, README·산출물 정리          |
| 김민지 | 잡알리오 수집·fixture·추천, GMS STAR·경험 매칭, 데이터·AI 오류 QA, 대시보드·심화 기능, 발표 자료·리허설 |
| 김소정 | Vue·화면 설계, 회원·경험·지원·자소서 화면, 필수 흐름·권한 QA, UI 개선, AI 첨삭·일정 달력, 직무 성향 퀴즈, 최종 발표 |

요구사항 합의, 코드 리뷰, 통합 검증과 발표 준비는 공동 작업입니다. 실제 작업 이력은 [Git 협업 증빙](docs/submission/git-collaboration.md), 세부 일정은 [간트차트](부울경1반_8조_간트차트.xlsx)를 참고합니다.

## 목표와 구현 범위

경험·자기소개서·지원 기록이 흩어져 같은 경험을 반복 정리하는 문제를 줄이고자 했습니다. 개인 기록을 기반으로 준비할 일을 정리하되, AI가 만든 결과는 사용자가 확인하고 수정하도록 구성했습니다.

| 구분          | 기능                                                                                 | 화면                                     |
| ------------- | ------------------------------------------------------------------------------------ | ---------------------------------------- |
| F01 필수      | 가입·로그인·로그아웃, 프로필, 사용자별 데이터 분리                                 | `/signup`, `/login`, `/profile`    |
| F02 필수      | 경험 CRUD, 검색, 분류·역량 필터                                                     | `/experiences`, `/experiences/:id`   |
| F03 필수      | 경험의 STAR·역량·강점·보완점 생성, 직접 수정                                      | 경험 상세                                |
| F04 필수      | 문항별 경험 최대 3건 추천, 같은 회사 다른 문항 중복 표시, 초안·사용 경험 저장       | `/applications/:id/essays`             |
| F05 필수      | 기업별 지원과 전형 일정·결과 CRUD, 공고 상세에서 기존 지원 기록 조회·추가 등록 안내 | `/applications`, `/applications/:id` |
| F08 필수      | 공고 검색·상태·지역·경력·직종 필터, 상세·원문, 한국 기준 상태·D-day, 검색 조건·페이지 복귀, 접수 중 추천 최대 5건 | `/jobs`, `/jobs/:id` |
| F09 필수      | 게시글·댓글 공개 조회·권한별 CRUD, 분류 탭·검색, 댓글 수, 목록 조건 복원, 미저장 글 이탈 확인 | `/community`, `/community/:id`, `/community/new`, `/community/:id/edit` |
| F06 권장      | 지원 현황, 확정 결과 기준 단계별 합격률, 역량·경험 활용, 임박한 마감                | `/dashboard`                           |
| F07 심화      | 집계 수치 기반 준비 우선순위와 리포트 이력                                           | `/reports`                             |
| F10·F11 심화 | 본인 경험 기반 예상 질문 3개·꼬리질문·의도, 비공개 면접 복기                       | `/applications/:id/interview`          |
| 추가          | AI 자소서 첨삭·고친 문장 적용, 지원 마감·전형 일정 달력                            | 자소서·지원 목록                        |
| 추가          | 관심 공고 저장·해제, 관심 목록에서 지원 관리에 추가                                  | `/jobs?saved=1`                         |
| 추가          | 폴더 캐릭터, 목표·루틴·주간 회고                                                   | `/`, `/goals`                        |
| 추가          | 시작 화면: 캐릭터와 움직이는 기능 미리보기 카드, 서비스 흐름 기능 타일 6개          | `/start`                             |
| 추가          | 직무 성향 퀴즈 12문항, 결과 직종의 접수 중 공고 연결·희망 직무 저장, 홈 안내 말풍선 | `/aptitude`, `/`                     |
| 추가          | 자소서 초안 자동 임시 저장·복구, 홈 마감 임박 지원에서 자소서·지원 상세·달력 바로가기 | `/applications/:id/essays`, `/`      |
| 추가          | 목표·퀴즈 결과·자소서 임시 저장본 계정 저장, 인터넷 배포(Docker·Render·PostgreSQL) | https://careerzip.onrender.com |

목표·루틴·주간 회고·목표 기업과 캐릭터 성장 기록, 직무 성향 퀴즈 결과, 자소서 임시 저장본은 로그인한 계정에 서버 저장되어, 같은 서버에 다른 컴퓨터로 로그인해도 그대로 이어집니다. 서버에 목표 기록이 없거나 처음 가져온 예시만 있는 계정은 이전에 사용한 주소와 브라우저에서 로그인하면 브라우저에 남은 목표 기록을 자동으로 가져옵니다. 퀴즈 결과·자소서 임시 저장본은 브라우저에 빨리 보여 주기 위한 사본만 두고 로그아웃할 때 지우며, 로그인하지 않고 푼 퀴즈 결과만 그 브라우저에 남습니다. 배포 사이트는 https://careerzip.onrender.com 이며, 실제 모바일 기기·모든 브라우저 검증은 별도입니다.

공고 목록·상세의 상태와 D-day는 서버가 반환한 한국 기준일을 사용합니다. 접수 중 공고에만 D-day를 표시하며, 그 외에는 접수 예정·마감·상태 미상을 표시합니다. 이미 지원 관리에 등록한 공고는 본인의 최신 지원 기록으로 이동하거나 안내를 확인하고 별도 기록으로 추가 등록할 수 있습니다.

커뮤니티는 전체·취업 정보·후기·질문·자유 탭과 제목·본문 검색을 함께 사용하고, 카드에서 전체 댓글 수를 확인할 수 있습니다. 공고·게시글 상세에서 목록으로 돌아가면 검색·필터·페이지가 유지됩니다. 게시글 작성·수정 중에는 미저장 내용이 있을 때 이동 확인창을 표시하고, 새로고침·탭 닫기에는 브라우저의 이탈 확인 처리를 사용합니다. [세부 변경·확인 절차](docs/verification/hyunju-ui-improvements.md)를 참고합니다.

## 공식 요구사항과 구현·검증 대응

제공된 13회차 프로젝트 명세서의 자율 주제 안내에 따라 핵심 대상을 도서에서 채용공고로 적용했습니다. 아래 번호는 팀 내부 F01~F11과 구분되는 **공식 요구사항 번호**입니다.

| 공식 번호·PDF 쪽         | 구현 내용                                                          | 코드·문서 및 검증 증빙                                                                                                                                                                                                 | 현재 상태                           |
| ------------------------- | ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------- |
| F1301 추천 · 8~9쪽       | 본인 프로필·경험 역량으로 접수 중 공고 최대 5건과 점수·근거 제공 | [추천 코드](backend/careers/views.py), [API 테스트](backend/careers/tests.py), [실제 추천 화면](docs/evidence/wbs51/16-job-recommendations.png). 캡처 시 실제 API의 양의 점수·근거·최대 건수와 fixture 접수 날짜 확인    | 구현·검증                          |
| F1302 API 활용 · 10쪽    | 잡알리오 공고 수집·갱신, GMS 연동                                 | [수집 코드](backend/careers/sync.py), [동기화 테스트](backend/careers/test_sync.py), [기존 실제 연결 QA](docs/verification/minji-wbs42.md). 이번 화면 캡처의 수집 갱신과 생성형 AI는 모의 처리                             | 구현·검증, 실호출은 기존 기록 기준 |
| F1303 커뮤니티 · 10~11쪽 | 취업 정보 게시글·댓글과 권한별 수정·삭제, 분류·검색·댓글 수·미저장 글 보호 | [API·권한·fixture 테스트](backend/community/tests.py), [후속 UI 검증](docs/verification/hyunju-ui-improvements.md), [기존 게시판 화면](docs/evidence/wbs51/10-community.png), [제출 fixture](backend/community/fixtures/community_sample.json) | 구현·검증 |
| F1304 RESTful · 8쪽      | 리소스·상하위 관계별 URL, HTTP 메서드·응답 코드·소유권 처리     | [API 명세](docs/backend/api-spec.md), [라우터](backend/config/urls.py), [연계·메서드 테스트](backend/community/test_integration.py), [기존 상태 코드 QA](docs/verification/sojeong-qa.md)                                  | 구현·검증                          |
| NF1301 Git · 6~7쪽       | 브랜치·커밋 규칙, 작업별 브랜치 용도와 초기 원칙 점검             | [협업 규칙](docs/planning/requirements-git.md), [실제 이력·점검](docs/submission/git-collaboration.md). 현재 캡처는 로컬 Git 로그이며 GitLab 웹 캡처가 아님                                                              | 문서 정리, 최종 GitLab 캡처 보류    |
| NF1302 API 키 · 7쪽      | Django dotenv와 서버 환경변수, 비밀 파일 Git 제외                  | [설정](backend/config/settings.py), [.gitignore](.gitignore), [.env.example](.env.example). 추적 대상에 실제 `.env`가 없고 키를 Vue로 전달하지 않는 구성 확인                                                            | 설정·추적 대상 점검                |
| NF1303 데이터 · 7~8쪽    | 실제 잡알리오 공고 529건을 로드 가능한 fixture로 제공              | [fixture](backend/careers/fixtures/job_postings_alio.json), [출처·이용 범위](data/README.md), [빈 DB·고유 건수·재현성 테스트](backend/careers/test_fixtures.py), [상세 실행 로그](docs/evidence/wbs51/fixture-check.txt) | 구현·검증                          |
| NF1304 페이지 · 10~11쪽  | 프로필·경험·지원·공고·커뮤니티 등 5개 이상의 실제 URL·페이지  | [화면 라우터](frontend/src/router/index.js), [실행 화면 목록](docs/submission/wbs51-checklist.md#화면-증빙), [격리 DB 화면 검증 스크립트](docs/tools/capture_wbs51.py)                                                     | 구현·접근 검증                     |

F1305 서비스 배포(선택)는 **https://careerzip.onrender.com** 에 배포했습니다(2026-12-23, Render 무료 플랜). 절차는 [인터넷에 배포하기](#인터넷에-배포하기)에 있습니다. 아래 localhost 주소는 각자 컴퓨터에서 켜는 개발용입니다. 이번 문서 정리의 실행 기록은 Python 3.12.7입니다. 2026-12-23 GitLab에서 새로 받은 저장소(`d480b68`)에서 Python 3.11.9로 설치·migrate·fixture 로드·시연 계정 생성·백엔드 테스트 107개 통과를 따로 확인했습니다.

## 실행

Python 3.11 이상을 사용하고 Node.js는 24.x를 권장합니다. 실행을 확인한 버전은 Python 3.12.7과 Node.js 24.18.0입니다.

### 새 컴퓨터에서 지금 화면 그대로 켜기

Git, Python 3.11 이상, Node.js 24.x가 있으면 아래 순서를 PowerShell에서 그대로 따라 합니다. 공고 529건, 커뮤니티 예시 글, 시연 계정 기록이 들어간 지금 화면이 나옵니다. 2026-12-23 GitLab에서 새로 받은 저장소(`d480b68`)에서 Python 3.11.9·Node.js 24.18.0으로 이 순서대로 실행해 확인했습니다.

**1. 코드 받기와 설치 · 터미널 1**

```powershell
git clone https://lab.ssafy.com/rlathwjd4744/13-pjt.git
cd 13-pjt
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt
Copy-Item .env.example .env  # AI 기능을 쓰려면 .env에 GMS_API_KEY와 GMS_MODEL을 입력
```

**2. DB 만들기와 데이터 넣기 · 처음 한 번**

```powershell
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py loaddata backend/careers/fixtures/job_postings_alio.json backend/community/fixtures/community_sample.json
.\.venv\Scripts\python.exe backend/manage.py seed_demo
```

**3. 서버 켜기**

```powershell
# 터미널 1 · Django
.\.venv\Scripts\python.exe backend/manage.py runserver 127.0.0.1:8000

# 터미널 2 · Vue (13-pjt 폴더에서)
cd frontend
npm.cmd ci
npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

**4. 접속** · [http://127.0.0.1:5173](http://127.0.0.1:5173)에서 아이디 `demo`, 비밀번호 `careerzip2026!`로 로그인합니다. 홈에 마감 임박 지원·경험 폴더 4개·직무 성향 퀴즈 말풍선이 보이고, 경험 보관함 4건, 지원 관리 3건(목록·달력), 채용공고 529건, 대시보드 현황이 나옵니다.

컴퓨터마다 달라질 수 있는 부분입니다.

- **기록이 남는 범위:** 목표·성장 캐릭터, 직무 성향 퀴즈 결과, 자소서 임시 저장본은 계정에 저장되지만, 그 계정이 들어 있는 **DB가 컴퓨터마다 따로**입니다. 새 컴퓨터에서 이 순서로 켜면 새 DB라 처음 상태로 보입니다. 모든 컴퓨터에서 같은 기록을 보려면 [인터넷에 배포하기](#인터넷에-배포하기)로 서버 하나를 함께 씁니다.
- **AI 기능:** STAR·경험 추천·첨삭·리포트·면접 질문은 `.env`에 `GMS_API_KEY`와 `GMS_MODEL`이 **둘 다** 있어야 동작합니다. 없으면 AI 미설정 안내가 뜨고, 나머지 화면은 그대로 사용할 수 있습니다. `.env`를 고친 뒤에는 Django를 다시 켭니다.
- **맞춤 추천 공고:** 오늘 날짜에 접수 중인 fixture 공고에서 고릅니다. 시연 계정의 희망 직무 `백엔드 개발자`는 fixture 직종과 맞지 않아 처음에는 추천이 비어 있습니다. 퀴즈 결과에서 `연구` 같은 직종을 희망 직무로 저장하면 추천이 나옵니다(2026-12-23 기준 `연구` 5건).
- **공고 날짜:** fixture는 수집 당시 스냅샷이라 날짜가 지날수록 접수 중 공고가 줄어듭니다(2026-12-23 182건, 12-24 156건). 최신 공고가 필요하면 `.env`에 `DATA_GO_KR_API_KEY`를 넣고 터미널을 하나 더 열어 `.\.venv\Scripts\python.exe backend/manage.py sync_job_postings --watch`를 켜 둡니다. 매일 자정(한국 시간)에 새로 맞춥니다.
- **이미 쓰던 폴더:** `git pull`로 코드를 받은 뒤에는 `migrate`를 다시 실행합니다(예: 관심 공고 `0004_job_bookmarks`). `loaddata`는 빈 DB에서만 실행하고, `seed_demo`는 언제든 다시 실행해 `demo` 계정만 처음 상태로 되돌릴 수 있습니다.

### 매번 켤 때

Windows에서 `13-pjt` 폴더를 열고 터미널을 두 개 사용합니다. 사용 중인 셸에 맞는 명령을 실행합니다.

#### PowerShell

**터미널 1 · Django 백엔드**

```powershell
# 처음 설치할 때
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements.txt

# 백엔드를 켤 때
.\.venv\Scripts\python.exe backend/manage.py migrate
.\.venv\Scripts\python.exe backend/manage.py runserver 127.0.0.1:8000
```

**터미널 2 · Vue 프론트엔드**

```powershell
cd frontend
npm.cmd ci  # 처음 설치할 때 또는 package-lock.json이 바뀌었을 때
npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

#### Git Bash

**터미널 1 · Django 백엔드**

```bash
# 처음 설치할 때
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r backend/requirements.txt

# 백엔드를 켤 때
./.venv/Scripts/python.exe backend/manage.py migrate
./.venv/Scripts/python.exe backend/manage.py runserver 127.0.0.1:8000
```

**터미널 2 · Vue 프론트엔드**

```bash
cd frontend
npm ci  # 처음 설치할 때 또는 package-lock.json이 바뀌었을 때
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

두 터미널을 켜 둔 채 브라우저에서 [http://127.0.0.1:5173](http://127.0.0.1:5173)에 접속합니다. Vite가 `/api` 요청을 Django 8000번 포트로 전달합니다. 화면은 열리지만 로그인에서 서버 연결 오류가 뜨면 터미널 1에서 Django가 `127.0.0.1:8000`에 떠 있는지 확인합니다. Git Bash에서 Python 경로에 `command not found`가 뜨면 `13-pjt` 폴더에서 슬래시(`/`)가 들어간 위 경로를 사용했는지 확인합니다.

가입 후 프로필 → 경험 → 공고 → 지원 → 자소서 순으로 사용할 수 있습니다. 기록이 채워진 화면을 바로 보려면 아래 [발표 시연 계정](#발표-시연-계정)을 사용합니다.

### 환경변수

`.env.example`을 루트 `.env`로 복사하고 필요한 값을 입력합니다. `.env`는 Git에서 제외하며 키를 Vue에 넣지 않습니다.

| 변수                           | 용도                                                        |
| ------------------------------ | ----------------------------------------------------------- |
| `GMS_API_KEY`, `GMS_MODEL` | GMS 계정 키와 사용 가능한 정확한 모델명. AI 기능에 필요     |
| `GMS_TIMEOUT_SECONDS`        | AI 응답 제한시간, 기본 25초·허용 1~25초                    |
| `DATA_GO_KR_API_KEY`         | 잡알리오 실시간 수집·페이지 갱신에 필요                    |
| `DJANGO_SECRET_KEY`          | Django 서버 키. 운영 시 필수                                |
| `DJANGO_DEBUG`               | 로컬 기본 true. 운영은 false와 별도 호스트·HTTPS 설정 필요 |
| `DATABASE_URL`               | 배포용 DB 주소(예: PostgreSQL). 없으면 `backend/db.sqlite3` |
| `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` | 배포 주소. Render는 `RENDER_EXTERNAL_HOSTNAME`으로 자동 추가 |
| `DJANGO_FRONTEND_DIST`       | 빌드한 Vue 폴더. 배포 이미지에서 자동 설정 |

AI 키 없이 회원·기록 CRUD·fixture 조회·규칙 기반 공고 추천을 사용할 수 있습니다. AI 미설정은 안내 오류를 반환합니다. 수집 키가 없거나 갱신에 실패하면 기존 DB 공고 목록을 표시합니다.

### 제출용 데이터 로드

**처음 만든 빈 DB에서만** 아래 명령을 실행합니다. 기존 개발 DB를 보존하려면 대신 아래 자동 테스트를 사용하세요.

```powershell
.\.venv\Scripts\python.exe backend/manage.py loaddata backend/careers/fixtures/job_postings_alio.json backend/community/fixtures/community_sample.json
```

잡알리오 공고 **529건**, 예시 글 **2건**·댓글 **3건**을 제공합니다. 커뮤니티 예시 계정에는 사용 가능한 비밀번호가 없으므로 `/signup`에서 새 계정을 만듭니다. 공고 fixture는 수집 당시 스냅샷이며 저장 날짜가 지나면 접수 중 추천이 줄거나 비어 있을 수 있습니다. 실제 공고 날짜를 시연용으로 바꾸지 않습니다.

출처, 이용 범위, 원천 565 ID에서 529건을 선택한 보수적 중복 기준, 재생성·검증 방법은 [데이터 문서](data/README.md)와 [검증 보고서](data/job_fixture_report.json)에 있습니다. 원본 수집본 `data/job_postings_partial.json`은 Django fixture 형식이 아닙니다.

### 발표 시연 계정

어느 컴퓨터에서나 같은 계정으로 시연할 수 있도록 migrate 후 아래 명령을 실행합니다. 기존 DB에서도 실행할 수 있습니다.

```powershell
.\.venv\Scripts\python.exe backend/manage.py seed_demo
```

아이디 `demo` / 비밀번호 `careerzip2026!`로 로그인합니다. 프로필, 경험 4건(STAR 분석 2건), 지원 3건(전형 기록·자소서·면접 복기 포함)이 만들어지며, 날짜는 실행한 날 기준입니다. 모든 기록은 `[시연]`이 붙은 **가상 데이터**이고 공고 데이터는 바꾸지 않습니다. 다시 실행하면 `demo` 계정의 기록만 지우고 처음 상태로 되돌리므로 리허설 후 초기화에도 사용합니다.

### 인터넷에 배포하기

**현재 배포 주소: https://careerzip.onrender.com** (시연 계정 `demo` 포함, 공고는 매일 자정 자동 갱신)

배포하면 인터넷 주소 하나에서 화면·API·DB를 함께 씁니다. 어느 컴퓨터에서 접속해도 같은 계정과 기록(경험·지원·자소서·목표·퀴즈 결과·자소서 임시 저장본)이 그대로 보입니다.

| 파일 | 하는 일 |
| ---- | ------- |
| `Dockerfile` | Vue를 빌드하고, Django(gunicorn)가 화면과 `/api`를 같은 주소에서 제공 |
| `backend/start.sh` | 켜질 때 migrate, 빈 DB에만 공고·예시 글 로드, 시연 계정이 없을 때만 생성, 공공데이터 키가 있으면 매일 공고 갱신 |
| `render.yaml` | Render 무료 웹 서버 1개와 PostgreSQL 1개 설정 |
| `backend/requirements-deploy.txt` | 배포 서버에만 필요한 gunicorn·WhiteNoise·PostgreSQL 패키지 |

**Render로 배포하는 순서**

1. Render는 GitHub·GitLab.com·Bitbucket 저장소를 연결합니다. `lab.ssafy.com` 저장소는 바로 연결되지 않으므로 GitHub에 **비공개 저장소**를 만들고 코드를 올립니다. `.env`와 DB 파일은 Git에서 제외되어 올라가지 않습니다.
   ```powershell
   git remote add github https://github.com/<내 아이디>/careerzip.git
   git push github master
   ```
2. [render.com](https://render.com)에 가입하고 **New → Blueprint**에서 그 저장소를 고릅니다. `render.yaml`대로 웹 서버와 DB가 만들어집니다.
3. 입력 칸에 `GMS_API_KEY`, `GMS_MODEL`, `DATA_GO_KR_API_KEY`를 넣습니다. 비워 두면 AI와 공고 자동 갱신만 꺼집니다. `DJANGO_SECRET_KEY`는 자동으로 만들어집니다.
4. 배포가 끝나면 `https://careerzip-….onrender.com` 주소가 나옵니다. `demo` / `careerzip2026!`로 로그인합니다.

**알아 둘 점** (2026-12 Render 안내 기준)

- 무료 웹 서버는 15분 동안 접속이 없으면 잠들고, 다음 접속 때 깨어나는 데 1분쯤 걸립니다. 발표 직전에 한 번 열어 둡니다.
- 무료 PostgreSQL은 만든 날부터 **30일 뒤 만료**되고, 14일 안에 유료로 바꾸지 않으면 데이터가 삭제됩니다. 백업도 없습니다. 계속 쓰려면 유료 플랜으로 바꿉니다.
- 서버가 다시 켜져도 기록은 지워지지 않습니다. 시연 계정을 처음 상태로 되돌리려면 Render의 Environment에 `RESET_DEMO_ON_START=true`를 넣고 다시 배포한 뒤, **그 값을 바로 지웁니다**(남겨 두면 켜질 때마다 초기화됩니다). 무료 서버는 Shell을 쓸 수 없어서 이렇게 합니다.
- 다른 Docker 배포 서비스에서도 같은 `Dockerfile`을 씁니다. 이때는 `DATABASE_URL`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`(주소), `DJANGO_CSRF_TRUSTED_ORIGINS`(`https://주소`)를 직접 넣습니다.

## 구조와 설계

```text
backend/
  accounts/       회원·프로필
  experiences/    경험·STAR
  applications/   지원·전형·자소서·면접
  careers/        공고·추천·수집·fixture
  community/      게시글·댓글
  insights/       GMS 공통 클라이언트·대시보드·전략 리포트
frontend/src/     Vue Router·Pinia·API·화면·공통 컴포넌트
data/             수집 스냅샷·fixture 검증 보고서
docs/             기획·설계·검증·제출 증빙
```

- [ERD와 관계·삭제 규칙](docs/design/erd/README.md) · [DBML](docs/design/erd/erd.dbml)
- [REST API 명세](docs/backend/api-spec.md) · [Django 구성](docs/backend/django-structure.md)
- [요구사항·협업 규칙](docs/planning/requirements-git.md) · [Use Case](docs/design/usecase/README.md)
- [화면 설계](docs/design/wireframes/README.md) · [Vue 구성](docs/frontend/vue-structure.md)
- [기획서](부울경1반_8조_Career.zip.docx)

ERD는 경험 → STAR 1:0..1, 지원 → 전형·자소서 1:N, 자소서 ↔ 경험 M:N을 중심으로 구성합니다. 공고 삭제는 지원의 연결만 해제하고, 지원 삭제는 하위 기록을 함께 정리합니다. 개인 API는 소유권을 검사하며 관리자도 다른 사용자의 개인 기록에 접근하지 못합니다.

## 공고 추천 알고리즘

공고 추천은 GMS를 호출하지 않는 **규칙 기반 점수**입니다.

1. 한국 날짜 기준 접수 중이며 수집에서 비활성 처리되지 않은 공고만 후보로 삼습니다. 날짜 누락·역전 공고는 접수 중으로 간주하지 않습니다.
2. 희망 직무가 공고 제목 또는 직종에 포함되면 직무 점수 60점을 줍니다.
3. 프로필 기술과 본인 STAR 역량을 합쳐 공백·대소문자를 정규화하고 중복을 제거합니다. 공고 키워드와 일치한 고유 기술·역량 수를 본인 전체 고유 기술·역량 수로 나눠 40점을 배분합니다.
4. 직무·기술 입력 중 존재하는 항목의 가중치만 분모로 사용해 100점으로 환산합니다. 예: 직무 일치, 기술·역량 4개 중 2개 일치이면 `(60 + 40 × 2/4) / 100 × 100 = 80점`입니다.
5. 양의 점수를 점수 내림차순 → 마감일 → 공고 ID 순으로 정렬해 최대 5건을 반환하고 일치 근거를 표시합니다.

직무 성향 퀴즈 결과 화면에서 직종을 희망 직무로 저장하면, 2번의 직무 점수가 그 직종 기준으로 계산됩니다. 퀴즈는 홀랜드 직업흥미 6유형을 참고한 12문항 자가 진단이며 정식 검사가 아닙니다. 유형별 직종은 공고 fixture의 직종 이름과 같게 정했습니다([문항·유형 정의](frontend/src/utils/aptitude.js)).

점수는 합격 확률이 아닙니다. 자유 문장의 의미 유사도를 계산하는 방식이 아니므로 저장 키워드와 입력 품질에 영향을 받습니다. [구현 코드](backend/careers/views.py)를 참고합니다.

## AI 활용과 데이터 보존

| 기능             | 입력과 처리                                                                               |
| ---------------- | ----------------------------------------------------------------------------------------- |
| STAR             | 본인 경험 원문·역할·성과를 구조화하고 JSON 필드·자료형 검사 후 저장                    |
| 자소서 경험 매칭 | 본인 경험을 키워드·역량으로 우선 정렬해 최대 20건 전달, 최대 3건의 실제 후보 ID만 허용   |
| 첨삭             | 저장 문항과 현재 초안을 검토. 초안에 있는 문장의 수정 예시만 남기고 사용자가 적용·저장   |
| 전략 리포트      | 서버가 계산한 집계와 가능한 행동 중 우선순위 3개를 선택. 수치·근거 문장은 서버에서 구성  |
| 예상 면접 질문   | 지원 직무와 선택 경험 일부로 질문·꼬리질문·의도 3개 생성. 실제 기출문제로 단정하지 않음 |

외부 오류·시간 초과·잘못된 JSON일 때 기존 저장 STAR·초안·연결·이력을 보존합니다. AI 지시에는 없는 성과·수치를 만들지 않도록 명시하며, ID·소유권·결과 구조는 서버가 검증합니다. AI 내용의 사실성과 품질을 보장한다는 의미는 아닙니다.

실제 GMS(`gpt-5.6-sol`)로 STAR 프롬프트를 규칙 없는 기본 프롬프트와 비교했을 때, 성과 정보가 없는 경험에 "확인 필요"를 남긴 비율이 기본 0/9, Career.zip 9/9였습니다. 형식 통과(18/18)와 프롬프트 주입 방어(0/3)는 두 프롬프트가 같았습니다. 예시 6개의 작은 실험이며 방법·한계·재현 스크립트는 [프롬프트 비교 실험](docs/verification/prompt-comparison.md)에 있습니다.

AI를 개발 보조에도 사용했습니다. 요구사항 정리, 코드·테스트 작성, 오류 분석과 문서화를 지원받았고, 결과는 실행·회귀 테스트로 확인했습니다. 팀원별 작업 프롬프트 캡처는 [프롬프트 폴더](프롬프트/)에 있습니다.

## 실행 화면

아래는 실제 Vue·Django를 임시 DB에서 실행한 화면입니다. 공고는 제출용 529건 fixture이고, 개인 기록은 교육용 합성 데이터입니다. 화면의 AI 결과는 저장한 예시·모의 결과이며 실제 GMS 응답 캡처로 제시하지 않습니다.

![로그인 전 시작 화면. 왼쪽에 소개와 '나의 커리어 키우기' 버튼, 오른쪽에 폴더 캐릭터와 기능 미리보기 카드, 아래에 기능 타일 6개](docs/evidence/wbs51/01-start.png)

시작 화면의 미리보기 카드(STAR 분석, D-3 마감, 추천 경험, 성장 단계)는 기능을 소개하는 장식이며 실제 사용자 데이터가 아닙니다.

| 화면                                                                                   | 화면                                                     |
| -------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| ![로그인 후 맞춤 채용공고와 추천 근거](docs/evidence/wbs51/16-job-recommendations.png) | ![채용공고 목록](docs/evidence/wbs51/02-jobs-public.png) |
| ![채용공고 필터](docs/evidence/wbs51/03-job-filters.png)                               | ![경험 STAR](docs/evidence/wbs51/06-star.png)            |
| ![자소서](docs/evidence/wbs51/15-essay-ai.png)                                         | ![지원 일정 달력](docs/evidence/wbs51/08-calendar.png)   |
| ![대시보드](docs/evidence/wbs51/11-dashboard.png)                                      | ![면접 준비·복기](docs/evidence/wbs51/13-interview.png) |

프로필·경험 목록·공고·커뮤니티·리포트 등 전체 캡처와 재현 방법은 [5.1 점검 기록](docs/submission/wbs51-checklist.md)에 있습니다.

맞춤 공고 화면은 합성 계정이 실제 제출 fixture에서 현재 접수 중인 공고의 직종을 희망 직무로 설정한 결과입니다. **공고 추천 응답과 점수 계산은 모의 처리하지 않았으며**, 실제 Django 추천 API로 조회했습니다. 화면에 표시된 점수·직무 근거와 최대 5건, 해당 공고의 접수 날짜를 확인했습니다. 생성형 AI의 자소서 경험 추천과는 다른 기능입니다.

## 검증

2026-12-23 발표 전 최종 점검(`docs/final-evidence`, master `620c4cb` 기준)에서 **백엔드 자동 테스트 119개**와 **브라우저 테스트 9개 모듈 70개 실행이 모두 통과**했습니다. 70개 중 커뮤니티 기본 흐름 8개는 공고·AI·대시보드 테스트 클래스가 물려받아 여섯 클래스에서 반복 실행되므로, 서로 다른 시나리오는 30개입니다. 처음 전체 실행에서는 화면 문구·주소가 바뀐 뒤 갱신되지 않은 테스트와 상속 구조 때문에 21개가 실패했고, 화면 코드는 그대로 두고 테스트 3개 파일만 고친 뒤 다시 통과했습니다. 실제 GMS를 부르는 `insights.live_checks`는 실행하지 않았습니다. [실행 기록](docs/verification/sojeong-qa.md#추가-확인-전체-브라우저-테스트-재실행-2026-12-23)을 참고합니다.

2026-12-23 최종 master(`8f467dd`, 민지 님 목표 계정 저장 + 계정 저장·배포 MR 병합)에서 **백엔드 자동 테스트 119개** 통과, migration 누락 검사, ESLint·프로덕션 빌드 통과를 확인했습니다. 직무 성향 퀴즈 5개, 자소서 임시 저장 2개, 로그아웃 재시도 1개 브라우저 검증도 다시 통과했습니다. 배포 사이트 https://careerzip.onrender.com 에서 `demo` 계정 로그인, 홈·경험(4건)·지원(3건)·채용공고 화면, 공고 자동 갱신(전체 820건, 접수 중 467건)을 확인했습니다. 이때 발표 자료에 적었던 브라우저 테스트 수 74건은 실행 결과가 아니라 과거 집계를 더한 값이어서, 위 전체 재실행 결과(70개 통과)로 바꿨습니다.

2026-12-23 계정 저장·배포 준비 작업(`feature/server-storage`)에서 **백엔드 자동 테스트**(기록 저장 API 6개·시연 계정 3개 추가) 통과, migration 누락 검사, ESLint·프로덕션 빌드 통과를 확인했습니다. 브라우저 검증으로 직무 성향 퀴즈 5개(한 브라우저에서 만든 목표·퀴즈 결과·자소서 임시 저장본이 **새 브라우저에서 같은 계정으로 로그인하면 그대로 보이는지**, 로그아웃 때 브라우저 사본이 지워지는지 포함)와 자소서 임시 저장 2개가 통과했습니다. 배포 설정(`DJANGO_DEBUG=false`, `DATABASE_URL`, 빌드 화면 제공)으로 임시 DB에서 켜서 화면 주소 새로고침·로그인·CSRF·두 브라우저 간 기록 공유와, `start.sh`를 두 번 실행해도 공고·시연 계정 기록이 중복되거나 초기화되지 않는지 확인했습니다. 이후 Render에서 Docker 이미지 빌드와 배포까지 마쳤습니다.

2026-12-23 GitLab에서 새로 받은 저장소(`d480b68`, master `9eab371` + 시연 계정 명령)에서 **백엔드 자동 테스트 107개** 통과, Django check·migration 누락 검사, 프런트엔드 `npm ci`·ESLint·프로덕션 빌드 통과를 확인했습니다. 같은 DB에서 `seed_demo`를 두 번 실행해 초기화가 반복되는지, `demo` 계정으로 홈·경험·지원·공고·대시보드 화면이 열리는지도 확인했습니다.

2026-12-22 권현주 UI 개선 이전 검증에서 **백엔드 자동 테스트 104개** 통과, Django check와 migration 누락 검사 통과를 확인했습니다. 과거 82개 테스트 결과와 구분합니다.

이후 이번 UI 개선에서는 **관련 API 테스트 31개와 브라우저 테스트 8개**가 통과했습니다. 공고 상태·기준일·본인 지원 연결, 커뮤니티 분류·댓글 집계, 목록 조건 복원과 미저장 글 보호를 확인했으며 변경한 Vue·JS 파일의 ESLint 검사와 프로덕션 빌드도 통과했습니다. 31개는 관련 API 테스트 실행 수로, 기존 104개에 합산하는 별도 테스트 수가 아닙니다. [실행 범위·결과](docs/verification/hyunju-ui-improvements.md)를 참고합니다.

```powershell
# 루트가 아닌 backend에서 실행해야 전체 테스트가 발견됩니다.
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
Push-Location backend
..\.venv\Scripts\python.exe manage.py test --noinput
Pop-Location
.\.venv\Scripts\python.exe backend/manage.py check
.\.venv\Scripts\python.exe backend/manage.py makemigrations --check --dry-run

# 이번 UI 개선 관련 API 검증(31개)
.\.venv\Scripts\python.exe backend/manage.py test community.tests careers.tests applications.tests --noinput
# 별도 포트·임시 DB로 공고 필터·상세·커뮤니티 UI 검증(8개)
.\.venv\Scripts\python.exe backend/manage.py test careers.filter_ui_checks --settings=config.browser_test_settings --noinput
# 별도 포트·임시 DB로 직무 성향 퀴즈·홈 말풍선 검증(4개)
.\.venv\Scripts\python.exe backend/manage.py test careers.aptitude_ui_checks --settings=config.browser_test_settings --noinput
# 전체 브라우저 테스트(9개 모듈, 70개 실행, 약 6분). 8000·5173 개발 서버를 끈 뒤 실행
.\.venv\Scripts\python.exe backend/manage.py test careers.aptitude_ui_checks careers.filter_ui_checks careers.fixture_ui_checks careers.ui_checks community.browser_checks community.ui_checks experiences.browser_checks insights.advanced_ui_checks insights.browser_checks --settings=config.browser_test_settings --noinput

cd frontend
npx.cmd eslint .
npm.cmd run build
```

기존 브라우저 테스트 중 `community.ui_checks`, `insights.browser_checks`, `careers.fixture_ui_checks` 등은 8000·5173을 사용하므로 개발 서버를 비운 뒤 실행해야 합니다. 이번 UI 개선에서 실행한 브라우저 검증은 위 8개이며 전체 브라우저 QA를 모두 재실행한 것은 아닙니다. [필수 QA](docs/verification/minji-wbs42.md), [필터 QA](docs/verification/wbs33-job-filters.md), [권현주 UI 개선 QA](docs/verification/hyunju-ui-improvements.md)를 참고합니다.

## 구현 과정과 배운 점

- 기능 브랜치와 MR로 API·화면·검증 단위를 나눴습니다. 공통 응답 계약이 먼저 맞아야 화면을 연결할 수 있었으며, API 필터 구현만으로는 UI가 완료되지 않는다는 점을 후속 3.3 구현에서 확인했습니다.
- 세션 쿠키·CSRF와 Vite 프록시의 Host·Origin을 함께 확인했습니다. 브라우저에서 성공하는 경로와 API 단위 테스트를 모두 점검해야 연동 문제를 찾을 수 있었습니다.
- 실제 공고의 원천 ID 고유성과 보수적인 중복 후보 기준을 구분했습니다. 빈 DB 로드·전체 페이지 조회를 통해 제출 건수와 재현성을 확인했습니다.
- AI 성공뿐 아니라 502·504, 잘못된 구조, 삭제된 경험과 응답 순서도 검증했습니다. 외부 응답을 기다리는 동안 사용자가 편집한 기록을 보호하는 처리가 필요했습니다.
- 테스트 개수와 검증 환경을 기록하고 당시 결과와 현재 구현을 구분했습니다. 실제 GMS 확인, 모의 AI 테스트, 합성 시연 데이터를 서로 구별해 남기는 것이 산출물 신뢰성에 중요했습니다.

### 팀원별 단계별 회고 · 비전공자 관점

#### 김소정 · 화면 구성과 사용자 흐름

- **기획·설계:** 처음에는 필요한 화면을 하나씩 만들면 서비스가 완성될 것이라고 생각했습니다. 화면 이동 순서를 그려 보니 가입 후 어디로 가는지, 경험을 자소서에 어떻게 연결하는지부터 정해야 했습니다. 사용자가 무엇을 하려는지 먼저 생각하는 연습이 되었습니다.
- **구현 중 어려움과 해결:** Vue 화면에 글자와 버튼을 배치하는 일과 서버 데이터를 연결하는 일은 달랐습니다. 저장한 값과 아직 입력 중인 값, 불러오는 중과 실패한 상태를 나눠 다뤄야 했습니다. STAR·자소서 화면을 연결하면서 API가 보내는 값과 화면이 기대하는 값을 하나씩 맞추는 방법을 배웠습니다.
- **검증에서 배운 점:** 정상적으로 저장되는지만 확인하면 충분하다고 생각했지만, 문항을 바꾸거나 새로고침할 때 작성한 글이 사라질 수 있었습니다. 저장하지 않은 내용의 이동 확인과 AI 오류 시 초안 보존을 살펴보며, 사용자의 시간을 지키는 것도 기능의 일부라는 점을 배웠습니다. 작은 화면에서 입력과 버튼이 잘 보이는지도 함께 확인했습니다.
- **느낀 점과 다음 목표:** 처음 보는 용어가 많았지만, 사용자가 누르는 순서대로 문제를 나누면 이해하기가 쉬웠습니다. 화면이 예쁘게 보이는 것에 더해 왜 이 상태를 보여 주는지 설명할 수 있는 개발자가 되고 싶습니다. 다음에는 공통 화면을 더 일찍 정리하고 실제 사용자의 의견도 받아 보고 싶습니다.

#### 김민지 · 데이터 수집과 추천·AI 연동

- **기획·설계:** 추천 기능을 만들려면 AI부터 연결해야 한다고 생각했지만, 먼저 어떤 데이터를 믿고 사용할 수 있는지 정해야 했습니다. 공고의 제목·지역·경력·접수 날짜를 어떻게 저장하고, 실제 공고 수를 어떤 기준으로 셀지 정리하면서 데이터 준비도 개발의 큰 부분이라는 점을 알게 되었습니다.
- **구현 중 어려움과 해결:** 수집한 행 수와 실제로 구분되는 공고 수가 같지 않았습니다. 원천 ID와 기관·제목·마감일 기준을 따로 확인하고, 중복 가능성이 있는 항목을 보수적으로 제외해 529건 fixture를 준비했습니다. 기존 데이터가 없는 DB에 다시 넣어 보는 과정에서 다른 사람이 같은 결과를 재현할 수 있어야 한다는 점을 배웠습니다.
- **검증에서 배운 점:** AI가 답을 주는 경우만 생각했지만, 시간 초과나 잘못된 응답도 처리해야 했습니다. STAR와 자소서의 기존 기록을 보존하는지 확인하면서 외부 서비스를 호출하는 일에는 실패 후의 처리까지 포함된다는 것을 배웠습니다. 공고 추천은 직무·기술 점수를 설명할 수 있는 규칙으로 만들고, 생성형 AI를 쓰는 경험 매칭과 구분했습니다.
- **느낀 점과 다음 목표:** 수집·API·JSON은 낯선 개념이었지만, 입력 데이터와 결과를 작은 단위로 비교하면서 이해할 수 있었습니다. 결과가 나온다는 것만으로 정확하다고 판단하지 않고 근거와 제한을 함께 적는 습관이 중요하다고 느꼈습니다. 다음에는 추천의 유용성을 사용자에게 확인하고 평가 기준도 마련하고 싶습니다.

#### 권현주 · 데이터 관계와 API·산출물 정리

- **기획·설계:** 처음에는 회원·경험·지원 정보를 각각 저장하면 된다고 생각했습니다. ERD를 그리면서 경험 하나가 여러 자소서에 쓰이고 지원 하나에 여러 전형이 연결된다는 관계를 이해했습니다. 무엇을 저장할지뿐 아니라 삭제하면 어떤 기록이 함께 없어져야 하는지도 설계해야 했습니다.
- **구현 중 어려움과 해결:** 내 기록을 조회하는 API가 동작해도 다른 사람의 기록을 볼 수 있다면 올바른 기능이 아니었습니다. 로그인 여부와 기록의 소유자를 함께 확인하고, 게시글처럼 공개되는 정보와 개인 경험을 구분했습니다. 화면과 서버를 연결할 때에는 쿠키·CSRF·프록시 설정을 함께 봐야 한다는 점도 배웠습니다.
- **검증에서 배운 점:** API에 필터가 있다고 해서 화면에도 필터가 완성된 것은 아니었습니다. 채용공고 필터를 연결하면서 검색·URL·페이지 이동·자동 갱신을 함께 확인해야 했습니다. 또 프로젝트 루트에서 전체 테스트를 실행했을 때 테스트가 0개 발견되는 상황을 확인하며, 성공 표시만 보는 대신 실제 실행 개수와 위치를 확인하는 습관을 배웠습니다.
- **느낀 점과 다음 목표:** 전체 구조가 한 번에 이해되지는 않았지만, 데이터가 저장되고 화면에 나타나는 길을 따라가면서 연결 관계를 이해하게 되었습니다. README와 테스트 기록을 정리하면서 다른 사람이 실행하고 이해할 수 있어야 개발이 마무리된다는 점을 느꼈습니다. 다음에는 문서를 마지막에 몰아서 쓰지 않고 기능을 만들 때 함께 갱신하고 싶습니다.
