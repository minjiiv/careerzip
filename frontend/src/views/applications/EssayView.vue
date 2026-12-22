<script setup>
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import {
  createEssay,
  deleteEssay,
  fetchApplication,
  fetchEssays,
  requestEssayFeedback,
  requestEssayMatches,
  updateEssay,
} from '@/api/applications'
import { fetchExperiences } from '@/api/experiences'
import { useUnsavedGuard } from '@/composables/useUnsavedGuard'
import { useToastStore } from '@/stores/toast'
import { parseError } from '@/utils/errors'
import EssayEditor from '@/components/applications/EssayEditor.vue'
import EssayFeedback from '@/components/applications/EssayFeedback.vue'
import EssayMatchList from '@/components/applications/EssayMatchList.vue'
import ConfirmModal from '@/components/common/ConfirmModal.vue'
import FolderArt from '@/components/common/FolderArt.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import PageBanner from '@/components/common/PageBanner.vue'

const route = useRoute()
const router = useRouter()
const toast = useToastStore()

const app = ref(null)
const essays = ref([])
const experiences = ref([])
const loading = ref(true)

const blank = () => ({ question: '', draft: '', experience_ids: [] })
const selectedId = ref(null) // null이면 아직 저장하지 않은 새 문항
const form = reactive(blank())
const saved = ref(blank())
const saving = ref(false)
const errors = ref({})
const deletingId = ref(null)
const deleteBusy = ref(false)

const matching = ref(false)
const matchError = ref('')
const matchResult = ref(null)
let matchToken = 0 // 문항을 바꾼 뒤 늦게 도착한 추천은 버린다.

const reviewing = ref(false)
const feedbackError = ref('')
const feedback = ref(null)
const feedbackDraft = ref('') // 첨삭받을 때 보낸 초안
let feedbackToken = 0

const dirty = computed(
  () =>
    form.question !== saved.value.question ||
    form.draft !== saved.value.draft ||
    form.experience_ids.length !== saved.value.experience_ids.length ||
    form.experience_ids.some((id) => !saved.value.experience_ids.includes(id)),
)
const { asking, ask, answer } = useUnsavedGuard(dirty)

const titleOf = (id) => experiences.value.find((item) => item.id === id)?.title ?? `경험 #${id}`
const usedExperiences = computed(() =>
  form.experience_ids.map((id) => ({ id, title: titleOf(id) })),
)

function duplicateLabel(match) {
  if (!match.duplicate) return ''
  const index = essays.value.findIndex(
    (essay) => essay.id !== selectedId.value && essay.experience_ids.includes(match.experience_id),
  )
  return index < 0 ? '중복 · 같은 회사 다른 지원에서 사용' : `중복 · ${index + 1}번 문항 사용`
}
const matches = computed(() =>
  (matchResult.value?.matches ?? []).map((match) => ({
    ...match,
    title: titleOf(match.experience_id),
    duplicateLabel: duplicateLabel(match),
    used: form.experience_ids.includes(match.experience_id),
  })),
)
// 서버는 저장된 문항으로 추천하므로 화면의 문항과 다르면 먼저 저장하게 한다.
const blockedReason = computed(() => {
  if (selectedId.value === null) return '문항을 저장하면 경험을 추천받을 수 있어요.'
  if (form.question.trim() !== saved.value.question.trim()) {
    return '바뀐 문항을 저장하면 다시 추천받을 수 있어요.'
  }
  return ''
})

// 첨삭은 저장된 문항과 지금 화면의 초안으로 받는다.
const feedbackBlocked = computed(() => {
  if (selectedId.value === null) return '문항을 저장하면 첨삭받을 수 있어요.'
  if (form.question.trim() !== saved.value.question.trim()) {
    return '바뀐 문항을 저장한 뒤 첨삭받을 수 있어요.'
  }
  if ([...form.draft.trim()].length < 20) return '초안을 20자 이상 쓰면 첨삭받을 수 있어요.'
  return ''
})
const feedbackStale = computed(() => !!feedback.value && form.draft !== feedbackDraft.value)
const applicableRewrites = computed(() =>
  (feedback.value?.rewrites ?? []).flatMap((item, index) =>
    form.draft.includes(item.before) ? [index] : [],
  ),
)

async function fetchAll(fetchPage) {
  const all = []
  for (let page = 1; ; page += 1) {
    const { data } = await fetchPage({ page })
    all.push(...data.results)
    if (!data.next) return all
  }
}

function resetMatches() {
  matchToken += 1
  matching.value = false
  matchError.value = ''
  matchResult.value = null
}

function resetFeedback() {
  feedbackToken += 1
  reviewing.value = false
  feedbackError.value = ''
  feedback.value = null
}

function fillForm(essay) {
  const { question, draft, experience_ids } = essay ?? blank()
  Object.assign(form, { question, draft, experience_ids: [...experience_ids] })
  saved.value = { question, draft, experience_ids: [...experience_ids] }
  selectedId.value = essay?.id ?? null
  errors.value = {}
}

function openEssay(essay) {
  resetMatches()
  resetFeedback()
  fillForm(essay)
}

async function onSelect(essay) {
  if (selectedId.value === (essay?.id ?? null)) return
  if (await ask()) openEssay(essay)
}

async function load() {
  loading.value = true
  const id = route.params.id
  try {
    const [appRes, essayList, experienceList] = await Promise.all([
      fetchApplication(id),
      fetchAll((params) => fetchEssays(id, params)),
      fetchAll(fetchExperiences),
    ])
    app.value = appRes.data
    essays.value = essayList
    experiences.value = experienceList
    openEssay(essayList[0] ?? null)
  } catch (error) {
    toast.error(parseError(error).message)
    router.replace({ name: 'applications' })
  } finally {
    loading.value = false
  }
}
watch(() => route.params.id, load, { immediate: true })
onBeforeUnmount(() => {
  resetMatches()
  resetFeedback()
})

// 서버는 삭제된 경험을 번호로만 알려주므로 제목으로 바꿔 안내한다.
async function deletedExperienceMessage() {
  try {
    const ids = (await fetchAll(fetchExperiences)).map((item) => item.id)
    const titles = form.experience_ids.filter((id) => !ids.includes(id)).map(titleOf)
    if (titles.length) {
      return `삭제된 경험이 있어요: ${titles.join(', ')}. 제거한 뒤 다시 저장해 주세요.`
    }
  } catch {
    // 목록을 다시 불러오지 못해도 저장 실패는 안내한다.
  }
  return '사용 경험을 저장하지 못했어요. 경험을 다시 선택해 주세요.'
}

async function onSave() {
  if (!form.question.trim()) {
    errors.value = { question: '문항을 입력해 주세요.' }
    return
  }
  saving.value = true
  errors.value = {}
  const payload = { ...form, experience_ids: [...form.experience_ids] }
  try {
    if (selectedId.value === null) {
      const { data } = await createEssay(app.value.id, payload)
      essays.value.push(data)
      fillForm(data)
    } else {
      const { data } = await updateEssay(app.value.id, selectedId.value, payload)
      essays.value = essays.value.map((essay) => (essay.id === data.id ? data : essay))
      // 문항이 바뀌면 이전 문항으로 받은 추천은 맞지 않는다.
      if (data.question !== saved.value.question) {
        resetMatches()
        resetFeedback()
      }
      fillForm(data)
    }
    toast.success('자기소개서를 저장했어요.')
  } catch (error) {
    const parsed = parseError(error)
    if (parsed.fields.experience_ids) {
      parsed.fields.experience_ids = await deletedExperienceMessage()
    }
    errors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    saving.value = false
  }
}

async function onDelete() {
  deleteBusy.value = true
  const id = deletingId.value
  try {
    await deleteEssay(app.value.id, id)
    essays.value = essays.value.filter((essay) => essay.id !== id)
    if (selectedId.value === id) openEssay(essays.value[0] ?? null)
    toast.success('문항을 삭제했어요.')
  } catch (error) {
    toast.error(parseError(error).message)
  } finally {
    deleteBusy.value = false
    deletingId.value = null
  }
}

async function onRequestMatches() {
  if (matching.value || blockedReason.value) return
  const token = ++matchToken
  matching.value = true
  matchError.value = ''
  try {
    const { data } = await requestEssayMatches(app.value.id, selectedId.value)
    if (token === matchToken) matchResult.value = data
  } catch (error) {
    if (token !== matchToken) return
    matchError.value = parseError(error).message
    toast.error(matchError.value)
  } finally {
    if (token === matchToken) matching.value = false
  }
}

async function onRequestFeedback() {
  if (reviewing.value || feedbackBlocked.value) return
  const token = ++feedbackToken
  const draft = form.draft
  reviewing.value = true
  feedbackError.value = ''
  try {
    const { data } = await requestEssayFeedback(app.value.id, selectedId.value, draft)
    if (token !== feedbackToken) return
    feedback.value = data
    feedbackDraft.value = draft
  } catch (error) {
    if (token !== feedbackToken) return
    const parsed = parseError(error)
    feedbackError.value = parsed.fields.draft ?? parsed.message
    toast.error(feedbackError.value)
  } finally {
    if (token === feedbackToken) reviewing.value = false
  }
}

// 고친 문장을 초안에 넣는다. 저장은 사용자가 직접 한다.
function applyRewrite(index) {
  const { before, after } = feedback.value.rewrites[index]
  if (form.draft.includes(before)) form.draft = form.draft.replace(before, after)
}

function useExperience(id) {
  if (!form.experience_ids.includes(id)) form.experience_ids.push(id)
}
function removeExperience(id) {
  form.experience_ids = form.experience_ids.filter((item) => item !== id)
}
</script>

<template>
  <PageBanner
    title="자기소개서"
    :back-to="`/applications/${route.params.id}`"
    :back-label="app ? `${app.company} · ${app.role}` : '지원 상세'"
    tone="yellow"
  >
    <template #art><FolderArt item="letter" /></template>
  </PageBanner>

  <LoadingSkeleton v-if="loading" />

  <div v-else-if="app" class="row g-3">
    <section class="col-lg-3" aria-label="문항 목록">
      <div class="panel">
        <h2 class="h5 fw-bold mb-3">문항</h2>
        <p v-if="!essays.length" class="text-muted-cz small">첫 문항을 작성해 보세요.</p>
        <ul class="list-unstyled mb-2">
          <li v-for="(essay, index) in essays" :key="essay.id" class="d-flex gap-1 mb-2">
            <button
              type="button"
              class="essay-item"
              :class="{ active: essay.id === selectedId }"
              :aria-current="essay.id === selectedId || undefined"
              :disabled="saving"
              @click="onSelect(essay)"
            >
              <span class="essay-title">{{ index + 1 }}. {{ essay.question }}</span>
            </button>
            <button
              type="button"
              class="btn btn-link btn-sm text-danger px-1"
              :aria-label="`${index + 1}번 문항 삭제`"
              :disabled="saving"
              @click="deletingId = essay.id"
            >
              삭제
            </button>
          </li>
          <li v-if="selectedId === null && essays.length" class="essay-item active">새 문항</li>
        </ul>
        <button
          type="button"
          class="btn btn-outline-dark btn-sm w-100"
          :disabled="saving || selectedId === null"
          @click="onSelect(null)"
        >
          + 문항 추가
        </button>
      </div>
    </section>

    <section class="col-lg-5" aria-label="문항 편집">
      <EssayEditor
        v-model:question="form.question"
        v-model:draft="form.draft"
        :used-experiences="usedExperiences"
        :errors="errors"
        :dirty="dirty"
        :busy="saving"
        @save="onSave"
        @remove-experience="removeExperience"
      />
    </section>

    <section class="col-lg-4" aria-label="AI 경험 추천">
      <EssayMatchList
        :has-experiences="experiences.length > 0"
        :required-skills="matchResult?.required_skills ?? null"
        :matches="matches"
        :blocked-reason="blockedReason"
        :loading="matching"
        :error="matchError"
        :busy="saving"
        @request="onRequestMatches"
        @use="useExperience"
        @register="router.push({ name: 'experiences' })"
      />
      <EssayFeedback
        :result="feedback"
        :blocked-reason="feedbackBlocked"
        :stale="feedbackStale"
        :applicable="applicableRewrites"
        :loading="reviewing"
        :error="feedbackError"
        :busy="saving"
        @request="onRequestFeedback"
        @apply="applyRewrite"
      />
    </section>
  </div>

  <ConfirmModal
    :show="deletingId !== null"
    title="문항을 삭제할까요?"
    message="작성한 초안도 함께 삭제되고 되돌릴 수 없어요. 경험 보관함의 경험은 그대로 남아요."
    :busy="deleteBusy"
    @confirm="onDelete"
    @cancel="deletingId = null"
  />
  <ConfirmModal
    :show="asking"
    title="저장하지 않은 내용이 있어요"
    message="지금 이동하면 저장하지 않은 문항·초안·사용 경험이 사라져요."
    confirm-label="저장하지 않고 이동"
    @confirm="answer(true)"
    @cancel="answer(false)"
  />
</template>

<style scoped>
.essay-item {
  flex: 1 1 auto;
  min-width: 0;
  border: 1px solid var(--cz-line);
  border-radius: 0.8rem;
  padding: 0.5rem 0.65rem;
  background: #fff;
  color: inherit;
  font-size: 0.9rem;
  text-align: left;
}
.essay-item.active {
  background: var(--cz-soft);
  border-color: var(--cz-primary);
}
.essay-title {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  overflow-wrap: anywhere;
}
</style>
