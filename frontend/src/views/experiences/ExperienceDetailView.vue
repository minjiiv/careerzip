<script setup>
import { onBeforeUnmount, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import {
  deleteExperience,
  fetchAnalysis,
  fetchExperience,
  requestAnalysis,
  updateAnalysis,
  updateExperience,
} from '@/api/experiences'
import { useToastStore } from '@/stores/toast'
import { experienceTone, labelOf } from '@/utils/constants'
import { formatDate } from '@/utils/date'
import { parseError } from '@/utils/errors'
import FolderIcon from '@/components/experiences/FolderIcon.vue'
import ExperienceForm from '@/components/experiences/ExperienceForm.vue'
import StarResultCard from '@/components/experiences/StarResultCard.vue'
import ConfirmModal from '@/components/common/ConfirmModal.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'

const route = useRoute()
const router = useRouter()
const toast = useToastStore()

const experience = ref(null)
const loading = ref(true)
const editing = ref(false)
const busy = ref(false)
const errors = ref({})
const confirmDelete = ref(false)

const analysis = ref(null)
const starLoading = ref(true)
const starLoadError = ref('')
const analyzing = ref(false)
const analyzeError = ref('')
const starEditing = ref(false)
const starSaving = ref(false)
const starErrors = ref({})
let starToken = 0 // 다른 경험이나 화면으로 옮긴 뒤 도착한 응답은 버린다.

async function load() {
  loading.value = true
  editing.value = false
  try {
    const { data } = await fetchExperience(route.params.id)
    experience.value = data
    loadAnalysis()
  } catch (error) {
    toast.error(parseError(error).message)
    router.replace({ name: 'experiences' })
  } finally {
    loading.value = false
  }
}

watch(() => route.params.id, load, { immediate: true })

async function loadAnalysis() {
  const token = ++starToken
  analysis.value = null
  analyzing.value = false
  analyzeError.value = ''
  starEditing.value = false
  starLoading.value = true
  starLoadError.value = ''
  try {
    const { data } = await fetchAnalysis(experience.value.id)
    if (token === starToken) analysis.value = data
  } catch (error) {
    // 404는 아직 분석하지 않은 정상 상태다.
    if (token === starToken && error.response?.status !== 404) {
      starLoadError.value = parseError(error).message
    }
  } finally {
    if (token === starToken) starLoading.value = false
  }
}
onBeforeUnmount(() => (starToken += 1))

async function onAnalyze() {
  if (analyzing.value) return
  const token = starToken
  analyzing.value = true
  analyzeError.value = ''
  try {
    const { data } = await requestAnalysis(experience.value.id)
    if (token !== starToken) return
    analysis.value = data
    toast.success('STAR 분석을 완료했어요.')
  } catch (error) {
    // 실패하면 서버도 기존 분석을 그대로 두므로 화면의 결과를 지우지 않는다.
    if (token !== starToken) return
    analyzeError.value = parseError(error).message
    toast.error(analyzeError.value)
  } finally {
    if (token === starToken) analyzing.value = false
  }
}

// 수정을 시작하면 이전 오류를 지운다. 수정한 뒤에는 확인 없이 다시 분석하지 못하게 한다.
watch(starEditing, () => {
  starErrors.value = {}
  analyzeError.value = ''
})

async function onSaveAnalysis(payload) {
  starSaving.value = true
  starErrors.value = {}
  try {
    const { data } = await updateAnalysis(experience.value.id, payload)
    analysis.value = data
    starEditing.value = false
    toast.success('분석 결과를 수정했어요.')
  } catch (error) {
    const parsed = parseError(error)
    starErrors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    starSaving.value = false
  }
}

async function onUpdate(payload) {
  busy.value = true
  errors.value = {}
  try {
    const { data } = await updateExperience(experience.value.id, payload)
    experience.value = data
    editing.value = false
    toast.success('경험을 수정했어요.')
  } catch (error) {
    const parsed = parseError(error)
    errors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    busy.value = false
  }
}

async function onDelete() {
  busy.value = true
  try {
    await deleteExperience(experience.value.id)
    toast.success('경험을 삭제했어요.')
    router.replace({ name: 'experiences' })
  } catch (error) {
    toast.error(parseError(error).message)
  } finally {
    busy.value = false
    confirmDelete.value = false
  }
}
</script>

<template>
  <RouterLink to="/experiences" class="back-link">← 경험 보관함</RouterLink>

  <LoadingSkeleton v-if="loading" class="mt-3" />

  <div v-else-if="experience" class="row g-4 mt-1">
    <section class="col-lg-5">
      <div class="panel">
        <template v-if="!editing">
          <div :class="['folder-head', `tone-${experienceTone(experience.id)}`]">
            <FolderIcon />
            <div>
              <span class="tone-badge">{{ labelOf('category', experience.category) }}</span>
              <h1 class="h4 fw-bold mt-2 mb-0">{{ experience.title }}</h1>
            </div>
          </div>
          <dl class="info-list small mb-4">
            <dt>소속</dt>
            <dd>{{ experience.organization || '-' }}</dd>
            <dt>역할</dt>
            <dd>{{ experience.role || '-' }}</dd>
            <dt>기간</dt>
            <dd>
              {{ formatDate(experience.started_on) }} ~
              {{ experience.ended_on ? formatDate(experience.ended_on) : '진행 중' }}
            </dd>
          </dl>
          <h2 class="h6 fw-bold">상황·수행 내용</h2>
          <p class="pre-line">{{ experience.description || '-' }}</p>
          <h2 class="h6 fw-bold">성과</h2>
          <p class="pre-line">{{ experience.outcomes || '-' }}</p>
          <div class="mb-3">
            <span v-for="keyword in experience.keywords" :key="keyword" class="chip">
              {{ keyword }}
            </span>
          </div>
          <div class="d-flex gap-2">
            <button type="button" class="btn btn-outline-dark btn-sm" @click="editing = true">
              수정
            </button>
            <button
              type="button"
              class="btn btn-outline-danger btn-sm"
              @click="confirmDelete = true"
            >
              삭제
            </button>
          </div>
        </template>
        <template v-else>
          <h1 class="h5 fw-bold mb-3">경험 수정</h1>
          <ExperienceForm
            :initial="experience"
            :errors="errors"
            :busy="busy"
            submit-label="저장"
            @submit="onUpdate"
            @cancel="editing = false"
          />
        </template>
      </div>
    </section>

    <section class="col-lg-7">
      <StarResultCard
        v-model:editing="starEditing"
        :analysis="analysis"
        :loading="starLoading"
        :load-error="starLoadError"
        :analyzing="analyzing"
        :analyze-error="analyzeError"
        :saving="starSaving"
        :errors="starErrors"
        @reload="loadAnalysis"
        @analyze="onAnalyze"
        @save="onSaveAnalysis"
      />
    </section>
  </div>

  <ConfirmModal
    :show="confirmDelete"
    title="경험을 삭제할까요?"
    message="삭제한 경험은 되돌릴 수 없어요."
    :busy="busy"
    @confirm="onDelete"
    @cancel="confirmDelete = false"
  />
</template>

<style scoped>
.pre-line {
  white-space: pre-line;
}
.folder-head {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  margin: -0.5rem -0.5rem 1rem;
  padding: 1.1rem;
  border-radius: 0.9rem;
  background: var(--tone-soft);
  overflow-wrap: anywhere;
}
</style>
