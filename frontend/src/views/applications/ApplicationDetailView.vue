<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import {
  createStage,
  deleteApplication,
  deleteStage,
  fetchApplication,
  fetchStages,
  updateApplication,
  updateStage,
} from '@/api/applications'
import { useToastStore } from '@/stores/toast'
import { dDay, deadlineTone, formatDate } from '@/utils/date'
import { parseError } from '@/utils/errors'
import ApplicationForm from '@/components/applications/ApplicationForm.vue'
import StageForm from '@/components/applications/StageForm.vue'
import StageTimeline from '@/components/applications/StageTimeline.vue'
import ConfirmModal from '@/components/common/ConfirmModal.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'

const route = useRoute()
const router = useRouter()
const toast = useToastStore()

const app = ref(null)
const stages = ref([])
const loading = ref(true)

const editing = ref(false)
const appBusy = ref(false)
const appErrors = ref({})
const confirmDeleteApp = ref(false)

const addingStage = ref(false)
const addKey = ref(0)
const editingStageId = ref(null)
const stageBusy = ref(false)
const stageErrors = ref({})
const deletingStageId = ref(null)

// 전형은 개수가 적어 모든 페이지를 모아 한 타임라인으로 보여 준다.
async function loadAllStages(appId) {
  const all = []
  for (let page = 1; ; page += 1) {
    const { data } = await fetchStages(appId, { page })
    all.push(...data.results)
    if (!data.next) return all
  }
}

async function load() {
  loading.value = true
  editing.value = false
  addingStage.value = false
  editingStageId.value = null
  try {
    const id = route.params.id
    const [appRes, stageList] = await Promise.all([fetchApplication(id), loadAllStages(id)])
    app.value = appRes.data
    stages.value = stageList
  } catch (error) {
    toast.error(parseError(error).message)
    router.replace({ name: 'applications' })
  } finally {
    loading.value = false
  }
}

watch(() => route.params.id, load, { immediate: true })

function sortStages() {
  // 서버 정렬과 같게: 일정 오름차순(미정은 앞), 같으면 id 순
  stages.value.sort((a, b) => {
    const ta = a.scheduled_at ? new Date(a.scheduled_at).getTime() : -Infinity
    const tb = b.scheduled_at ? new Date(b.scheduled_at).getTime() : -Infinity
    return ta - tb || a.id - b.id
  })
}

async function onUpdateApp(payload) {
  appBusy.value = true
  appErrors.value = {}
  try {
    const { data } = await updateApplication(app.value.id, payload)
    app.value = data
    editing.value = false
    toast.success('지원 정보를 수정했어요.')
  } catch (error) {
    const parsed = parseError(error)
    appErrors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    appBusy.value = false
  }
}

async function onDeleteApp() {
  appBusy.value = true
  try {
    await deleteApplication(app.value.id)
    toast.success('지원 건을 삭제했어요.')
    router.replace({ name: 'applications' })
  } catch (error) {
    toast.error(parseError(error).message)
  } finally {
    appBusy.value = false
    confirmDeleteApp.value = false
  }
}

function openAddStage() {
  editingStageId.value = null
  stageErrors.value = {}
  addKey.value += 1
  addingStage.value = true
}

function openEditStage(stageId) {
  addingStage.value = false
  stageErrors.value = {}
  editingStageId.value = stageId
}

async function onCreateStage(payload) {
  stageBusy.value = true
  stageErrors.value = {}
  try {
    const { data } = await createStage(app.value.id, payload)
    stages.value.push(data)
    sortStages()
    addingStage.value = false
    toast.success('전형을 추가했어요.')
  } catch (error) {
    const parsed = parseError(error)
    stageErrors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    stageBusy.value = false
  }
}

async function onUpdateStage(stageId, payload) {
  stageBusy.value = true
  stageErrors.value = {}
  try {
    const { data } = await updateStage(app.value.id, stageId, payload)
    stages.value = stages.value.map((s) => (s.id === stageId ? data : s))
    sortStages()
    editingStageId.value = null
    toast.success('전형을 수정했어요.')
  } catch (error) {
    const parsed = parseError(error)
    stageErrors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    stageBusy.value = false
  }
}

async function onDeleteStage() {
  stageBusy.value = true
  try {
    await deleteStage(app.value.id, deletingStageId.value)
    stages.value = stages.value.filter((s) => s.id !== deletingStageId.value)
    toast.success('전형을 삭제했어요.')
  } catch (error) {
    toast.error(parseError(error).message)
  } finally {
    stageBusy.value = false
    deletingStageId.value = null
  }
}
</script>

<template>
  <LoadingSkeleton v-if="loading" />

  <template v-else-if="app">
    <PageBanner
      :title="`${app.company} · ${app.role}`"
      :tone="deadlineTone(app.deadline)"
      back-to="/applications"
      back-label="지원 관리"
    >
      <template #eyebrow><StatusBadge :value="app.status" /></template>
      <dl class="facts mb-4">
        <div>
          <dt>마감</dt>
          <dd>{{ formatDate(app.deadline) || '미정' }}</dd>
        </div>
        <div v-if="app.posting_url">
          <dt>공고</dt>
          <dd>
            <a :href="app.posting_url" target="_blank" rel="noopener noreferrer">원문 링크 ↗</a>
          </dd>
        </div>
      </dl>
      <div class="d-flex flex-wrap gap-2">
        <RouterLink :to="`/applications/${app.id}/essays`" class="btn btn-dark btn-lg">
          자기소개서 작성 →
        </RouterLink>
        <RouterLink :to="`/applications/${app.id}/interview`" class="btn btn-outline-dark btn-lg">
          면접 준비·복기 → <span class="text-muted-cz">(심화)</span>
        </RouterLink>
      </div>
      <template v-if="app.deadline" #art>
        <span class="big-day">{{ dDay(app.deadline) }}</span>
      </template>
    </PageBanner>

    <div class="row g-4">
      <section class="col-lg-5">
        <div class="panel">
          <template v-if="!editing">
            <h2 class="h5 fw-bold">기업 인재상</h2>
            <p class="pre-line text-muted-cz">{{ app.values || '입력한 인재상이 없어요.' }}</p>
            <div class="d-flex gap-2">
              <button type="button" class="btn btn-outline-dark btn-sm" @click="editing = true">
                수정
              </button>
              <button
                type="button"
                class="btn btn-outline-danger btn-sm"
                @click="confirmDeleteApp = true"
              >
                삭제
              </button>
            </div>
          </template>
          <template v-else>
            <h2 class="h5 fw-bold mb-3">지원 정보 수정</h2>
            <ApplicationForm
              :initial="app"
              :errors="appErrors"
              :busy="appBusy"
              submit-label="저장"
              @submit="onUpdateApp"
              @cancel="editing = false"
            />
          </template>
        </div>
      </section>

      <section class="col-lg-7">
        <div class="panel">
          <div class="d-flex justify-content-between align-items-center mb-3">
            <h2 class="h5 fw-bold mb-0">전형 타임라인</h2>
            <button
              v-if="!addingStage"
              type="button"
              class="btn btn-dark btn-sm"
              @click="openAddStage"
            >
              + 전형 추가
            </button>
          </div>

          <StageTimeline
            v-if="stages.length"
            :stages="stages"
            :editing-id="editingStageId"
            :errors="stageErrors"
            :busy="stageBusy"
            @edit="openEditStage"
            @save-stage="onUpdateStage"
            @cancel-edit="editingStageId = null"
            @delete-stage="(id) => (deletingStageId = id)"
          />
          <p v-else-if="!addingStage" class="text-muted-cz mb-0">
            아직 기록한 전형이 없어요. 서류·필기·면접 일정을 추가해 보세요.
          </p>

          <StageForm
            v-if="addingStage"
            :key="addKey"
            class="mt-2"
            :errors="stageErrors"
            :busy="stageBusy"
            @submit="onCreateStage"
            @cancel="addingStage = false"
          />
        </div>
      </section>
    </div>
  </template>

  <ConfirmModal
    :show="confirmDeleteApp"
    title="지원 건을 삭제할까요?"
    message="이 지원 건의 전형·자기소개서·면접 기록도 함께 삭제되고 되돌릴 수 없어요."
    :busy="appBusy"
    @confirm="onDeleteApp"
    @cancel="confirmDeleteApp = false"
  />
  <ConfirmModal
    :show="deletingStageId !== null"
    title="전형 기록을 삭제할까요?"
    :busy="stageBusy"
    @confirm="onDeleteStage"
    @cancel="deletingStageId = null"
  />
</template>

<style scoped>
.pre-line {
  white-space: pre-line;
}
</style>
