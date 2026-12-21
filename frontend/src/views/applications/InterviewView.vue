<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { fetchApplication } from '@/api/applications'
import InterviewNotes from '@/components/applications/InterviewNotes.vue'
import InterviewQuestions from '@/components/applications/InterviewQuestions.vue'
import ConfirmModal from '@/components/common/ConfirmModal.vue'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'
import { useUnsavedGuard } from '@/composables/useUnsavedGuard'
import { parseError } from '@/utils/errors'

const route = useRoute()
const application = ref(null)
const loading = ref(true)
const error = ref('')
const dirty = ref(false)
const { asking, answer } = useUnsavedGuard(dirty)

watch(
  () => route.params.id,
  async (id, _, onCleanup) => {
    let current = true
    onCleanup(() => (current = false))
    application.value = null
    dirty.value = false
    loading.value = true
    error.value = ''
    try {
      const { data } = await fetchApplication(id)
      if (current) application.value = data
    } catch (cause) {
      if (current) error.value = parseError(cause).message
    } finally {
      if (current) loading.value = false
    }
  },
  { immediate: true },
)
</script>

<template>
  <PageBanner
    title="면접 준비·복기"
    description="예상 질문으로 연습하고, 본 면접을 기록해 다음을 준비해요."
    :back-to="`/applications/${route.params.id}`"
    :back-label="application ? `${application.company} · ${application.role}` : '지원 상세'"
    tone="blue"
  >
    <template #art><FolderArt item="chat" /></template>
  </PageBanner>
  <LoadingSkeleton v-if="loading" />
  <div v-else-if="error" class="panel" role="alert">{{ error }}</div>
  <div v-else-if="application" :key="application.id" class="row g-3">
    <div class="col-lg-6">
      <InterviewQuestions :application-id="application.id" />
    </div>
    <div class="col-lg-6">
      <InterviewNotes v-model:dirty="dirty" :application-id="application.id" />
    </div>
  </div>
  <ConfirmModal
    :show="asking"
    title="저장하지 않은 내용이 있어요"
    message="이동하면 작성 중인 복기 내용이 사라져요."
    confirm-label="이동"
    @confirm="answer(true)"
    @cancel="answer(false)"
  />
</template>
