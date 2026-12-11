# Use Case 설계

> WBS 1.4 · 담당 김소정 · 작성 2026-12-10
> 근거: 기획서 1장 기능적 요구사항(F01~F11), 4장 ERD, 6장 API 명세

![Use Case Diagram](./usecase-diagram.png)

- 원본 벡터: [`usecase-diagram.svg`](./usecase-diagram.svg)
- 액터가 패키지(회색 박스)에 연결되면 그 패키지 안에서 **자기 권한(색)에 해당하는** 유스케이스와 연결된다는 의미입니다.
- 회원 ▷ 비로그인 사용자, 관리자 ▷ 회원 (일반화). 관리자는 회원 기능을 모두 쓸 수 있습니다.

## 1. 액터

| 액터 | 구분 | 설명 |
|---|---|---|
| 비로그인 사용자 (Guest) | 주 액터 | 공고 검색·상세, 커뮤니티 열람, 회원가입·로그인만 가능 |
| 회원 (Member) | 주 액터 | 세션 로그인 사용자. 본인 소유 경험·지원·자소서·면접 데이터만 접근 |
| 관리자 (Admin) | 주 액터 | `is_staff=True`. 부적절한 글·댓글 삭제, 채용공고 수집 스크립트 실행 |
| 잡알리오 API · 클린아이 API | 외부 시스템 | 잡알리오 JSON 목록과 클린아이 XML 목록을 `collect_jobs.py`에서 조회 |
| SSAFY GMS | 외부 시스템 | LLM. STAR 분석·경험 추천·전략 리포트·예상 질문 생성. Django 서버에서만 호출 |

## 2. 유스케이스 목록

| ID | 유스케이스 | 액터 | 요구사항 | 우선순위 | 화면 (Vue) | 주요 API (`/api/v1`) |
|---|---|---|---|---|---|---|
| UC-01 | 회원가입 | Guest | F01 | 필수 | SignupView | `POST /auth/signup/` |
| UC-02 | 로그인 | Guest | F01 | 필수 | LoginView | `GET /auth/csrf/`, `POST /auth/login/` |
| UC-03 | 로그아웃 | Member | F01 | 필수 | 공통 헤더 | `POST /auth/logout/` |
| UC-04 | 프로필 관리 | Member | F01 | 필수 | ProfileView | `GET·PATCH /profile/` |
| UC-05 | 공고 검색·상세 조회 | Guest | F08 | 필수 | JobListView, JobDetailView | `GET /job-postings/`, `GET /job-postings/{id}/` |
| UC-06 | 맞춤 공고 추천 조회 | Member | F08 | 필수 | HomeView, JobListView | `GET /job-posting-recommendations/` |
| UC-07 | 채용공고 수집 | Admin, 잡알리오, 클린아이 | F08 | 필수 | (화면 없음 · `collect_jobs.py`) | — |
| UC-08 | 경험 목록·필터 조회 | Member | F02 | 필수 | ExperienceListView | `GET /experiences/?category=&q=&competency=` |
| UC-09 | 경험 등록·수정·삭제 | Member | F02 | 필수 | ExperienceListView, ExperienceDetailView | `POST /experiences/`, `PATCH·DELETE /experiences/{id}/` |
| UC-10 | 경험 상세 조회 | Member | F02 | 필수 | ExperienceDetailView | `GET /experiences/{id}/` |
| UC-11 | STAR 분석·결과 수정 | Member, GMS | F03 | 필수 | ExperienceDetailView | `GET·POST·PATCH /experiences/{id}/analysis/` |
| UC-12 | 지원 건 등록·관리 | Member | F05 | 필수 | ApplicationListView, ApplicationDetailView | `GET·POST /applications/`, `PATCH·DELETE /applications/{id}/` |
| UC-13 | 전형 단계·결과 기록 | Member | F05 | 필수 | ApplicationDetailView | `POST /applications/{id}/stages/`, `PATCH·DELETE …/stages/{stage_id}/` |
| UC-14 | 전형 일정·결과 조회 | Member | F05 | 필수 | ApplicationDetailView | `GET /applications/{id}/stages/` |
| UC-15 | 지원 건별 문항 조회 | Member | F04 | 필수 | EssayView | `GET /applications/{id}/essays/` |
| UC-16 | 사용 경험 연결 저장 | Member | F04 | 필수 | EssayView | `PATCH …/essays/{essay_id}/` (`experience_ids`) |
| UC-17 | 문항·초안 작성 | Member | F04 | 필수 | EssayView | `POST /applications/{id}/essays/`, `PATCH …/essays/{essay_id}/` |
| UC-18 | 문항별 경험 추천 | Member, GMS | F04 | 필수 | EssayView | `POST /applications/{id}/essay-matches/` |
| UC-19 | 게시글·댓글 조회 | Guest | F09 | 필수 | PostListView, PostDetailView | `GET /posts/`, `GET /posts/{id}/`, `GET /posts/{id}/comments/` |
| UC-20 | 게시글·댓글 작성 | Member | F09 | 필수 | PostListView, PostDetailView | `POST /posts/`, `POST /posts/{id}/comments/` |
| UC-21 | 본인 글·댓글 수정·삭제 | Member | F09 | 필수 | PostDetailView | `PATCH·DELETE /posts/{id}/`, `…/comments/{comment_id}/` |
| UC-22 | 부적절 글·댓글 삭제 | Admin | F09 | 필수 | PostDetailView | `DELETE /posts/{id}/`, `DELETE …/comments/{comment_id}/` |
| UC-23 | 대시보드 조회 | Member | F06 | 권장 | DashboardView | `GET /dashboard/` |
| UC-24 | AI 전략 리포트 생성 | Member, GMS | F07 | 심화 | StrategyReportView | `GET·POST /strategy-reports/` |
| UC-25 | 면접 복기 노트 | Member | F11 | 심화 | InterviewView | `…/interview-notes/` |
| UC-26 | AI 예상 면접 질문 | Member, GMS | F10 | 심화 | InterviewView | `…/interview-question-sets/` |

### 관계 (include / extend)

| 관계 | 의미 |
|---|---|
| UC-06 맞춤 공고 추천 «extend» UC-05 공고 조회 | 로그인 + 프로필(희망 직무·기술) 입력이 있을 때만 공고 목록에 추천 영역이 붙음 |
| UC-11 STAR 분석 «extend» UC-10 경험 상세 | 경험 상세에서 사용자가 "AI 분석" 버튼을 누를 때만 실행 |
| UC-18 문항별 경험 추천 «extend» UC-17 문항 작성 | 문항 작성 중 선택적으로 추천 요청 |
| UC-24 AI 전략 리포트 «include» UC-23 대시보드 | 리포트는 항상 대시보드 집계를 입력으로 사용 |

## 3. 핵심 유스케이스 명세

### UC-02 로그인
- **사전조건**: 비로그인 상태
- **기본 흐름**: ① 로그인 화면 진입 시 `GET /auth/csrf/`로 CSRF 쿠키 발급 → ② 아이디·비밀번호 입력 → ③ `POST /auth/login/` → ④ 200이면 Pinia `auth` 스토어에 사용자 저장 → ⑤ `redirect` 쿼리가 있으면 그 경로로, 없으면 홈으로 이동
- **대안 흐름**: 400/403 → 폼 아래 "아이디 또는 비밀번호를 확인해 주세요" 표시, 비밀번호 입력값 초기화
- **사후조건**: 세션 쿠키 발급, 헤더 메뉴가 회원 메뉴로 바뀜

### UC-06 맞춤 공고 추천 조회
- **사전조건**: 로그인
- **기본 흐름**: ① 홈/공고 목록 진입 → ② `GET /job-posting-recommendations/` → ③ 접수 중 공고 상위 5건을 점수·일치 키워드와 함께 카드로 표시 → ④ 카드 클릭 시 공고 상세
- **대안 흐름**: `needs_profile=true` → "희망 직무·기술을 입력하면 추천을 받을 수 있어요" + 프로필 이동 버튼 / 결과 0건 → 빈 상태 문구

### UC-11 STAR 분석·결과 수정
- **사전조건**: 로그인, 본인 소유 경험
- **기본 흐름**: ① 경험 상세에서 "AI STAR 분석" 클릭 → ② 버튼 비활성화 + 로딩 표시 → ③ `POST /experiences/{id}/analysis/` → ④ S·T·A·R, 역량 태그, 강점, 보완점 표시 → ⑤ "수정" 시 편집 폼 → `PATCH` 저장
- **대안 흐름**: 502/504 → "AI 응답이 지연되고 있어요. 잠시 후 다시 시도해 주세요" 토스트, 기존 분석 결과는 그대로 유지 / 403·404 → 경험 목록으로 이동

### UC-12·13 지원 건 등록·전형 기록
- **사전조건**: 로그인 (공고 상세에서 "지원 관리에 추가" 시 `job_posting_id` 함께 전달)
- **기본 흐름**: ① 지원 목록에서 "지원 추가" → 기업·직무·공고 URL·마감일·상태·인재상 입력 → `POST /applications/` → ② 지원 상세에서 "전형 추가" → 단계(서류/필기/면접…)·일정·결과·메모 입력 → `POST …/stages/` → ③ 타임라인에 시간순 표시
- **규칙**: 상태 흐름 지원 예정 → 지원 완료 → 서류·필기·면접 → 최종 합격/불합격. 결과는 pending/pass/fail

### UC-17·18 자소서 문항 작성·경험 추천
- **사전조건**: 로그인, 본인 지원 건, 경험 1건 이상
- **기본 흐름**: ① 지원 상세 → "자기소개서" → ② 문항 추가·초안 작성 → 저장 → ③ "경험 추천 받기" → `POST …/essay-matches/ {essay_id}` → ④ 요구 역량 + 추천 경험 최대 3건(이유·작성 방향·키워드) 카드 표시, 같은 회사 다른 문항에 이미 쓴 경험은 `중복` 배지 → ⑤ 경험 선택 → `PATCH …/essays/{essay_id}/ {experience_ids}`
- **대안 흐름**: 경험 0건 → "경험 보관함에 경험을 먼저 등록해 주세요" + 이동 버튼 / GMS 실패 → 초안은 유지, 재시도 버튼

### UC-20~22 커뮤니티 작성·수정·삭제
- **기본 흐름**: 로그인 사용자는 글·댓글 작성 / 작성자 본인에게만 수정·삭제 버튼 노출 / 관리자에게는 모든 글·댓글에 삭제 버튼 노출
- **권한 검증**: 버튼 노출은 화면 편의일 뿐이고, 최종 판단은 서버 403 응답 기준. 403 수신 시 토스트 표시

## 4. 공통 규칙
- 회원 전용 유스케이스에 비로그인 상태로 접근하면 `/login?redirect=원래경로`로 이동합니다 (라우터 가드).
- 다른 사용자의 개인 리소스 ID로 접근하면 서버가 403/404를 반환하고, 화면은 목록으로 돌려보냅니다.
- GMS 호출 유스케이스(UC-11·18·24·26)는 모두 **로딩 → 성공 / 실패 시 기존 데이터 유지 + 재시도** 패턴을 따릅니다.
