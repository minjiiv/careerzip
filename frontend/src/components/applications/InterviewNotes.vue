<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import {
  createInterviewNote,
  deleteInterviewNote,
  fetchInterviewNotes,
  updateInterviewNote,
} from '@/api/interviews'
import ConfirmModal from '@/components/common/ConfirmModal.vue'
import PaginationBar from '@/components/common/PaginationBar.vue'
import { useToastStore } from '@/stores/toast'
import { formatMonthDay } from '@/utils/date'
import { parseError } from '@/utils/errors'

const props = defineProps({ applicationId: { type: Number, required: true } })
const dirty = defineModel('dirty', { type: Boolean, default: false })
const toast = useToastStore()
const fields = [
  { name: 'actual_questions', label: '실제 질문', required: true },
  { name: 'answers', label: '내 답변' },
  { name: 'strengths', label: '잘한 점' },
  { name: 'improvements', label: '보완점' },
]
const notes = ref([])
const count = ref(0)
const page = ref(1)
const loading = ref(true)
const listError = ref('')
const editor = ref(null)
const form = ref(null)
const errors = ref({})
const saving = ref(false)
const deleting = ref(null)
const removing = ref(false)
const changed = computed(
  () => !!editor.value && JSON.stringify(form.value) !== JSON.stringify(editor.value.original),
)
watch(changed, (value) => (dirty.value = value), { flush: 'sync' })

async function load(target = page.value) {
  loading.value = true
  listError.value = ''
  try {
    const { data } = await fetchInterviewNotes(props.applicationId, { page: target })
    notes.value = data.results
    count.value = data.count
    page.value = target
  } catch (cause) {
    if (target > 1 && cause.response?.status === 404) return await load(1)
    listError.value = parseError(cause).message
  } finally {
    loading.value = false
  }
}
onMounted(() => load())

function edit(note) {
  const original = { interview_date: note?.interview_date ?? '' }
  for (const { name } of fields) original[name] = note?.[name] ?? ''
  editor.value = { id: note?.id ?? null, original }
  form.value = { ...original }
  errors.value = {}
}

async function save() {
  if (!editor.value || saving.value) return
  const id = editor.value.id
  saving.value = true
  errors.value = {}
  try {
    if (id) await updateInterviewNote(props.applicationId, id, form.value)
    else await createInterviewNote(props.applicationId, form.value)
    editor.value = null
    toast.success('면접 복기 노트를 저장했어요.')
    await load(id ? page.value : 1)
  } catch (cause) {
    const parsed = parseError(cause)
    errors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    saving.value = false
  }
}

async function remove() {
  if (!deleting.value || removing.value) return
  removing.value = true
  try {
    await deleteInterviewNote(props.applicationId, deleting.value.id)
    deleting.value = null
    toast.success('면접 복기 노트를 삭제했어요.')
    await load()
  } catch (cause) {
    toast.error(parseError(cause).message)
  } finally {
    removing.value = false
  }
}
</script>

<template>
  <section class="panel" aria-labelledby="interview-notes-title">
    <div class="d-flex justify-content-between flex-wrap gap-2 mb-3">
      <div>
        <h2 id="interview-notes-title" class="h5 fw-bold mb-1">복기 노트</h2>
        <p class="small text-muted-cz mb-0">이 지원 건에 저장되며 본인만 볼 수 있어요.</p>
      </div>
      <button
        class="btn btn-outline-dark btn-sm align-self-start"
        type="button"
        :disabled="!!editor || loading || saving || removing"
        @click="edit(null)"
      >
        노트 추가
      </button>
    </div>

    <form v-if="editor" class="border rounded p-3 mb-3" @submit.prevent="save">
      <h3 class="h6 fw-bold">{{ editor.id ? '노트 수정' : '새 복기 노트' }}</h3>
      <div class="mb-3">
        <label for="interview-note-date" class="form-label">면접일</label>
        <input
          id="interview-note-date"
          v-model="form.interview_date"
          class="form-control"
          :class="{ 'is-invalid': errors.interview_date }"
          type="date"
          :disabled="saving"
          required
        />
        <div v-if="errors.interview_date" class="invalid-feedback">{{ errors.interview_date }}</div>
      </div>
      <div v-for="{ name, label, required } in fields" :key="name" class="mb-3">
        <label :for="`interview-note-${name}`" class="form-label">{{ label }}</label>
        <textarea
          :id="`interview-note-${name}`"
          v-model="form[name]"
          class="form-control"
          :class="{ 'is-invalid': errors[name] }"
          rows="3"
          maxlength="10000"
          :required="required"
          :disabled="saving"
        />
        <div v-if="errors[name]" class="invalid-feedback">{{ errors[name] }}</div>
      </div>
      <div class="d-flex gap-2">
        <button type="submit" class="btn btn-dark" :disabled="saving">
          {{ saving ? '저장 중…' : '노트 저장' }}
        </button>
        <button
          type="button"
          class="btn btn-outline-dark"
          :disabled="saving"
          @click="editor = null"
        >
          취소
        </button>
      </div>
    </form>

    <p v-if="loading" class="text-muted-cz mb-0" role="status">복기 노트를 불러오는 중…</p>
    <div v-else-if="listError" class="alert alert-danger mb-0" role="alert">
      {{ listError }}
      <button class="btn btn-outline-dark btn-sm ms-2" type="button" @click="load()">
        다시 시도
      </button>
    </div>
    <p v-else-if="!notes.length" class="text-muted-cz mb-0">저장한 복기 노트가 없어요.</p>
    <template v-else>
      <article v-for="note in notes" :key="note.id" class="border-top pt-3 pb-2">
        <details>
          <summary class="fw-bold text-break">
            <time :datetime="note.interview_date">
              {{ note.interview_date.slice(0, 4) }}년 {{ formatMonthDay(note.interview_date) }}
            </time>
          </summary>
          <dl class="mt-3 mb-2">
            <template v-for="{ name, label } in fields" :key="name">
              <dt v-if="note[name]">{{ label }}</dt>
              <dd v-if="note[name]" class="note-text">{{ note[name] }}</dd>
            </template>
          </dl>
          <div class="d-flex gap-2 my-2">
            <button
              type="button"
              class="btn btn-outline-dark btn-sm"
              :disabled="!!editor"
              @click="edit(note)"
            >
              수정
            </button>
            <button
              type="button"
              class="btn btn-outline-danger btn-sm"
              :disabled="!!editor"
              @click="deleting = note"
            >
              삭제
            </button>
          </div>
        </details>
      </article>
      <PaginationBar v-if="!editor" :page="page" :count="count" @change="load" />
    </template>

    <ConfirmModal
      :show="!!deleting"
      title="복기 노트를 삭제할까요?"
      :busy="removing"
      @confirm="remove"
      @cancel="deleting = null"
    />
  </section>
</template>

<style scoped>
.note-text {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
</style>
