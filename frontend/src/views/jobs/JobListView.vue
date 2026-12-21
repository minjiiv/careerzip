<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { fetchJobPostings, fetchJobRefreshStatus, refreshJobPostings } from '@/api/jobPostings'
import { useQuerySync } from '@/composables/useQuerySync'
import { useJobRecommendations } from '@/composables/useJobRecommendations'
import { useAuthStore } from '@/stores/auth'
import { parseError } from '@/utils/errors'
import { dDay, deadlineTone, formatDate } from '@/utils/date'
import RecommendationList from '@/components/jobs/RecommendationList.vue'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import PaginationBar from '@/components/common/PaginationBar.vue'

const route = useRoute()
const auth = useAuthStore()
const { state: filters, apply } = useQuerySync({ q: '', page: '1' })
const {
  results,
  needsProfile,
  loading: recommending,
  error: recommendationError,
  load: recommend,
} = useJobRecommendations()
const searchText = ref(filters.q)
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
let asOf = null
let refreshing = false

async function load({ background = false, refreshRecommendations = false } = {}) {
  if (route.name !== 'jobs' || (background && (loading.value || refreshing))) return
  const current = ++requestId
  if (background) refreshing = true
  else {
    loading.value = true
    error.value = ''
  }
  try {
    const { data } = await fetchJobPostings({ search: filters.q || undefined, page: filters.page })
    if (current !== requestId) return
    const updated = asOf && (asOf !== data.as_of || lastSyncedAt.value !== data.last_synced_at)
    asOf = data.as_of
    lastSyncedAt.value = data.last_synced_at
    items.value = data.results
    count.value = data.count
    error.value = ''
    if (updated || refreshRecommendations) recommend({ background: true })
  } catch (cause) {
    if (current !== requestId) return
    if (cause.response?.status === 404 && filters.page !== '1') return apply({ page: '1' })
    if (!background) error.value = parseError(cause).message
  } finally {
    if (background) refreshing = false
    if (current === requestId) loading.value = false
  }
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
  () => load(),
  { immediate: true },
)
watch(
  () => filters.q,
  (q) => {
    searchText.value = q
  },
)
</script>

<template>
  <PageBanner
    title="채용공고"
    :count="count"
    description="제목·기관·직종·지역으로 찾고, 마음에 들면 지원 관리에 담아요."
    tone="yellow"
  >
    <form
      class="d-flex gap-2"
      role="search"
      @submit.prevent="apply({ q: searchText.trim(), page: '1' })"
    >
      <input
        v-model="searchText"
        class="form-control form-control-lg"
        type="search"
        aria-label="공고 검색"
        placeholder="제목·기관·직종·지역 검색"
      />
      <button class="btn btn-dark btn-lg text-nowrap" type="submit">검색</button>
    </form>
    <div class="small text-muted-cz mt-2" role="status">
      <p v-if="syncMessage" class="mb-0">{{ syncMessage }}</p>
      <p v-if="lastSyncLabel" class="mb-0">최근 잡알리오 갱신 {{ lastSyncLabel }} (한국 시간)</p>
    </div>
    <template #art><FolderArt item="job" /></template>
  </PageBanner>
  <!-- 검색 결과를 볼 때는 결과가 먼저 보이게 추천을 뺀다. -->
  <RecommendationList
    v-if="!filters.q"
    :results="results"
    :logged-in="auth.isLoggedIn"
    :needs-profile="needsProfile"
    :loading="recommending"
    :error="recommendationError"
    @retry="recommend"
  />
  <h2 class="section-title">{{ filters.q ? `‘${filters.q}’ 검색 결과` : '전체 공고' }}</h2>
  <LoadingSkeleton v-if="loading" />
  <div v-else-if="error" class="panel" role="alert">
    <p>{{ error }}</p>
    <button class="btn btn-outline-dark" @click="load()">다시 시도</button>
  </div>
  <EmptyState
    v-else-if="!items.length && filters.q"
    message="조건에 맞는 공고가 없어요."
    action-label="검색 초기화"
    @action="apply({ q: '', page: '1' })"
  />
  <EmptyState v-else-if="!items.length" message="등록된 채용공고가 없어요." />
  <template v-else>
    <div class="card-grid">
      <article
        v-for="job in items"
        :key="job.id"
        :class="[
          'job lift',
          `tone-${job.status === 'closed' ? 'gray' : deadlineTone(job.deadline)}`,
        ]"
      >
        <div class="job-top">
          <span class="organization">{{ job.organization }}</span>
          <span v-if="job.deadline" class="d-day">
            {{ job.status === 'closed' ? '마감' : dDay(job.deadline) }}
          </span>
        </div>
        <h3 class="h5 mb-3">
          <RouterLink :to="`/jobs/${job.id}`" class="title-link stretched-link">{{
            job.title
          }}</RouterLink>
        </h3>
        <div>
          <span class="chip">{{ job.job_category || '직종 미기재' }}</span>
          <span class="chip">{{ job.region || '지역 미기재' }}</span>
          <span class="chip">{{ job.career || '경력 미기재' }}</span>
        </div>
        <p class="small text-muted-cz mt-auto mb-0">
          마감: {{ formatDate(job.deadline) || '미기재' }}
        </p>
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
  font-size: 1.6rem;
  font-weight: 900;
}
</style>
