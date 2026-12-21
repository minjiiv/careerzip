<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { fetchApplications } from '@/api/applications'
import { fetchExperiences } from '@/api/experiences'
import { labelOf } from '@/utils/constants'
import { dDay, deadlineTone, formatDate, formatMonthDay } from '@/utils/date'
import { parseError } from '@/utils/errors'
import AppIcon from '@/components/common/AppIcon.vue'
import FolderMascot from '@/components/common/FolderMascot.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import ExperienceCard from '@/components/experiences/ExperienceCard.vue'
import RecommendationList from '@/components/jobs/RecommendationList.vue'
import { useJobRecommendations } from '@/composables/useJobRecommendations'

const auth = useAuthStore()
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

// 최근 등록한 경험 최대 6건과 전체 개수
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
    experiences.value = data.results.slice(0, 6)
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
  {
    label: '등록한 경험',
    value: experienceCount.value ?? '-',
    icon: 'layers',
    tone: 'green',
    to: '/experiences',
  },
  {
    label: '지원 예정',
    value: countStatus(['planned']),
    icon: 'calendar',
    tone: 'yellow',
    to: '/applications?status=planned',
  },
  {
    label: '전형 진행 중',
    value: countStatus(IN_PROGRESS),
    icon: 'check',
    tone: 'pink',
    to: '/applications',
  },
])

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
  <section class="hero mb-4">
    <svg class="hills" viewBox="0 0 600 200" preserveAspectRatio="none" aria-hidden="true">
      <path d="M0 200C90 110 190 92 290 104s140 50 200 96z" />
      <path d="M400 200c50-60 110-100 200-124v124z" />
    </svg>
    <div class="hero-text">
      <h1>나의 경험을 하나의 취업 자산으로</h1>
      <p class="text-muted-cz">지금까지의 경험을 정리하고, 지원과 자소서로 연결해 보세요.</p>
      <RouterLink to="/experiences?new=1" class="btn btn-dark">+ 경험 등록</RouterLink>
    </div>
    <FolderMascot class="mascot" sparkle />
  </section>

  <div class="row g-2 g-md-3 mb-4">
    <div v-for="stat in stats" :key="stat.label" class="col-4">
      <RouterLink :to="stat.to" class="panel tile stat">
        <span :class="['icon-box', `tone-${stat.tone}`]"><AppIcon :name="stat.icon" /></span>
        <span>
          {{ stat.label }}
          <strong class="d-block">{{ stat.value }}</strong>
        </span>
      </RouterLink>
    </div>
  </div>

  <div class="row g-4 mb-4">
    <div class="col-lg-8">
      <section class="panel h-100" aria-label="나의 경험 보관함">
        <div class="section-head">
          <h2>나의 경험 보관함</h2>
          <RouterLink to="/experiences" class="more">
            전체 보기 <AppIcon name="chevron" />
          </RouterLink>
        </div>
        <LoadingSkeleton v-if="experiencesLoading" :rows="1" />
        <div v-else-if="experiencesError" role="alert">
          <p>{{ experiencesError }}</p>
          <button class="btn btn-outline-dark btn-sm" @click="loadExperiences">
            경험 다시 시도
          </button>
        </div>
        <div v-else-if="experiences.length" class="row g-3">
          <div v-for="exp in experiences" :key="exp.id" class="col-md-4">
            <ExperienceCard :experience="exp" compact />
          </div>
        </div>
        <p v-else class="text-muted-cz mb-0">아직 등록한 경험이 없어요. 첫 경험을 기록해 보세요.</p>
      </section>
    </div>

    <div class="col-lg-4">
      <section class="panel h-100" aria-label="마감 임박 지원">
        <div class="section-head">
          <h2>마감 임박 지원</h2>
          <RouterLink to="/applications" class="more">
            전체 일정 <AppIcon name="chevron" />
          </RouterLink>
        </div>
        <p v-if="upcomingLoading" class="text-muted-cz mb-0">지원 일정을 불러오는 중이에요.</p>
        <div v-else-if="upcomingError" role="alert">
          <p>{{ upcomingError }}</p>
          <button class="btn btn-outline-dark btn-sm" @click="loadUpcoming">
            지원 일정 다시 시도
          </button>
        </div>
        <ul v-else-if="upcoming.length" class="list-unstyled mb-0">
          <li v-for="app in upcoming" :key="app.id" class="deadline">
            <span :class="['tone-badge', `tone-${deadlineTone(app.deadline)}`]">
              {{ dDay(app.deadline) }}
            </span>
            <div>
              <RouterLink :to="`/applications/${app.id}`">
                {{ app.company }} · {{ app.role }}
              </RouterLink>
              <div class="text-muted-cz small">
                {{ formatMonthDay(app.deadline) }} · {{ labelOf('status', app.status) }}
              </div>
            </div>
          </li>
        </ul>
        <p v-else class="text-muted-cz mb-0">다가오는 마감이 없어요.</p>
      </section>
    </div>
  </div>

  <div class="row g-4 mb-4">
    <div class="col-lg-6">
      <section class="panel tile action" aria-label="자소서 이어 쓰기">
        <span class="icon-box tone-green"><AppIcon name="note" /></span>
        <div class="flex-grow-1">
          <h2>자소서 이어 쓰기</h2>
          <p class="text-muted-cz small mb-0">지원 건별로 자소서를 이어서 작성해요.</p>
        </div>
        <RouterLink to="/essays" class="btn btn-outline-dark">
          이어 쓰기 <AppIcon name="chevron" />
        </RouterLink>
      </section>
    </div>
    <div class="col-lg-6">
      <section class="panel tile action" aria-label="AI 경험 추천">
        <span class="icon-box tone-yellow"><AppIcon name="wand" /></span>
        <div class="flex-grow-1">
          <h2>AI 경험 추천</h2>
          <p class="text-muted-cz small mb-0">자소서 문항에 쓸 경험을 추천받아요.</p>
        </div>
        <RouterLink to="/essays" class="btn btn-dark">
          경험 추천받기 <AppIcon name="chevron" />
        </RouterLink>
      </section>
    </div>
  </div>

  <RecommendationList
    :results="results"
    :logged-in="auth.isLoggedIn"
    :needs-profile="needsProfile"
    :loading="recommending"
    :error="recommendationError"
    return-to="/"
    @retry="recommend"
  />
</template>

<style scoped>
.hero {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 2rem 4rem;
  overflow: hidden;
  border-radius: var(--cz-radius);
  background: #f3f6ea;
}
.hero-text {
  position: relative;
}
.hero h1 {
  margin-bottom: 0.6rem;
  font-size: clamp(1.6rem, 3.6vw, 2.5rem);
  font-weight: 800;
}
.hero p {
  margin-bottom: 1.25rem;
  font-size: 1.1rem;
}
.hero .btn {
  --bs-btn-font-size: 1.1rem;
  --bs-btn-padding-x: 1.6rem;
  --bs-btn-padding-y: 0.6rem;
}
.hills {
  position: absolute;
  right: 0;
  bottom: 0;
  width: 42%;
  height: 100%;
  fill: #e4ecd5;
}
.mascot {
  position: relative;
  flex: 0 1 230px;
  min-width: 0;
}
.tile {
  display: flex;
  align-items: center;
  gap: 1.1rem;
  height: 100%;
}
.stat {
  color: inherit;
  text-decoration: none;
}
.stat:hover {
  border-color: var(--cz-primary);
}
.stat strong {
  font-size: 1.9rem;
  line-height: 1.2;
}
.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 1.25rem;
}
.section-head h2 {
  margin: 0;
  font-size: 1.35rem;
  font-weight: 800;
}
.more {
  display: inline-flex;
  align-items: center;
  gap: 0.15rem;
  flex-shrink: 0;
  font-size: 0.92rem;
  font-weight: 600;
  text-decoration: none;
}
.deadline {
  display: flex;
  align-items: flex-start;
  gap: 0.85rem;
  padding: 0.7rem 0;
  border-top: 1px solid var(--cz-line);
}
.deadline:last-child {
  padding-bottom: 0;
}
.deadline .tone-badge {
  min-width: 4rem;
  text-align: center;
}
.deadline a {
  color: inherit;
  font-weight: 600;
  text-decoration: none;
}
.deadline a:hover {
  text-decoration: underline;
}
.action h2 {
  margin-bottom: 0.25rem;
  font-size: 1.2rem;
  font-weight: 800;
}
.action .btn {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  flex-shrink: 0;
}

@media (max-width: 767.98px) {
  .hero {
    flex-direction: column;
    align-items: flex-start;
    padding: 1.5rem;
  }
  .hills {
    width: 100%;
    height: 45%;
  }
  .mascot {
    flex: none;
    align-self: flex-end;
    width: 130px;
  }
  .stat {
    flex-direction: column;
    gap: 0.6rem;
    padding: 1rem 0.5rem;
    font-size: 0.9rem;
    text-align: center;
  }
  .action {
    flex-wrap: wrap;
  }
  .action > div {
    flex-basis: 60%;
  }
  .action .btn {
    flex-basis: 100%;
    justify-content: center;
  }
}
</style>
