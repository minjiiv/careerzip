<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { fetchJobPostings } from '@/api/jobPostings'
import { useQuerySync } from '@/composables/useQuerySync'
import { useJobRecommendations } from '@/composables/useJobRecommendations'
import { useAuthStore } from '@/stores/auth'
import { parseError } from '@/utils/errors'
import { dDay, formatDate } from '@/utils/date'
import RecommendationList from '@/components/jobs/RecommendationList.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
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
let requestId = 0

async function load() {
  if (route.name !== 'jobs') return
  const current = ++requestId
  loading.value = true
  error.value = ''
  try {
    const { data } = await fetchJobPostings({ search: filters.q || undefined, page: filters.page })
    if (current !== requestId) return
    items.value = data.results
    count.value = data.count
  } catch (cause) {
    if (current !== requestId) return
    if (cause.response?.status === 404 && filters.page !== '1') return apply({ page: '1' })
    error.value = parseError(cause).message
  } finally {
    if (current === requestId) loading.value = false
  }
}
watch(() => route.query, load, { immediate: true })
watch(
  () => filters.q,
  (q) => {
    searchText.value = q
  },
)
</script>

<template>
  <h1 class="page-title mb-4">
    채용공고<small>{{ count }}건</small>
  </h1>
  <RecommendationList
    :results="results"
    :logged-in="auth.isLoggedIn"
    :needs-profile="needsProfile"
    :loading="recommending"
    :error="recommendationError"
    @retry="recommend"
  />
  <form
    class="d-flex gap-2 mb-4"
    role="search"
    @submit.prevent="apply({ q: searchText.trim(), page: '1' })"
  >
    <input
      v-model="searchText"
      class="form-control"
      type="search"
      aria-label="공고 검색"
      placeholder="제목·기관·직종·지역 검색"
    />
    <button class="btn btn-dark text-nowrap" type="submit">검색</button>
  </form>
  <LoadingSkeleton v-if="loading" />
  <div v-else-if="error" class="panel" role="alert">
    <p>{{ error }}</p>
    <button class="btn btn-outline-dark" @click="load">다시 시도</button>
  </div>
  <EmptyState
    v-else-if="!items.length && filters.q"
    message="조건에 맞는 공고가 없어요."
    action-label="검색 초기화"
    @action="apply({ q: '', page: '1' })"
  />
  <EmptyState v-else-if="!items.length" message="등록된 채용공고가 없어요." />
  <template v-else>
    <div class="row g-3">
      <div v-for="job in items" :key="job.id" class="col-md-6">
        <article class="panel h-100">
          <p class="small text-muted-cz mb-1">{{ job.organization }}</p>
          <h2 class="h5">
            <RouterLink :to="`/jobs/${job.id}`">{{ job.title }}</RouterLink>
          </h2>
          <p class="small mb-2">
            {{ job.job_category || '직종 미기재' }} · {{ job.region || '지역 미기재' }} ·
            {{ job.career || '경력 미기재' }}
          </p>
          <p class="small mb-0">
            마감: {{ formatDate(job.deadline) || '미기재' }}
            <span v-if="job.deadline">({{ dDay(job.deadline) }})</span>
          </p>
        </article>
      </div>
    </div>
    <PaginationBar
      :page="Number(filters.page)"
      :count="count"
      @change="(page) => apply({ page: String(page) })"
    />
  </template>
</template>
