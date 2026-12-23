<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useGoalPlannerStore } from '@/stores/goalPlanner'
import { fetchApplications } from '@/api/applications'
import { fetchExperiences } from '@/api/experiences'
import { formatDate } from '@/utils/date'
import { parseError } from '@/utils/errors'
import AppIcon from '@/components/common/AppIcon.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PosterRow from '@/components/common/PosterRow.vue'
import DeadlineCard from '@/components/applications/DeadlineCard.vue'
import ExperienceCard from '@/components/experiences/ExperienceCard.vue'
import HomeHero from '@/components/home/HomeHero.vue'
import RecommendationList from '@/components/jobs/RecommendationList.vue'
import { useGoals } from '@/composables/useGoals'
import { useJobRecommendations } from '@/composables/useJobRecommendations'

const auth = useAuthStore()
const planner = useGoalPlannerStore()
const { today, goals, points } = useGoals()
const monthGoals = computed(() =>
  goals.value.filter((goal) => goal.month === today.value.slice(0, 7)),
)

const applications = ref(null) // 불러오기 전이나 실패하면 null
const upcoming = ref([])
const upcomingLoading = ref(false)
const upcomingError = ref('')
let upcomingRequestId = 0

const experiences = ref([])
const experienceCount = ref(null)
const experiencesLoading = ref(false)
const experiencesError = ref('')
let experiencesRequestId = 0

const {
  results,
  needsProfile,
  loading: recommending,
  error: recommendationError,
  load: recommend,
} = useJobRecommendations()

// 마감일이 지나지 않은 지원 건을 마감 순으로 최대 5건 보여준다.
async function loadUpcoming() {
  const current = ++upcomingRequestId
  applications.value = null
  upcoming.value = []
  upcomingError.value = ''
  upcomingLoading.value = auth.isLoggedIn
  if (!auth.isLoggedIn) {
    return
  }
  try {
    const all = []
    for (let page = 1; ; page += 1) {
      const { data } = await fetchApplications({ page })
      if (current !== upcomingRequestId) return
      all.push(...data.results)
      if (!data.next) break
    }
    applications.value = all
    const today = formatDate(new Date())
    upcoming.value = all
      .filter((app) => app.deadline && app.deadline >= today)
      .sort((a, b) => a.deadline.localeCompare(b.deadline))
      .slice(0, 5)
  } catch (error) {
    if (current === upcomingRequestId) upcomingError.value = parseError(error).message
  } finally {
    if (current === upcomingRequestId) upcomingLoading.value = false
  }
}

// 최근 등록한 경험 최대 10건과 전체 개수
async function loadExperiences() {
  const current = ++experiencesRequestId
  experiences.value = []
  experienceCount.value = null
  experiencesError.value = ''
  experiencesLoading.value = auth.isLoggedIn
  if (!auth.isLoggedIn) return
  try {
    const { data } = await fetchExperiences()
    if (current !== experiencesRequestId) return
    experiences.value = data.results.slice(0, 10)
    experienceCount.value = data.count
  } catch (error) {
    if (current === experiencesRequestId) experiencesError.value = parseError(error).message
  } finally {
    if (current === experiencesRequestId) experiencesLoading.value = false
  }
}

const IN_PROGRESS = ['submitted', 'document', 'written', 'interview']
const countStatus = (statuses) =>
  applications.value?.filter((app) => statuses.includes(app.status)).length ?? '-'

const stats = computed(() => [
  { label: '등록한 경험', value: experienceCount.value ?? '-', to: '/experiences' },
  { label: '지원 예정', value: countStatus(['planned']), to: '/applications?status=planned' },
  { label: '전형 진행 중', value: countStatus(IN_PROGRESS), to: '/applications' },
])

const NEXT = [
  {
    title: '자소서 이어 쓰기',
    text: '지원 건별로 자소서를 이어서 작성해요.',
    icon: 'note',
    tone: 'green',
    to: '/essays',
  },
  {
    title: 'AI 경험 추천',
    text: '자소서 문항에 쓸 경험을 추천받아요.',
    icon: 'wand',
    tone: 'yellow',
    to: '/essays',
  },
  {
    title: '오늘의 할 일',
    text: '하나씩 체크하고 캐릭터를 키워요.',
    icon: 'check',
    tone: 'pink',
    to: '/goals',
  },
  {
    title: '직무 성향 퀴즈',
    text: '12문항으로 나와 맞는 직종을 찾아요.',
    icon: 'user',
    tone: 'blue',
    to: '/aptitude',
  },
]

watch(
  () => auth.user,
  () => {
    loadUpcoming()
    loadExperiences()
  },
  { immediate: true },
)
</script>

<template>
  <HomeHero
    :logged-in="auth.isLoggedIn"
    :planner-ready="Boolean(planner.data)"
    :planner-error="planner.error === 'load'"
    :points="points"
    :month="Number(today.slice(5, 7))"
    :goals="monthGoals"
    :stats="stats"
  />

  <div class="rows">
    <section class="mb-4" aria-labelledby="upcoming-deadlines">
      <div class="d-flex flex-wrap align-items-center justify-content-between gap-2 mb-3">
        <h2 id="upcoming-deadlines" class="section-title mb-0">마감 임박 지원</h2>
        <RouterLink
          :to="{ name: 'applications', query: { view: 'calendar' } }"
          class="d-inline-flex align-items-center gap-1 small fw-semibold text-decoration-none"
        >
          전체 일정 <AppIcon name="chevron" />
        </RouterLink>
      </div>
      <div v-if="upcomingLoading" role="status">
        <span class="visually-hidden">지원 일정 불러오는 중</span>
        <LoadingSkeleton :rows="1" />
      </div>
      <div v-else-if="upcomingError" role="alert">
        <p>{{ upcomingError }}</p>
        <button type="button" class="btn btn-outline-dark btn-sm" @click="loadUpcoming">
          지원 일정 다시 시도
        </button>
      </div>
      <p v-else-if="!upcoming.length" class="text-muted-cz mb-0">다가오는 마감이 없어요.</p>
      <ol v-else class="list-unstyled d-grid gap-2 mb-0" role="list">
        <li v-for="(app, index) in upcoming" :key="app.id">
          <DeadlineCard :application="app" :highlighted="index === 0" />
        </li>
      </ol>
    </section>

    <PosterRow
      title="나의 경험 보관함"
      to="/experiences"
      :loading="experiencesLoading"
      :error="experiencesError"
      retry-label="경험 다시 시도"
      :count="experiences.length"
      @retry="loadExperiences"
    >
      <li v-for="exp in experiences" :key="exp.id"><ExperienceCard :experience="exp" compact /></li>
      <li>
        <RouterLink to="/experiences?new=1" class="add-card">
          <span aria-hidden="true">+</span> 새 경험 추가
        </RouterLink>
      </li>
      <template #empty>
        <RouterLink to="/experiences?new=1" class="add-card wide">
          <span aria-hidden="true">+</span> 아직 등록한 경험이 없어요. 첫 경험을 기록해 보세요.
        </RouterLink>
      </template>
    </PosterRow>

    <RecommendationList
      :results="results"
      :logged-in="auth.isLoggedIn"
      :needs-profile="needsProfile"
      :loading="recommending"
      :error="recommendationError"
      return-to="/"
      more-to="/jobs"
      @retry="recommend"
    />

    <section aria-label="이어서 하기">
      <h2 class="section-title">이어서 하기</h2>
      <div class="row g-3">
        <div v-for="item in NEXT" :key="item.title" class="col-sm-6 col-xl-3">
          <RouterLink :to="item.to" :class="['next-card', `tone-${item.tone}`]">
            <AppIcon :name="item.icon" />
            <span>
              <strong class="d-block">{{ item.title }}</strong>
              <span class="small">{{ item.text }}</span>
            </span>
          </RouterLink>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.rows {
  padding-block: 2rem 1.5rem;
}
.add-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 13.5rem;
  height: 100%;
  border: 2px dashed #b9caa3;
  border-radius: var(--cz-radius);
  color: var(--cz-green-ink);
  font-weight: 700;
  text-align: center;
  text-decoration: none;
}
.add-card span {
  font-size: 2.2rem;
  font-weight: 400;
  line-height: 1.2;
}
.add-card.wide {
  width: 100%;
  min-height: 9rem;
  padding: 1rem;
}
.add-card:hover {
  border-color: var(--cz-primary);
  background: var(--cz-soft);
}
.next-card {
  display: flex;
  align-items: center;
  gap: 1.1rem;
  height: 100%;
  padding: 1.5rem 1.4rem;
  border-radius: var(--cz-radius);
  background: linear-gradient(120deg, var(--tone-bg), var(--tone-fill));
  color: var(--tone-ink);
  text-decoration: none;
}
.next-card :deep(svg) {
  font-size: 2.6rem;
}
.next-card strong {
  font-family: var(--cz-title-font);
  color: var(--cz-ink);
  font-size: 1.15rem;
  font-weight: 800;
}
.next-card:hover {
  box-shadow: 0 10px 24px rgba(70, 55, 40, 0.18);
}
@media (max-width: 575.98px) {
  .add-card {
    width: 10.5rem;
  }
}
</style>
