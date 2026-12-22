<script setup>
import { computed, onMounted, onUnmounted, reactive, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { fetchJobPostings, fetchJobRefreshStatus, refreshJobPostings } from '@/api/jobPostings'
import { useJobRecommendations } from '@/composables/useJobRecommendations'
import { useAuthStore } from '@/stores/auth'
import { parseError } from '@/utils/errors'
import { formatDate } from '@/utils/date'
import JobBookmarkButton from '@/components/jobs/JobBookmarkButton.vue'
import RecommendationList from '@/components/jobs/RecommendationList.vue'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import PaginationBar from '@/components/common/PaginationBar.vue'

const route = useRoute()
const auth = useAuthStore()
const router = useRouter()
const defaults = {
  q: '',
  status: '',
  region: '',
  career: '',
  job_category: '',
  saved: '',
  page: '1',
}
const statusLabels = {
  upcoming: '접수 예정',
  open: '접수 중',
  closed: '마감',
  unknown: '상태 미상',
}
const regions = [
  '서울',
  '부산',
  '대구',
  '인천',
  '광주',
  '대전',
  '울산',
  '세종',
  '경기',
  '강원',
  '충북',
  '충남',
  '전북',
  '전남',
  '경북',
  '경남',
  '제주',
  '해외',
]
const textFields = [
  { key: 'career', label: '경력', example: '예: 신입' },
  { key: 'job_category', label: '직종', example: '예: 개발' },
]
function normalize(query) {
  const value = { ...defaults }
  for (const key of Object.keys(defaults)) {
    if (typeof query[key] === 'string') value[key] = query[key].trim()
  }
  if (!Object.hasOwn(statusLabels, value.status)) value.status = ''
  if (value.saved !== '1') value.saved = ''
  if (!/^[1-9]\d*$/.test(value.page) || !Number.isSafeInteger(Number(value.page))) value.page = '1'
  return value
}
const filters = computed(() => normalize(route.query))
const draft = reactive({ ...filters.value })
const savedOnly = computed(() => filters.value.saved === '1')
const savedGuest = computed(() => savedOnly.value && !auth.isLoggedIn)
const hasConditions = computed(() =>
  ['q', 'status', 'region', 'career', 'job_category'].some((key) => filters.value[key]),
)
function queryFor(value) {
  return Object.fromEntries(Object.entries(value).filter(([key, entry]) => entry !== defaults[key]))
}
function apply(patch) {
  return router.push({ query: queryFor(normalize({ ...filters.value, ...patch })) })
}
function submitFilters() {
  const next = normalize({ ...draft, page: '1' })
  Object.assign(draft, next)
  if (JSON.stringify(next) === JSON.stringify(filters.value)) load()
  else apply(next)
}
function resetFilters() {
  const next = { ...defaults, saved: filters.value.saved }
  Object.assign(draft, next)
  if (JSON.stringify(filters.value) === JSON.stringify(next)) load()
  else apply(next)
}
const asOf = ref(null)
function daysRemaining(job) {
  if (!asOf.value || !job.deadline) return null
  return Math.round((Date.parse(job.deadline) - Date.parse(asOf.value)) / 86400000)
}
function countdown(job) {
  if (job.status !== 'open') return statusLabels[job.status] || statusLabels.unknown
  const days = daysRemaining(job)
  return days === null || days < 0 ? statusLabels.open : days === 0 ? 'D-Day' : `D-${days}`
}
function jobTone(job) {
  if (job.status !== 'open') return job.status === 'upcoming' ? 'yellow' : 'gray'
  const days = daysRemaining(job)
  return days === null || days < 0 ? 'gray' : days <= 3 ? 'pink' : days <= 7 ? 'yellow' : 'green'
}
const {
  results,
  needsProfile,
  loading: recommending,
  error: recommendationError,
  load: recommend,
} = useJobRecommendations()
const items = ref([])
const count = ref(0)
const loading = ref(true)
const error = ref('')
const lastSyncedAt = ref(null)
const syncStatus = ref('')
const syncMessage = computed(
  () =>
    ({
      pending: '최신 채용공고 확인 중…',
      updated: '잡알리오 갱신 완료',
      recent: '최근 갱신한 공고를 불러왔어요.',
      unavailable: '새 공고를 확인하지 못해 기존 목록을 표시하고 있어요.',
    })[syncStatus.value] || '',
)
const lastSyncLabel = computed(() =>
  lastSyncedAt.value
    ? new Intl.DateTimeFormat('ko-KR', {
        dateStyle: 'medium',
        timeStyle: 'short',
        timeZone: 'Asia/Seoul',
      }).format(new Date(lastSyncedAt.value))
    : '',
)
let requestId = 0
let polling
let syncPolling
let active = true
let refreshing = false

async function load({ background = false, refreshRecommendations = false } = {}) {
  if (route.name !== 'jobs' || (background && (loading.value || refreshing))) return
  const current = ++requestId
  if (savedGuest.value) {
    items.value = []
    count.value = 0
    loading.value = false
    error.value = ''
    return
  }
  if (background) refreshing = true
  else {
    loading.value = true
    error.value = ''
  }
  try {
    const { q, ...conditions } = filters.value
    const params = Object.fromEntries(
      Object.entries({ ...conditions, search: q }).filter(([, value]) => value !== ''),
    )
    const { data } = await fetchJobPostings(params)
    if (current !== requestId) return
    const updated =
      asOf.value && (asOf.value !== data.as_of || lastSyncedAt.value !== data.last_synced_at)
    asOf.value = data.as_of
    lastSyncedAt.value = data.last_synced_at
    items.value = data.results
    count.value = data.count
    error.value = ''
    if (updated || refreshRecommendations) recommend({ background: true })
  } catch (cause) {
    if (current !== requestId) return
    if (cause.response?.status === 404 && filters.value.page !== '1') return apply({ page: '1' })
    if (!background) error.value = parseError(cause).message
  } finally {
    if (background) refreshing = false
    if (current === requestId) loading.value = false
  }
}

function updateBookmark(jobId, bookmarked) {
  const job = items.value.find((item) => item.id === jobId)
  if (job) job.is_bookmarked = bookmarked
  if (savedOnly.value || refreshing) load()
}

function refreshVisibleJobs() {
  if (!document.hidden) load({ background: true })
}

function finishSync(data, updated) {
  if (!active) return
  syncStatus.value = updated ? 'updated' : data.status
  if (data.last_synced_at) lastSyncedAt.value = data.last_synced_at
  if (updated || data.status === 'recent') load({ refreshRecommendations: updated })
}

function checkPendingSync(previous, expiresAt) {
  syncPolling = window.setTimeout(async () => {
    try {
      const { data } = await fetchJobRefreshStatus()
      if (!active) return
      if (data.status === 'pending' && Date.now() < expiresAt) {
        checkPendingSync(previous, expiresAt)
      } else if (data.status === 'pending') {
        finishSync({ status: 'unavailable' }, false)
      } else {
        finishSync(data, !!data.last_synced_at && previous !== data.last_synced_at)
      }
    } catch {
      finishSync({ status: 'unavailable' }, false)
    }
  }, 1_500)
}

async function syncJobs() {
  syncStatus.value = 'pending'
  try {
    const { data } = await refreshJobPostings()
    if (!active) return
    if (data.status === 'pending') checkPendingSync(data.last_synced_at, Date.now() + 150_000)
    else finishSync(data, data.status === 'updated')
  } catch {
    finishSync({ status: 'unavailable' }, false)
  }
}

onMounted(() => {
  syncJobs()
  polling = window.setInterval(refreshVisibleJobs, 60_000)
  document.addEventListener('visibilitychange', refreshVisibleJobs)
})
onUnmounted(() => {
  active = false
  window.clearInterval(polling)
  window.clearTimeout(syncPolling)
  document.removeEventListener('visibilitychange', refreshVisibleJobs)
  requestId += 1
})
watch(
  () => route.query,
  () => {
    if (route.name !== 'jobs') return
    const canonical = queryFor(filters.value)
    // Query order has no meaning to Vue Router; compare values before replacing.
    if (
      Object.keys(route.query).length !== Object.keys(canonical).length ||
      Object.entries(canonical).some(([key, value]) => route.query[key] !== value)
    ) {
      router.replace({ query: canonical })
      return
    }
    Object.assign(draft, filters.value)
    load()
  },
  { immediate: true },
)
</script>

<template>
  <PageBanner
    title="채용공고"
    :count="savedGuest ? null : count"
    description="제목·기관·직종·지역으로 찾고, 마음에 들면 지원 관리에 담아요."
    tone="yellow"
  >
    <nav class="d-flex gap-2 mb-3" aria-label="공고 목록 보기">
      <RouterLink
        to="/jobs"
        class="btn btn-sm"
        :class="savedOnly ? 'btn-outline-dark' : 'btn-dark'"
        :aria-current="savedOnly ? undefined : 'page'"
      >
        전체 공고
      </RouterLink>
      <RouterLink
        :to="{ name: 'jobs', query: { saved: '1' } }"
        class="btn btn-sm"
        :class="savedOnly ? 'btn-dark' : 'btn-outline-dark'"
        :aria-current="savedOnly ? 'page' : undefined"
      >
        관심 공고
      </RouterLink>
    </nav>
    <form v-if="!savedGuest" class="job-filters" role="search" @submit.prevent="submitFilters">
      <div class="search-field">
        <label for="job-search" class="form-label">공고 검색</label>
        <input
          id="job-search"
          v-model="draft.q"
          class="form-control"
          type="search"
          placeholder="제목·기관·직종·지역 검색"
        />
      </div>
      <div class="filter-grid">
        <div>
          <label for="job-status" class="form-label">상태</label>
          <select id="job-status" v-model="draft.status" class="form-select">
            <option value="">전체</option>
            <option v-for="(label, value) in statusLabels" :key="value" :value="value">
              {{ label }}
            </option>
          </select>
        </div>
        <div>
          <label for="job-region" class="form-label">지역</label>
          <select id="job-region" v-model="draft.region" class="form-select">
            <option value="">전체</option>
            <option
              v-if="filters.region && !regions.includes(filters.region)"
              :value="filters.region"
            >
              {{ filters.region }}
            </option>
            <option v-for="region in regions" :key="region" :value="region">{{ region }}</option>
          </select>
        </div>
        <div v-for="field in textFields" :key="field.key">
          <label :for="`job-${field.key}`" class="form-label">{{ field.label }}</label>
          <input
            :id="`job-${field.key}`"
            v-model="draft[field.key]"
            class="form-control"
            type="text"
            :placeholder="field.example"
            aria-describedby="job-filter-help"
          />
        </div>
      </div>
      <p id="job-filter-help" class="small text-muted-cz mb-0">
        경력·직종은 입력한 단어가 포함된 공고를 찾아요. 조건을 바꾼 뒤 검색을 눌러 적용하세요.
      </p>
      <div class="d-flex gap-2 flex-wrap">
        <button class="btn btn-dark" type="submit">검색</button>
        <button class="btn btn-outline-dark" type="button" @click="resetFilters">
          전체 초기화
        </button>
      </div>
    </form>
    <div class="small text-muted-cz mt-2" role="status">
      <p v-if="syncMessage" class="mb-0">{{ syncMessage }}</p>
      <p v-if="lastSyncLabel" class="mb-0">최근 잡알리오 갱신 {{ lastSyncLabel }} (한국 시간)</p>
    </div>
    <template #art><FolderArt item="job" /></template>
  </PageBanner>
  <!-- 검색 결과를 볼 때는 결과가 먼저 보이게 추천을 뺀다. -->
  <RecommendationList
    v-if="!savedOnly && !hasConditions"
    :results="results"
    :logged-in="auth.isLoggedIn"
    :needs-profile="needsProfile"
    :loading="recommending"
    :error="recommendationError"
    @retry="recommend"
  />
  <h2 class="section-title">
    {{
      filters.q
        ? `‘${filters.q}’ 검색 결과`
        : hasConditions
          ? '조건에 맞는 공고'
          : savedOnly
            ? '저장한 공고'
            : '전체 공고'
    }}
  </h2>
  <EmptyState
    v-if="savedGuest"
    message="로그인하면 저장한 관심 공고를 볼 수 있어요."
    action-label="로그인"
    @action="router.push({ name: 'login', query: { redirect: route.fullPath } })"
  />
  <LoadingSkeleton v-else-if="loading" />
  <div v-else-if="error" class="panel" role="alert">
    <p>{{ error }}</p>
    <button class="btn btn-outline-dark" @click="load()">다시 시도</button>
  </div>
  <EmptyState
    v-else-if="!items.length && hasConditions"
    message="조건에 맞는 공고가 없어요."
    action-label="필터 초기화"
    @action="resetFilters"
  />
  <EmptyState
    v-else-if="!items.length && savedOnly"
    message="저장한 관심 공고가 없어요. 관심 있는 공고에 별표를 눌러 보세요."
    action-label="전체 공고 보기"
    @action="router.push({ name: 'jobs' })"
  />
  <EmptyState v-else-if="!items.length" message="등록된 채용공고가 없어요." />
  <template v-else>
    <div class="card-grid">
      <article v-for="job in items" :key="job.id" :class="['job lift', `tone-${jobTone(job)}`]">
        <div class="job-top">
          <span class="organization">{{ job.organization }}</span>
          <span class="d-day">
            {{ countdown(job) }}
          </span>
        </div>
        <h3 class="h5 mb-3">
          <RouterLink
            :to="{
              name: 'job-detail',
              params: { id: job.id },
              query: savedOnly ? { saved: '1' } : {},
            }"
            class="title-link stretched-link"
          >
            {{ job.title }}
          </RouterLink>
        </h3>
        <div>
          <span class="chip">{{ statusLabels[job.status] || statusLabels.unknown }}</span>
          <span class="chip">{{ job.job_category || '직종 미기재' }}</span>
          <span class="chip">{{ job.region || '지역 미기재' }}</span>
          <span class="chip">{{ job.career || '경력 미기재' }}</span>
        </div>
        <div class="d-flex flex-wrap gap-2 align-items-center justify-content-between mt-auto pt-2">
          <p class="small text-muted-cz mb-0">마감: {{ formatDate(job.deadline) || '미기재' }}</p>
          <div class="d-flex flex-wrap gap-2">
            <RouterLink
              v-if="savedOnly"
              :to="{
                name: 'job-detail',
                params: { id: job.id },
                query: { saved: '1', apply: '1' },
              }"
              class="btn btn-outline-dark btn-sm position-relative z-2"
            >
              지원 관리에 추가
            </RouterLink>
            <JobBookmarkButton
              :job-id="job.id"
              :bookmarked="job.is_bookmarked"
              class="position-relative z-2"
              compact
              @change="updateBookmark(job.id, $event)"
            />
          </div>
        </div>
      </article>
    </div>
    <PaginationBar
      :page="Number(filters.page)"
      :count="count"
      @change="(page) => apply({ page: String(page) })"
    />
  </template>
</template>

<style scoped>
.job-filters {
  display: grid;
  gap: 0.85rem;
}
.filter-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
}
.form-label {
  font-weight: 700;
}
@media (max-width: 399.98px) {
  .filter-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
.job {
  position: relative;
  display: flex;
  flex-direction: column;
  min-height: 13rem;
  padding: 0 1.2rem 1.1rem;
  overflow: hidden;
  border: 1px solid var(--cz-line);
  border-radius: var(--cz-radius);
  background: #fff;
}
.job-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  min-height: 4rem;
  margin: 0 -1.2rem 1rem;
  padding: 0.6rem 1.2rem;
  background: linear-gradient(120deg, var(--tone-bg), var(--tone-fill));
}
.organization {
  color: var(--tone-ink);
  font-weight: 700;
  overflow-wrap: anywhere;
}
.d-day {
  font-family: var(--cz-title-font);
  flex-shrink: 0;
  color: var(--tone-ink);
  font-size: 1.2rem;
  font-weight: 900;
}
</style>
