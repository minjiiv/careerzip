<script setup>
import { ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { deleteExperience, fetchExperience, updateExperience } from '@/api/experiences'
import { useToastStore } from '@/stores/toast'
import { labelOf } from '@/utils/constants'
import { formatDate } from '@/utils/date'
import { parseError } from '@/utils/errors'
import ExperienceForm from '@/components/experiences/ExperienceForm.vue'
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

async function load() {
  loading.value = true
  editing.value = false
  try {
    const { data } = await fetchExperience(route.params.id)
    experience.value = data
  } catch (error) {
    toast.error(parseError(error).message)
    router.replace({ name: 'experiences' })
  } finally {
    loading.value = false
  }
}

watch(() => route.params.id, load, { immediate: true })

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
    <section class="col-lg-7">
      <div class="panel">
        <template v-if="!editing">
          <span class="chip">{{ labelOf('category', experience.category) }}</span>
          <h1 class="h4 fw-bold mt-2">{{ experience.title }}</h1>
          <dl class="row small mb-3">
            <dt class="col-3 text-muted-cz">소속</dt>
            <dd class="col-9">{{ experience.organization || '-' }}</dd>
            <dt class="col-3 text-muted-cz">역할</dt>
            <dd class="col-9">{{ experience.role || '-' }}</dd>
            <dt class="col-3 text-muted-cz">기간</dt>
            <dd class="col-9">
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

    <section class="col-lg-5">
      <div class="panel star-panel">
        <h2 class="h6 fw-bold">AI STAR 분석</h2>
        <p class="text-muted-cz small mb-0">
          STAR 분석(F03)은 GMS 연동 후 연결돼요. 지금은 경험 내용을 충분히 적어 두세요.
        </p>
      </div>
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
.star-panel {
  background: var(--cz-soft);
}
</style>
