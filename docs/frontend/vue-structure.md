# Vue 프런트엔드 구성 결정

> WBS 1.4 · 담당 김소정 · 작성 2026-12-10
> 다음 작업 3.1(12/11, Vue 환경 구축 및 F01·F02·F05 화면·API 연동)이 이 문서를 그대로 따라갑니다.

> 2026-12-22 WBS 5.1 점검: 아래는 초기 구성 결정의 이력입니다. 현재 의존성 버전은 `frontend/package.json`·lockfile, 화면·라우트와 구현 범위는 [최신 README](../../README.md)와 `src/router/index.js`를 기준으로 확인합니다. STAR·자소서·대시보드·리포트·면접·공고 필터는 후속 구현이 반영되었습니다.

## 1. 결정 요약

| 항목 | 결정 | 이유 |
|---|---|---|
| 프레임워크 | **Vue 3 + Vite** (`npm create vue@latest`) | 기획서 기술 스택. 빠른 개발 서버 |
| 언어 | **JavaScript** (TypeScript 미사용) | 구현 5일, 3명 모두 같은 수준으로 바로 작성 가능 |
| 문법 | **Composition API + `<script setup>`** | 수업 방식과 동일, 코드 짧음 |
| 라우팅 | **Vue Router 4** (history 모드) | 화면 16개, 로그인 가드 필요 |
| 전역 상태 | **Pinia** (setup store 문법) | 로그인 사용자·토스트만 전역. 나머지는 화면 내부 상태 |
| HTTP | **Axios** 인스턴스 1개 (`src/api/client.js`) | CSRF 헤더·에러 처리를 한 곳에서 |
| 스타일 | **Bootstrap 5 (CSS만)** + 컴포넌트별 `<style scoped>` | 폼·그리드·모달을 빠르게. bootstrap-vue는 사용하지 않음 |
| 차트 | **Chart.js + vue-chartjs** (F06 권장 단계에서 설치) | 기획서 기술 스택 |
| 개발 프록시 | Vite `server.proxy`로 `/api` → `http://127.0.0.1:8000` | Vue와 API를 같은 출처로 → 세션 쿠키·CSRF가 그대로 동작 |
| 환경변수 | Vue에는 **비밀값 없음**. GMS 키와 잡알리오·클린아이 공통 인증키(`DATA_GO_KR_API_KEY`)는 서버 `.env`에서 관리 | 보안 설계(NF02) |

## 2. 폴더 구조

```
frontend/
├─ index.html
├─ vite.config.js            # @ 별칭, /api 프록시
├─ package.json
└─ src/
   ├─ main.js                 # createApp + Pinia + Router + Bootstrap CSS
   ├─ App.vue                 # <AppHeader/> <RouterView/> <AppToast/>
   ├─ api/                    # 서버 호출만 담당 (Django 앱 단위로 파일 분리)
   │  ├─ client.js            # axios 인스턴스, CSRF, 공통 에러 처리
   │  ├─ auth.js              # csrf, signup, login, logout
   │  ├─ profile.js
   │  ├─ experiences.js       # 경험 + STAR 분석
   │  ├─ applications.js      # 지원 + 전형 + 자소서 + 경험 매칭
   │  ├─ jobPostings.js       # 공고 목록·상세·추천
   │  ├─ posts.js             # 게시글 + 댓글
   │  ├─ insights.js          # 대시보드, 전략 리포트 (권장·심화)
   │  └─ interviews.js        # 예상 질문, 복기 노트 (심화)
   ├─ stores/
   │  ├─ auth.js              # user, isLoggedIn, isStaff, fetchMe/login/logout
   │  └─ toast.js             # 전역 알림
   ├─ router/
   │  └─ index.js             # 라우트 + 로그인 가드
   ├─ views/                  # 라우트 1개 = View 1개
   │  ├─ HomeView.vue
   │  ├─ auth/       LoginView.vue, SignupView.vue
   │  ├─ profile/    ProfileView.vue
   │  ├─ experiences/ ExperienceListView.vue, ExperienceDetailView.vue
   │  ├─ applications/ ApplicationListView.vue, ApplicationDetailView.vue, EssayView.vue, InterviewView.vue
   │  ├─ jobs/       JobListView.vue, JobDetailView.vue
   │  ├─ community/  PostListView.vue, PostDetailView.vue, PostFormView.vue
   │  ├─ insights/   DashboardView.vue, StrategyReportView.vue
   │  └─ NotFoundView.vue
   ├─ components/
   │  ├─ common/      AppHeader, AppToast, ConfirmModal, EmptyState, LoadingSkeleton, TagInput, StatusBadge
   │  ├─ experiences/ ExperienceCard, ExperienceForm, StarResultCard
   │  ├─ applications/ ApplicationForm, StageTimeline, StageForm, EssayEditor, EssayMatchList
   │  ├─ jobs/        JobPostingCard, RecommendationList
   │  └─ community/   CommentList, CommentForm
   ├─ composables/            # 화면 여러 곳에서 쓰는 로직
   │  ├─ useAsync.js          # loading / error / data 패턴
   │  └─ useQuerySync.js      # 검색·필터 ↔ URL 쿼리 동기화
   ├─ utils/
   │  ├─ date.js              # YYYY-MM-DD, D-n 계산
   │  └─ constants.js         # 지원 상태·전형 단계·결과 라벨 (서버 열거형과 일치)
   └─ assets/main.css         # 공통 변수·여백
```

### 역할 분담 규칙
- **View**: 라우트 파라미터 읽기 → `api/` 호출 → 하위 컴포넌트에 props 전달
- **components**: props 받고 이벤트(`emit`)만 올림. 직접 API를 부르지 않음 (재사용 위해)
- **api/**: axios 호출만. 화면 이동·토스트 같은 UI 처리를 넣지 않음
- **stores/**: 여러 화면이 공유하는 상태만 (로그인 사용자, 토스트). 경험 목록 같은 건 View 안의 `ref`로 충분

## 3. 라우트 표

`meta.requiresAuth: true`면 비로그인 시 `/login?redirect=…`로 이동합니다. `meta.guestOnly: true`는 로그인 상태에서 들어오면 홈으로 보냅니다.

| path | name | View | meta |
|---|---|---|---|
| `/` | home | HomeView | — |
| `/login` | login | auth/LoginView | guestOnly |
| `/signup` | signup | auth/SignupView | guestOnly |
| `/profile` | profile | profile/ProfileView | requiresAuth |
| `/experiences` | experiences | experiences/ExperienceListView | requiresAuth |
| `/experiences/:id` | experience-detail | experiences/ExperienceDetailView | requiresAuth |
| `/applications` | applications | applications/ApplicationListView | requiresAuth |
| `/applications/:id` | application-detail | applications/ApplicationDetailView | requiresAuth |
| `/applications/:id/essays` | essays | applications/EssayView | requiresAuth |
| `/applications/:id/interview` | interview | applications/InterviewView | requiresAuth (심화) |
| `/jobs` | jobs | jobs/JobListView | — |
| `/jobs/:id` | job-detail | jobs/JobDetailView | — |
| `/community` | posts | community/PostListView | — |
| `/community/new` | post-create | community/PostFormView | requiresAuth |
| `/community/:id` | post-detail | community/PostDetailView | — |
| `/community/:id/edit` | post-edit | community/PostFormView | requiresAuth |
| `/dashboard` | dashboard | insights/DashboardView | requiresAuth (권장) |
| `/reports` | reports | insights/StrategyReportView | requiresAuth (심화) |
| `/:pathMatch(.*)*` | not-found | NotFoundView | — |

> `/community/new`는 `/community/:id`보다 **위에** 선언합니다.
> 심화 화면(interview, reports)은 라우트만 먼저 만들고 "준비 중" 화면으로 두었다가, 필수 기능 완료 후 채웁니다.

## 4. 핵심 코드 초안 (3.1 작업에서 그대로 사용)

### `vite.config.js`
```js
import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  server: {
    proxy: { '/api': { target: 'http://127.0.0.1:8000', changeOrigin: false } },
  },
})
```

### `src/api/client.js`
```js
import axios from 'axios'

const client = axios.create({
  baseURL: '/api/v1',
  // Django 기본 CSRF 쿠키/헤더 이름
  xsrfCookieName: 'csrftoken',
  xsrfHeaderName: 'X-CSRFToken',
  withCredentials: true,
  timeout: 35000, // GMS 호출 대비 (서버 제한 시간보다 약간 길게)
})

export default client
```

### `src/api/experiences.js` (나머지 파일도 같은 모양)
```js
import client from './client'

export const fetchExperiences = (params) => client.get('/experiences/', { params })
export const createExperience = (data) => client.post('/experiences/', data)
export const fetchExperience = (id) => client.get(`/experiences/${id}/`)
export const updateExperience = (id, data) => client.patch(`/experiences/${id}/`, data)
export const deleteExperience = (id) => client.delete(`/experiences/${id}/`)
export const fetchAnalysis = (id) => client.get(`/experiences/${id}/analysis/`)
export const requestAnalysis = (id) => client.post(`/experiences/${id}/analysis/`)
export const updateAnalysis = (id, data) => client.patch(`/experiences/${id}/analysis/`, data)
```

### `src/stores/auth.js`
```js
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as authApi from '@/api/auth'
import { fetchProfile } from '@/api/profile'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const checked = ref(false) // 새로고침 후 세션 확인을 마쳤는지
  const isLoggedIn = computed(() => !!user.value)
  const isStaff = computed(() => !!user.value?.is_staff)

  async function fetchMe() {
    try {
      const { data } = await fetchProfile() // 로그인 상태면 200, 아니면 403
      user.value = data
    } catch {
      user.value = null
    } finally {
      checked.value = true
    }
  }

  async function login(form) {
    await authApi.getCsrf()
    await authApi.login(form)
    await fetchMe()
  }

  async function logout() {
    await authApi.logout()
    user.value = null
  }

  return { user, checked, isLoggedIn, isStaff, fetchMe, login, logout }
})
```

### `src/router/index.js` (가드 부분)
```js
router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!auth.checked) await auth.fetchMe() // 새로고침 시 1회만 세션 확인

  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.guestOnly && auth.isLoggedIn) {
    return { name: 'home' }
  }
})
```

### 공통 에러 처리 기준
| 응답 | 화면 처리 |
|---|---|
| 400 | `error.response.data`의 필드별 메시지를 폼 아래에 표시 |
| 403 (미로그인) | auth 스토어 초기화 → `/login?redirect=현재경로` |
| 403 (권한 없음) / 404 | 토스트 후 목록 화면으로 |
| 502 / 504 (GMS) | 토스트 "AI 응답이 지연되고 있어요" + 재시도 버튼, 기존 데이터 유지 |
| 네트워크 오류 | 토스트 "서버에 연결할 수 없어요" |

## 5. 백엔드(권현주)와 맞춰야 할 것

| # | 내용 | 제안 |
|---|---|---|
| 1 | 새로고침 후 로그인 상태 확인 API가 명세에 없음 | `GET /profile/`이 `{id, username, is_staff, …}`를 돌려주면 그걸로 확인. 아니면 `GET /auth/me/` 추가 |
| 2 | 미로그인 응답 코드 | DRF 세션 인증은 기본 403. 미로그인과 권한 없음을 구분하도록 `detail` 문구 또는 401 사용 여부 결정 |
| 3 | 지원 상태·전형 단계·결과 열거형 값 | 서버 값(예: `planned`, `applied`, `document`…)을 확정하면 `utils/constants.js`에 그대로 옮김 |
| 4 | 목록 페이지네이션 | `{count, results}` + `?page=` 사용 여부, 페이지 크기 |
| 5 | 게시글·댓글 응답의 작성자 표시 | `author: {id, username}` 형태로 주면 "본인 글" 판단(`author.id === user.id`) 가능 |

## 6. 코드 규칙

- 파일명: View·컴포넌트는 `PascalCase.vue`, 그 외 JS는 `camelCase.js`
- View 이름은 `…View`로 끝냄, 컴포넌트는 최소 2단어 (`ExperienceCard`)
- props는 `defineProps`로 타입 명시, 이벤트 이름은 `kebab-case` (`@save-stage`)
- API 함수 이름: `fetchX` / `createX` / `updateX` / `deleteX`
- 날짜·상태 라벨은 `utils/`의 함수·상수만 사용 (화면마다 직접 쓰지 않기)
- ESLint + Prettier 기본 설정 사용 (create-vue에서 선택)

## 7. 3.1(12/11) 시작 명령어

```bash
# 저장소 루트(12-pjt)에서
npm create vue@latest frontend   # Router: Yes, Pinia: Yes, ESLint/Prettier: Yes, 나머지 No
cd frontend
npm install
npm install axios bootstrap
# F06 착수 시: npm install chart.js vue-chartjs
npm run dev
```
