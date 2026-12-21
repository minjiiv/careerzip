<script setup>
import { onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { createStrategyReport, fetchStrategyReports } from '@/api/insights'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
import PaginationBar from '@/components/common/PaginationBar.vue'
import { STAGE } from '@/utils/constants'
import { formatDateTime } from '@/utils/date'
import { parseError } from '@/utils/errors'

const reports = ref([])
const count = ref(0)
const page = ref(1)
const loading = ref(true)
const generating = ref(false)
const listError = ref('')
const generateError = ref('')
const openedId = ref(null)

async function load(target = page.value) {
  loading.value = true
  listError.value = ''
  try {
    const { data } = await fetchStrategyReports({ page: target })
    reports.value = data.results
    count.value = data.count
    page.value = target
    if (!openedId.value) openedId.value = data.results[0]?.id
  } catch (cause) {
    listError.value = parseError(cause).message
  } finally {
    loading.value = false
  }
}

async function generate() {
  if (generating.value) return
  generating.value = true
  generateError.value = ''
  try {
    const { data } = await createStrategyReport()
    openedId.value = data.id
    await load(1)
  } catch (cause) {
    generateError.value = parseError(cause).message
  } finally {
    generating.value = false
  }
}

onMounted(() => load())
</script>

<template>
  <PageBanner
    title="AI 취업 전략 리포트"
    description="내 지원 기록을 바탕으로 다음에 준비할 일을 확인해요."
    back-to="/dashboard"
    back-label="대시보드"
    tone="green"
  >
    <button type="button" class="btn btn-dark" :disabled="generating" @click="generate">
      {{ generating ? '리포트 생성 중…' : '리포트 생성' }}
    </button>
    <template #art><FolderArt item="letter" /></template>
  </PageBanner>

  <p v-if="generateError" class="alert alert-danger" role="alert">{{ generateError }}</p>

  <section class="panel" aria-labelledby="strategy-reports-title">
    <h2 id="strategy-reports-title" class="h5 fw-bold">리포트 이력</h2>
    <LoadingSkeleton v-if="loading" />
    <div v-else-if="listError" class="alert alert-danger mb-0" role="alert">
      {{ listError }}
      <button class="btn btn-outline-dark btn-sm ms-2" type="button" @click="load()">
        다시 시도
      </button>
    </div>
    <p v-else-if="!reports.length" class="text-muted-cz mb-0">
      생성한 리포트가 없어요. <RouterLink :to="{ name: 'applications' }">지원 관리</RouterLink>에서
      기록을 추가한 뒤 리포트를 생성할 수 있어요.
    </p>
    <template v-else>
      <details
        v-for="report in reports"
        :key="report.id"
        :open="report.id === openedId"
        class="border-top py-3"
      >
        <summary class="fw-bold">
          <time :datetime="report.created_at">{{ formatDateTime(report.created_at) }}</time>
          <span class="ms-2 small text-muted-cz"
            >지원 {{ report.metrics.totals.applications }}건</span
          >
        </summary>
        <div class="row g-4 mt-1">
          <div class="col-md-7">
            <h3 class="h6 fw-bold">개선 우선순위</h3>
            <ol class="ps-4 mb-0">
              <li v-for="item in report.advice" :key="item.title" class="mb-3">
                <p class="fw-bold mb-1">{{ item.title }}</p>
                <p class="mb-1">{{ item.action }}</p>
                <small class="text-muted-cz">{{ item.evidence }}</small>
              </li>
            </ol>
          </div>
          <div class="col-md-5">
            <h3 class="h6 fw-bold">생성 시점의 전형 결과</h3>
            <dl class="mb-0">
              <div
                v-for="{ value, label } in STAGE"
                :key="value"
                class="d-flex justify-content-between gap-2"
              >
                <dt>{{ label }}</dt>
                <dd v-if="report.metrics.stage_rates[value].decided">
                  합격 {{ report.metrics.stage_rates[value].passed }}/{{
                    report.metrics.stage_rates[value].decided
                  }}건
                </dd>
                <dd v-else class="text-muted-cz">확정 결과 없음</dd>
              </div>
            </dl>
          </div>
        </div>
      </details>
      <PaginationBar v-if="!generating" :page="page" :count="count" @change="load" />
    </template>
  </section>
</template>
