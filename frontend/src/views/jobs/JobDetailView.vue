<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { fetchJobPosting } from '@/api/jobPostings'
import { createApplication } from '@/api/applications'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { parseError } from '@/utils/errors'
import { dDay, deadlineTone, formatDate } from '@/utils/date'
import { httpUrl } from '@/utils/urls'
import ApplicationForm from '@/components/applications/ApplicationForm.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const toast = useToastStore()
const job = ref(null)
const loading = ref(true)
const error = ref('')
const adding = ref(false)
const busy = ref(false)
const errors = ref({})
const sourceUrl = computed(() => httpUrl(job.value?.source_url))
let requestId = 0

async function load() {
  if (route.name !== 'job-detail') return
  const current = ++requestId
  loading.value = true
  error.value = ''
  job.value = null
  adding.value = false
  try {
    const { data } = await fetchJobPosting(route.params.id)
    if (current === requestId) job.value = data
  } catch (cause) {
    if (current === requestId) error.value = parseError(cause).message
  } finally {
    if (current === requestId) loading.value = false
  }
}
watch(() => route.params.id, load, { immediate: true })

async function addApplication(payload) {
  busy.value = true
  errors.value = {}
  try {
    const { data } = await createApplication({ ...payload, job_posting_id: job.value.id })
    toast.success('지원 관리에 추가했어요.')
    router.push({ name: 'application-detail', params: { id: data.id } })
  } catch (cause) {
    const parsed = parseError(cause)
    errors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <RouterLink to="/jobs" class="back-link narrow d-block">← 채용공고</RouterLink>
  <LoadingSkeleton v-if="loading" class="mt-3" />
  <div v-else-if="error" class="panel mt-3" role="alert">
    <p>{{ error }}</p>
    <button class="btn btn-outline-dark" @click="load">다시 시도</button>
  </div>
  <article v-else-if="job" class="panel narrow mt-3">
    <div class="d-flex justify-content-between align-items-center gap-2 mb-2">
      <span class="text-muted-cz">{{ job.organization }}</span>
      <span v-if="job.deadline" :class="['tone-badge', `tone-${deadlineTone(job.deadline)}`]">{{
        dDay(job.deadline)
      }}</span>
    </div>
    <h1 class="page-title mb-3">{{ job.title }}</h1>
    <dl class="info-list mb-4">
      <dt>직종</dt>
      <dd>{{ job.job_category || '미기재' }}</dd>
      <dt>근무 지역</dt>
      <dd>{{ job.region || '미기재' }}</dd>
      <dt>경력</dt>
      <dd>{{ job.career || '미기재' }}</dd>
      <dt>접수 시작</dt>
      <dd>{{ formatDate(job.open_date) || '미기재' }}</dd>
      <dt>마감</dt>
      <dd>
        {{ formatDate(job.deadline) || '미기재' }}
      </dd>
    </dl>
    <div class="d-flex gap-2 flex-wrap mb-3">
      <a
        v-if="sourceUrl"
        :href="sourceUrl"
        target="_blank"
        rel="noopener noreferrer"
        class="btn btn-outline-dark"
        >공고 원문 보기 ↗</a
      >
      <button v-if="auth.isLoggedIn && !adding" class="btn btn-dark" @click="adding = true">
        지원 관리에 추가
      </button>
      <RouterLink
        v-else-if="!auth.isLoggedIn"
        :to="{ name: 'login', query: { redirect: route.fullPath } }"
        class="btn btn-dark"
        >로그인 후 지원 관리에 추가</RouterLink
      >
    </div>
    <template v-if="adding && auth.isLoggedIn">
      <h2 class="h5 fw-bold border-top pt-4 mt-4 mb-3">지원 정보 확인</h2>
      <ApplicationForm
        :initial="{
          company: job.organization,
          role: job.job_category,
          posting_url: sourceUrl,
          deadline: job.deadline,
        }"
        :busy="busy"
        :errors="errors"
        @submit="addApplication"
        @cancel="adding = false"
      />
    </template>
  </article>
</template>
