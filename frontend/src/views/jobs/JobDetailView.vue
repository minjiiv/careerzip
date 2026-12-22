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
import JobBookmarkButton from '@/components/jobs/JobBookmarkButton.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const toast = useToastStore()
const job = ref(null)
const loading = ref(true)
const error = ref('')
const adding = computed(() => route.query.apply === '1')
const fromSaved = computed(() => route.query.saved === '1')
const backTo = computed(() => (fromSaved.value ? '/jobs?saved=1' : '/jobs'))
const backLabel = computed(() => (fromSaved.value ? '관심 공고' : '채용공고'))
const busy = ref(false)
const errors = ref({})
const sourceUrl = computed(() => httpUrl(job.value?.source_url))
const facts = computed(() => [
  { label: '직종', value: job.value.job_category },
  { label: '근무 지역', value: job.value.region },
  { label: '경력', value: job.value.career },
  { label: '접수 시작', value: formatDate(job.value.open_date) },
  { label: '마감', value: formatDate(job.value.deadline) },
])
let requestId = 0

async function load() {
  if (route.name !== 'job-detail') return
  const current = ++requestId
  loading.value = true
  error.value = ''
  job.value = null
  errors.value = {}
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

function setAdding(open) {
  errors.value = {}
  return router.replace({ query: { ...route.query, apply: open ? '1' : undefined } })
}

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
  <LoadingSkeleton v-if="loading" />
  <template v-else-if="error">
    <RouterLink :to="backTo" class="back-link">← {{ backLabel }}</RouterLink>
    <div class="panel mt-3" role="alert">
      <p>{{ error }}</p>
      <button class="btn btn-outline-dark" @click="load">다시 시도</button>
    </div>
  </template>
  <article v-else-if="job">
    <PageBanner
      :title="job.title"
      :tone="job.status === 'closed' ? 'gray' : deadlineTone(job.deadline)"
      :back-to="backTo"
      :back-label="backLabel"
    >
      <template #eyebrow
        ><strong>{{ job.organization }}</strong></template
      >
      <template v-if="job.deadline" #art>
        <span class="big-day">{{ job.status === 'closed' ? '마감' : dDay(job.deadline) }}</span>
      </template>
      <div class="d-flex gap-2 flex-wrap">
        <a
          v-if="sourceUrl"
          :href="sourceUrl"
          target="_blank"
          rel="noopener noreferrer"
          class="btn btn-outline-dark btn-lg"
          >공고 원문 보기 ↗</a
        >
        <button
          v-if="auth.isLoggedIn && !adding"
          class="btn btn-dark btn-lg"
          @click="setAdding(true)"
        >
          지원 관리에 추가
        </button>
        <RouterLink
          v-else-if="!auth.isLoggedIn"
          :to="{ name: 'login', query: { redirect: route.fullPath } }"
          class="btn btn-dark btn-lg"
          >로그인 후 지원 관리에 추가</RouterLink
        >
        <JobBookmarkButton
          :job-id="job.id"
          :bookmarked="job.is_bookmarked"
          @change="job.is_bookmarked = $event"
        />
      </div>
    </PageBanner>

    <section v-if="adding && auth.isLoggedIn" class="panel narrow mb-4">
      <h2 class="h5 fw-bold mb-3">지원 정보 확인</h2>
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
        @cancel="setAdding(false)"
      />
    </section>

    <dl class="tiles">
      <div v-for="fact in facts" :key="fact.label" class="panel">
        <dt>{{ fact.label }}</dt>
        <dd>{{ fact.value || '미기재' }}</dd>
      </div>
    </dl>
  </article>
</template>

<style scoped>
.tiles {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(9.5rem, 1fr));
  gap: 1rem;
  margin: 0;
}
.tiles dt {
  color: var(--cz-muted);
  font-size: 0.9rem;
  font-weight: 500;
}
.tiles dd {
  margin: 0.35rem 0 0;
  font-size: 1.15rem;
  font-weight: 700;
  overflow-wrap: anywhere;
}
</style>
