# 화면 설계 (Wireframe · 화면 흐름)

> WBS 1.4 · 담당 김소정 · 작성 2026-12-10
> 저해상도(lo-fi) 와이어프레임입니다. 색·폰트 같은 디자인 확정이 아니라 **배치·기능·API 연결**을 합의하기 위한 문서입니다.
> 각 이미지 오른쪽 패널에 ①②③ 번호별 동작 설명과 호출 API가 적혀 있습니다.
> 원본: [`wireframes.html`](./wireframes.html) (브라우저로 열면 전체 화면을 한 번에 볼 수 있음)

## 1. 화면 흐름도

```mermaid
flowchart TD
    Home["/ 홈"]
    Login["/login 로그인"]
    Signup["/signup 회원가입"]
    Profile["/profile 마이페이지"]
    Jobs["/jobs 채용공고"]
    JobD["/jobs/:id 공고 상세"]
    Exp["/experiences 경험 보관함"]
    ExpD["/experiences/:id 경험 상세·STAR"]
    App["/applications 지원 관리"]
    AppD["/applications/:id 지원 상세"]
    Essay["/applications/:id/essays 자기소개서"]
    Itv["/applications/:id/interview 면접 (심화)"]
    Post["/community 커뮤니티"]
    PostD["/community/:id 게시글 상세"]
    PostF["/community/new 글쓰기"]
    Dash["/dashboard 대시보드 (권장)"]
    Rep["/reports 전략 리포트 (심화)"]

    Home --> Login
    Login <--> Signup
    Home --> Jobs --> JobD
    JobD -- "지원 관리에 추가" --> App
    Home --> Profile
    Profile -. "추천 기준 입력" .-> Jobs
    Home --> Exp --> ExpD
    Home --> App --> AppD --> Essay
    Essay -. "경험 없음" .-> Exp
    AppD --> Itv
    Home --> Post --> PostD
    Post --> PostF --> PostD
    Home --> Dash --> Rep

    classDef guest fill:#ffffff,stroke:#4a5568
    classDef member fill:#e3eefc,stroke:#2b5c9e
    classDef extra fill:#e3eefc,stroke:#2b5c9e,stroke-dasharray:5 4
    class Home,Login,Signup,Jobs,JobD,Post,PostD guest
    class Profile,Exp,ExpD,App,AppD,Essay,PostF member
    class Dash,Rep,Itv extra
```

> GitLab에서 위 다이어그램이 보이지 않으면 [`00-screen-flow.png`](./00-screen-flow.png)를 보세요.

**주 시연 흐름**: 홈 → 가입·로그인 → 프로필 → 채용공고 탐색·맞춤 추천 → 지원 등록 → 경험 STAR 분석 → 자소서 경험 매칭 → 전형 기록

## 2. 화면 목록

| # | 화면 | 경로 | View 컴포넌트 | 접근 | 기능 | 와이어프레임 |
|---|---|---|---|---|---|---|
| 01 | 홈 | `/` | HomeView | 공개 (로그인 시 개인 영역) | F05·F08 | [01-home](./01-home.png) |
| 02 | 로그인 · 회원가입 | `/login`, `/signup` | LoginView, SignupView | 비로그인 전용 | F01 | [02-login-signup](./02-login-signup.png) |
| 03 | 마이페이지 | `/profile` | ProfileView | 로그인 | F01 | [03-profile](./03-profile.png) |
| 04 | 경험 보관함 | `/experiences` | ExperienceListView | 로그인 | F02 | [04-experience-list](./04-experience-list.png) |
| 05 | 경험 상세·STAR | `/experiences/:id` | ExperienceDetailView | 로그인·본인 | F02·F03 | [05-experience-detail](./05-experience-detail.png) |
| 06 | 지원 관리 목록 | `/applications` | ApplicationListView | 로그인 | F05 | [06-application-list](./06-application-list.png) |
| 07 | 지원 상세·전형 | `/applications/:id` | ApplicationDetailView | 로그인·본인 | F05 | [07-application-detail](./07-application-detail.png) |
| 08 | 자기소개서 | `/applications/:id/essays` | EssayView | 로그인·본인 | F04 | [08-essay](./08-essay.png) |
| 09 | 채용공고 목록 | `/jobs` | JobListView | 공개 (추천은 로그인) | F08 | [09-job-list](./09-job-list.png) |
| 10 | 채용공고 상세 | `/jobs/:id` | JobDetailView | 공개 | F08 | [10-job-detail](./10-job-detail.png) |
| 11 | 커뮤니티 목록 | `/community` | PostListView | 공개 (작성은 로그인) | F09 | [11-post-list](./11-post-list.png) |
| 12 | 게시글 상세 | `/community/:id` | PostDetailView | 공개 (작성·수정은 로그인) | F09 | [12-post-detail](./12-post-detail.png) |
| — | 글쓰기·수정 | `/community/new`, `/community/:id/edit` | PostFormView | 로그인 (수정은 작성자) | F09 | 목록 ③ 참고 |
| 13 | 대시보드 · 리포트 | `/dashboard`, `/reports` | DashboardView, StrategyReportView | 로그인 | F06 권장 · F07 심화 | [13-dashboard](./13-dashboard.png) |
| 14 | 면접 준비·복기 | `/applications/:id/interview` | InterviewView | 로그인·본인 | F10·F11 심화 | [14-interview](./14-interview.png) |
| — | 404 | `/:pathMatch(.*)*` | NotFoundView | 공개 | — | — |

> 기획서 5장 화면 설계 표 대비 추가: `PostFormView`(글쓰기·수정)와 `NotFoundView`(404).

## 3. 공통 UI 규칙

| 항목 | 규칙 |
|---|---|
| 헤더 | 로고 + 채용공고·경험 보관함·지원 관리·커뮤니티·대시보드. 비로그인 시 우측에 로그인·회원가입, 로그인 시 이름·로그아웃 |
| 권한 없는 접근 | 회원 전용 화면 → `/login?redirect=원래경로`. 로그인 후 원래 화면으로 복귀 |
| 로딩 | 목록은 스켈레톤, AI 호출(STAR·매칭·리포트·질문)은 버튼 비활성화 + "분석 중…" 문구 |
| 빈 상태 | 데이터 0건이면 안내 문구 + 다음 행동 버튼 (예: "경험을 등록해 보세요 → 경험 등록") |
| 오류 | 400: 필드 아래 메시지 / 403·404: 토스트 후 목록으로 / 502·504: 토스트 + 재시도, 기존 데이터 유지 |
| 삭제 | 항상 확인 모달 (지원 삭제는 하위 전형·자소서도 삭제된다고 명시) |
| 필터·검색 | URL 쿼리스트링과 동기화 → 새로고침·뒤로가기해도 유지 |
| 날짜 | `YYYY-MM-DD`, 마감은 `D-n` 병기 |

## 4. 화면 간 재사용 컴포넌트

| 컴포넌트 | 사용 화면 |
|---|---|
| `AppHeader`, `AppToast`, `ConfirmModal` | 전체 |
| `EmptyState`, `LoadingSkeleton` | 목록 화면 전체 |
| `TagInput` (기술·자격증·키워드 입력) | 03 프로필, 04 경험 등록 |
| `StatusBadge` (지원 상태·전형 결과) | 01 홈, 06, 07 |
| `JobPostingCard` / `RecommendationList` | 01 홈, 09 공고 목록 |
| `ExperienceCard` | 04 경험 목록, 08 자소서 추천 |
| `ExperienceForm` | 04 등록, 05 수정 |
| `StarResultCard` | 05 경험 상세 |
| `StageTimeline`, `StageForm` | 07 지원 상세 |
| `CommentList`, `CommentForm` | 12 게시글 상세 |

자세한 폴더 구조와 상태 관리는 [`../../frontend/vue-structure.md`](../../frontend/vue-structure.md) 참고.
