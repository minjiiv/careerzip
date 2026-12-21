<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { createExperience, fetchExperiences } from '@/api/experiences'
import { useQuerySync } from '@/composables/useQuerySync'
import { useToastStore } from '@/stores/toast'
import { EXPERIENCE_CATEGORY } from '@/utils/constants'
import { parseError } from '@/utils/errors'
import ExperienceCard from '@/components/experiences/ExperienceCard.vue'
import ExperienceForm from '@/components/experiences/ExperienceForm.vue'
import EmptyState from '@/components/common/EmptyState.vue'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
import PaginationBar from '@/components/common/PaginationBar.vue'

const route = useRoute()
const router = useRouter()
const toast = useToastStore()
const { state: filters, apply } = useQuerySync({ q: '', category: '', competency: '', page: '1' })

const items = ref([])
const count = ref(0)
const loading = ref(true)
const searchText = ref(filters.q)
const competencyText = ref(filters.competency)

const showForm = ref(false)
const formKey = ref(0)
const formBusy = ref(false)
const formErrors = ref({})

async function load() {
  loading.value = true
  try {
    const params = { page: filters.page }
    if (filters.q) params.q = filters.q
    if (filters.category) params.category = filters.category
    if (filters.competency) params.competency = filters.competency
    const { data } = await fetchExperiences(params)
    items.value = data.results
    count.value = data.count
  } catch (error) {
    // 범위를 벗어난 페이지(404)면 첫 페이지로 돌아간다.
    if (error.response?.status === 404 && filters.page !== '1') return apply({ page: '1' })
    toast.error(parseError(error).message)
  } finally {
    loading.value = false
  }
}

watch(() => route.query, load, { immediate: true })
watch(
  () => filters.q,
  (q) => (searchText.value = q),
)
watch(
  () => filters.competency,
  (competency) => (competencyText.value = competency),
)

function onSearch() {
  apply({ q: searchText.value.trim(), competency: competencyText.value.trim(), page: '1' })
}

function openForm() {
  formErrors.value = {}
  formKey.value += 1 // 폼 상태 초기화
  showForm.value = true
}

// 홈의 "+ 경험 등록"으로 들어오면 등록 창을 바로 연다.
if (route.query.new) {
  openForm()
  router.replace({ name: 'experiences' })
}

async function onCreate(payload) {
  formBusy.value = true
  formErrors.value = {}
  try {
    await createExperience(payload)
    toast.success('경험을 등록했어요.')
    showForm.value = false
    if (filters.page === '1' && !filters.q && !filters.category && !filters.competency) await load()
    else apply({ q: '', category: '', competency: '', page: '1' })
  } catch (error) {
    const parsed = parseError(error)
    formErrors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    formBusy.value = false
  }
}
</script>

<template>
  <PageBanner
    title="경험 보관함"
    :count="count"
    description="흩어진 경험을 폴더에 모아 두고, 자소서에 꺼내 써요."
  >
    <button type="button" class="btn btn-dark btn-lg" @click="openForm">+ 경험 등록</button>
    <template #art><FolderArt item="project" /></template>
  </PageBanner>

  <div class="row g-2 mb-4">
    <form class="filters col-md-9 d-flex gap-2 flex-wrap" role="search" @submit.prevent="onSearch">
      <input
        v-model="searchText"
        type="search"
        class="form-control"
        placeholder="제목·소속·역할·성과·키워드 검색 후 Enter"
        aria-label="경험 검색"
      />
      <input
        v-model="competencyText"
        type="search"
        class="form-control"
        placeholder="분석된 역량 이름 (예: 협업)"
        aria-label="역량 필터"
      />
      <button type="submit" class="btn btn-outline-dark">검색·필터 적용</button>
      <span class="text-muted-cz small"
        >역량 필터는 저장된 STAR 분석의 역량과 정확히 일치하는 경험을 찾아요.</span
      >
    </form>
    <div class="col-md-3">
      <select
        class="form-select"
        :value="filters.category"
        aria-label="분류 필터"
        @change="apply({ category: $event.target.value, page: '1' })"
      >
        <option value="">분류 전체</option>
        <option v-for="c in EXPERIENCE_CATEGORY" :key="c.value" :value="c.value">
          {{ c.label }}
        </option>
      </select>
    </div>
  </div>

  <LoadingSkeleton v-if="loading" />
  <EmptyState
    v-else-if="!items.length && (filters.q || filters.category || filters.competency)"
    message="조건에 맞는 경험이 없어요."
    action-label="필터 초기화"
    @action="apply({ q: '', category: '', competency: '', page: '1' })"
  />
  <EmptyState
    v-else-if="!items.length"
    message="아직 등록한 경험이 없어요. 첫 경험을 기록해 보세요."
    action-label="경험 등록"
    @action="openForm"
  />
  <template v-else>
    <div class="card-grid exp-grid">
      <ExperienceCard v-for="exp in items" :key="exp.id" :experience="exp" />
    </div>
    <PaginationBar
      :page="Number(filters.page)"
      :count="count"
      @change="(p) => apply({ page: String(p) })"
    />
  </template>

  <!-- 우측 등록 드로어 -->
  <div v-if="showForm" class="drawer-backdrop" @click="showForm = false"></div>
  <aside v-if="showForm" class="drawer" aria-label="경험 등록">
    <h2 class="h5 fw-bold mb-3">경험 등록</h2>
    <ExperienceForm
      :key="formKey"
      :errors="formErrors"
      :busy="formBusy"
      @submit="onCreate"
      @cancel="showForm = false"
    />
  </aside>
</template>

<style scoped>
.exp-grid {
  --card-min: 15rem;
}
@media (max-width: 575.98px) {
  .exp-grid {
    --card-min: 9.5rem;
    gap: 0.75rem;
  }
}
.filters .form-control {
  flex: 1 1 14rem;
  width: auto;
}
.filters span {
  flex-basis: 100%;
}
</style>
