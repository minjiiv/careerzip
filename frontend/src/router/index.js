import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import HomeView from '@/views/HomeView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  // bare: 상단 메뉴 없이 전체 화면으로 보여준다.
  {
    path: '/start',
    name: 'start',
    component: () => import('@/views/StartView.vue'),
    meta: { bare: true },
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/auth/LoginView.vue'),
    meta: { guestOnly: true },
  },
  {
    path: '/signup',
    name: 'signup',
    component: () => import('@/views/auth/SignupView.vue'),
    meta: { guestOnly: true },
  },
  {
    path: '/profile',
    name: 'profile',
    component: () => import('@/views/profile/ProfileView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/experiences',
    name: 'experiences',
    component: () => import('@/views/experiences/ExperienceListView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/experiences/:id',
    name: 'experience-detail',
    component: () => import('@/views/experiences/ExperienceDetailView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/applications',
    name: 'applications',
    component: () => import('@/views/applications/ApplicationListView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/applications/:id',
    name: 'application-detail',
    component: () => import('@/views/applications/ApplicationDetailView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/applications/:id/essays',
    name: 'essays',
    component: () => import('@/views/applications/EssayView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/essays',
    name: 'essay-home',
    component: () => import('@/views/applications/EssayHomeView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/applications/:id/interview',
    name: 'interview',
    component: () => import('@/views/applications/InterviewView.vue'),
    meta: { requiresAuth: true },
  },
  { path: '/jobs', name: 'jobs', component: () => import('@/views/jobs/JobListView.vue') },
  {
    path: '/jobs/:id',
    name: 'job-detail',
    component: () => import('@/views/jobs/JobDetailView.vue'),
  },
  {
    path: '/community',
    name: 'posts',
    component: () => import('@/views/community/PostListView.vue'),
  },
  // /community/new는 /community/:id보다 먼저 선언한다.
  {
    path: '/community/new',
    name: 'post-create',
    component: () => import('@/views/community/PostFormView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/community/:id',
    name: 'post-detail',
    component: () => import('@/views/community/PostDetailView.vue'),
  },
  {
    path: '/community/:id/edit',
    name: 'post-edit',
    component: () => import('@/views/community/PostFormView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/goals',
    name: 'goals',
    component: () => import('@/views/goals/GoalView.vue'),
    meta: { requiresAuth: true },
  },
  // 로그인하지 않아도 할 수 있고, 희망 직무 저장만 로그인이 필요하다.
  {
    path: '/aptitude',
    name: 'aptitude',
    component: () => import('@/views/aptitude/AptitudeView.vue'),
  },
  {
    path: '/dashboard',
    name: 'dashboard',
    component: () => import('@/views/insights/DashboardView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/reports',
    name: 'reports',
    component: () => import('@/views/insights/StrategyReportView.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'not-found',
    component: () => import('@/views/NotFoundView.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

// 이 탭에서 시작 화면을 이미 지났는지. 새로고침해도 유지되고 새 탭에서는 다시 시작한다.
const STARTED_KEY = 'cz-started'

router.beforeEach(async (to, from) => {
  const auth = useAuthStore()
  if (!auth.checked) await auth.fetchMe() // 새로고침 시 1회만 세션 확인

  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.guestOnly && auth.isLoggedIn) {
    return { name: 'home' }
  }
  // 홈은 회원 전용이고, 사이트에 처음 들어오면 시작 화면을 먼저 보여준다.
  if (to.name === 'home') {
    const started = from.name === 'start' || sessionStorage.getItem(STARTED_KEY)
    if (!auth.isLoggedIn || !started) return { name: 'start' }
  }
})

router.afterEach((to) => {
  if (to.name !== 'start') sessionStorage.setItem(STARTED_KEY, '1')
})

export default router
