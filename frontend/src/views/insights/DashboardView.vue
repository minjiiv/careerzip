<script setup>
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { fetchDashboard } from '@/api/insights'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
import { APPLICATION_STATUS, STAGE, labelOf } from '@/utils/constants'
import { formatMonthDay } from '@/utils/date'
import { parseError } from '@/utils/errors'

const data = ref(null)
const loading = ref(true)
const error = ref('')

async function load() {
  loading.value = true
  error.value = ''
  try {
    const response = await fetchDashboard()
    data.value = response.data
  } catch (cause) {
    error.value = parseError(cause).message
  } finally {
    loading.value = false
  }
}

onMounted(load)

const featuredRates = [
  { stage: 'document', label: '서류 합격률', tone: 'yellow' },
  { stage: 'interview', label: '면접 합격률', tone: 'pink' },
]
const passPercent = ({ passed, decided }) => Math.round((passed / decided) * 100)

const groups = computed(() => {
  if (!data.value) return []
  const { stage_counts, role_counts, skills, experience_usage } = data.value
  return [
    {
      id: 'stages',
      title: '현재 전형 현황',
      empty: '등록한 지원 기록이 없어요.',
      items: APPLICATION_STATUS.filter(({ value }) => stage_counts[value]).map(
        ({ value, label }) => ({
          id: value,
          label,
          count: stage_counts[value],
          to: { name: 'applications', query: { status: value } },
        }),
      ),
    },
    {
      id: 'roles',
      title: '지원 직무',
      empty: '등록한 지원 직무가 없어요.',
      items: role_counts.map(({ role, count }) => ({ id: role, label: role, count })),
    },
    {
      id: 'skills',
      title: '경험 역량',
      empty: '저장된 STAR 분석에 역량이 있으면 여기에 표시돼요.',
      items: skills.map(({ name, count }) => ({ id: name, label: name, count })),
    },
    {
      id: 'usage',
      title: '자소서 경험 활용',
      empty: '자소서 문항에 사용 경험을 저장하면 여기에 표시돼요.',
      items: experience_usage.map(({ experience_id, title, count }) => ({
        id: experience_id,
        label: title,
        count,
        to: { name: 'experience-detail', params: { id: experience_id } },
      })),
    },
  ].map((group) => ({
    ...group,
    max: group.items.reduce((max, item) => Math.max(max, item.count), 1),
  }))
})
</script>

<template>
  <PageBanner
    title="취업 활동 대시보드"
    description="지원 현황과 전형 결과를 한눈에 확인해요."
    tone="green"
  >
    <div class="d-flex flex-wrap gap-2">
      <RouterLink class="btn btn-outline-dark" :to="{ name: 'applications' }">
        지원 관리 열기
      </RouterLink>
      <RouterLink class="btn btn-dark" :to="{ name: 'reports' }">AI 전략 리포트</RouterLink>
    </div>
    <template #art><FolderArt item="chart" /></template>
  </PageBanner>

  <LoadingSkeleton v-if="loading" />
  <div v-else-if="error" class="panel" role="alert">
    <p>{{ error }}</p>
    <button type="button" class="btn btn-outline-dark" @click="load">다시 시도</button>
  </div>
  <template v-else-if="data">
    <dl class="summary">
      <div class="panel tone-blue">
        <dt>전체 지원</dt>
        <dd>{{ data.totals.applications }}건</dd>
      </div>
      <div class="panel tone-green">
        <dt>전형 진행 중</dt>
        <dd>{{ data.totals.in_progress }}건</dd>
      </div>
      <div
        v-for="{ stage, label, tone } in featuredRates"
        :key="stage"
        :class="['panel', 'tone-' + tone]"
      >
        <dt>{{ label }}</dt>
        <dd v-if="data.stage_rates[stage].decided">
          {{ passPercent(data.stage_rates[stage]) }}%
          <small
            >{{ data.stage_rates[stage].passed }}/{{ data.stage_rates[stage].decided }}건</small
          >
        </dd>
        <dd v-else class="small-value">확정 결과 없음</dd>
      </div>
    </dl>

    <div class="dashboard-grid">
      <section class="panel" aria-labelledby="upcoming-title">
        <h2 id="upcoming-title" class="h5 fw-bold">7일 이내 마감</h2>
        <p v-if="!data.upcoming.length" class="text-muted-cz mb-0">
          7일 이내 마감하는 지원이 없어요.
        </p>
        <ul v-else class="list-unstyled mb-0">
          <li v-for="application in data.upcoming" :key="application.id" class="data-row">
            <RouterLink
              class="title-link"
              :to="{ name: 'application-detail', params: { id: application.id } }"
            >
              {{ application.company }} · {{ application.role }}
            </RouterLink>
            <small class="text-muted-cz">
              {{ formatMonthDay(application.deadline) }} ·
              {{ labelOf('status', application.status) }}
            </small>
          </li>
        </ul>
      </section>

      <section class="panel" aria-labelledby="rates-title">
        <h2 id="rates-title" class="h5 fw-bold">전형별 합격 기록</h2>
        <p class="small text-muted-cz">합격률은 합격·불합격이 기록된 전형으로 계산해요.</p>
        <dl class="mb-0">
          <div v-for="{ value, label } in STAGE" :key="value" class="data-row">
            <dt>{{ label }}</dt>
            <dd v-if="data.stage_rates[value].decided" class="mb-0">
              {{ data.stage_rates[value].passed }}/{{ data.stage_rates[value].decided }}건
              <span class="text-muted-cz"> ({{ passPercent(data.stage_rates[value]) }}%) </span>
            </dd>
            <dd v-else class="mb-0 text-muted-cz">확정 결과 없음</dd>
          </div>
        </dl>
      </section>

      <section
        v-for="group in groups"
        :key="group.id"
        class="panel"
        :aria-labelledby="group.id + '-title'"
      >
        <h2 :id="group.id + '-title'" class="h5 fw-bold">{{ group.title }}</h2>
        <p v-if="!group.items.length" class="text-muted-cz mb-0">{{ group.empty }}</p>
        <ul v-else class="list-unstyled mb-0">
          <li v-for="item in group.items" :key="item.id" class="bar-row tone-green">
            <div class="data-row">
              <RouterLink v-if="item.to" class="title-link" :to="item.to">
                {{ item.label }}
              </RouterLink>
              <span v-else>{{ item.label }}</span>
              <span>{{ item.count }}건</span>
            </div>
            <div class="bar-track" aria-hidden="true">
              <div :style="{ width: (item.count / group.max) * 100 + '%' }"></div>
            </div>
          </li>
        </ul>
      </section>
    </div>
  </template>
</template>

<style scoped>
.summary,
.dashboard-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
}
.summary {
  margin-bottom: 1.25rem;
}
.summary .panel {
  background: var(--tone-soft);
}
.summary dd {
  margin: 0.35rem 0 0;
  color: var(--tone-ink);
  font: 700 clamp(1.35rem, 3vw, 2.2rem) var(--cz-title-font);
}
.summary dd.small-value,
.summary dd small {
  font-size: 0.95rem;
}
.data-row {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.2rem 1rem;
  padding: 0.45rem 0;
  overflow-wrap: anywhere;
}
.bar-row {
  margin-bottom: 0.5rem;
}
.bar-track {
  overflow: hidden;
  height: 0.45rem;
  border-radius: 1rem;
  background: var(--cz-soft);
}
.bar-track > div {
  height: 100%;
  border-radius: inherit;
  background: var(--tone-ink);
}
@media (min-width: 992px) {
  .summary {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}
@media (max-width: 575.98px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}
</style>
