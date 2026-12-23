<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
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
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import {
  essayDraftKey,
  pullEssayDrafts,
  readEssayDraft,
  removeEssayDraft,
  writeEssayDraft,
} from '@/utils/essayDrafts'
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
const auth = useAuthStore()
const toast = useToastStore()

const app = ref(null)
const essays = ref([])
const experiences = ref([])
const loading = ref(true)
let loadToken = 0

const blank = () => ({ question: '', draft: '', experience_ids: [] })
const copyFields = ({ question, draft, experience_ids }) => ({
  question,
  draft,
  experience_ids: [...experience_ids],
})
const selectedId = ref(null) // null이면 아직 저장하지 않은 새 문항
const form = reactive(blank())
const saved = ref(blank())
const savedUpdatedAt = ref(null)
const saving = ref(false)
const errors = ref({})
const deletingId = ref(null)
const deleteBusy = ref(false)
const localDraft = ref(null)
const latestChangesStored = ref(false)
const restored = ref(false)
const remoteFailed = ref(false) // 브라우저 사본은 남았지만 계정 저장에 실패했는지
const discardingDraft = ref(false)
let filling = false

const matching = ref(false)
const matchError = ref('')
const matchResult = ref(null)
let matchToken = 0 // 문항을 바꾼 뒤 늦게 도착한 추천은 버린다.

const reviewing = ref(false)
const feedbackError = ref('')
const feedback = ref(null)
const feedbackDraft = ref('') // 첨삭받을 때 보낸 초안
let feedbackToken = 0

const sameFields = (a, b) =>
  a.question === b.question &&
  a.draft === b.draft &&
  a.experience_ids.length === b.experience_ids.length &&
  a.experience_ids.every((id) => b.experience_ids.includes(id))
const dirty = computed(() => !sameFields(form, saved.value))
const draftKey = (id) => essayDraftKey(auth.user?.id, app.value?.id, id)
const needsRecovery = computed(
  () =>
    !dirty.value && !!localDraft.value && localDraft.value.baseUpdatedAt !== savedUpdatedAt.value,
)
const { asking, ask, answer } = useUnsavedGuard(
  computed(() => dirty.value && !latestChangesStored.value),
)
const draftStatus = computed(() => {
  if (!dirty.value) return ''
  if (!latestChangesStored.value) return '자동 저장에 실패했어요. 저장 버튼을 눌러 주세요.'
  if (remoteFailed.value) return '이 브라우저에만 저장했어요. 인터넷 연결을 확인해 주세요.'
  if (restored.value) return '자동 저장해 둔 초안을 복구했어요.'
  return '초안을 자동 저장했어요.'
})

watch(
  form,
  () => {
    if (filling || loading.value) return
    const key = draftKey(selectedId.value)
    if (dirty.value) {
      remoteFailed.value = false
      const entry = writeEssayDraft(key, copyFields(form), savedUpdatedAt.value, () => {
        if (localDraft.value === entry) remoteFailed.value = true
      })
      latestChangesStored.value = !!entry
      if (entry) localDraft.value = entry
    } else {
      removeEssayDraft(key, localDraft.value)
      localDraft.value = null
      latestChangesStored.value = false
    }
    restored.value = false
  },
  { flush: 'sync' },
)

function onStorage(event) {
  if (
    dirty.value &&
    (event.key === null || event.key === draftKey(selectedId.value)) &&
    localDraft.value?.raw !== event.newValue
  ) {
    latestChangesStored.value = false
    restored.value = false
  }
}
onMounted(() => window.addEventListener('storage', onStorage))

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

function setForm(fields) {
  filling = true
  Object.assign(form, copyFields(fields))
  filling = false
}

function fillForm(essay, entry = null) {
  saved.value = copyFields(essay ?? blank())
  savedUpdatedAt.value = essay?.updated_at ?? null
  selectedId.value = essay?.id ?? null
  localDraft.value = entry
  restored.value = !!entry && entry.baseUpdatedAt === savedUpdatedAt.value
  latestChangesStored.value = restored.value
  setForm(restored.value ? entry.fields : saved.value)
  discardingDraft.value = false
  errors.value = {}
}

function draftFor(essay) {
  const key = draftKey(essay?.id)
  const entry = readEssayDraft(key)
  if (entry && sameFields(entry.fields, essay ?? blank())) {
    removeEssayDraft(key, entry)
    return null
  }
  return entry
}

function openEssay(essay, entry = draftFor(essay)) {
  resetMatches()
  resetFeedback()
  fillForm(essay, entry)
}

function restoreDraft() {
  const entry = readEssayDraft(draftKey(selectedId.value))
  if (!entry || entry.raw !== localDraft.value?.raw) {
    localDraft.value = null
    toast.error('다른 탭에서 초안이 바뀌었어요. 문항을 다시 열어 주세요.')
    return
  }
  setForm(entry.fields)
  latestChangesStored.value = true
  restored.value = true
}

function discardDraft() {
  discardingDraft.value = false
  if (!removeEssayDraft(draftKey(selectedId.value), localDraft.value)) {
    toast.error('자동 저장한 초안을 지우지 못했어요.')
    return
  }
  openEssay(essays.value.find((essay) => essay.id === selectedId.value) ?? null, null)
}

async function onSelect(essay) {
  if (selectedId.value === (essay?.id ?? null)) return
  if (await ask()) openEssay(essay)
}

async function load() {
  const token = ++loadToken
  loading.value = true
  if (!auth.user?.id) {
    app.value = null
    loading.value = false
    return
  }
  const id = route.params.id
  try {
    const [appRes, essayList, experienceList] = await Promise.all([
      fetchApplication(id),
      fetchAll((params) => fetchEssays(id, params)),
      fetchAll(fetchExperiences),
      // 다른 컴퓨터에서 자동 저장한 초안도 이어서 쓸 수 있게 가져온다.
      pullEssayDrafts(auth.user.id, Number(id)),
    ])
    if (token !== loadToken) return
    app.value = appRes.data
    essays.value = essayList
    experiences.value = experienceList
    let selected = essayList[0] ?? null
    let latest = null
    for (const essay of [null, ...essayList]) {
      const entry = draftFor(essay)
      if (entry && (!latest || entry.editedAt > latest.editedAt)) {
        latest = entry
        selected = essay
      }
    }
    openEssay(selected, latest)
  } catch (error) {
    if (token !== loadToken) return
    toast.error(parseError(error).message)
    router.replace({ name: 'applications' })
  } finally {
    if (token === loadToken) loading.value = false
  }
}
watch([() => route.params.id, () => auth.user?.id], load, { immediate: true })
onBeforeUnmount(() => {
  loadToken += 1
  window.removeEventListener('storage', onStorage)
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
  if (saving.value || needsRecovery.value) return
  if (!form.question.trim()) {
    errors.value = { question: '문항을 입력해 주세요.' }
    return
  }
  saving.value = true
  errors.value = {}
  const token = loadToken
  const appId = app.value.id
  const id = selectedId.value
  const key = draftKey(id)
  const entry = localDraft.value
  const payload = copyFields(form)
  try {
    const { data } = await (id === null
      ? createEssay(appId, payload)
      : updateEssay(appId, id, payload))
    removeEssayDraft(key, entry)
    if (token !== loadToken) return
    if (id === null) {
      essays.value.push(data)
    } else {
      essays.value = essays.value.map((essay) => (essay.id === data.id ? data : essay))
      // 문항이 바뀌면 이전 문항으로 받은 추천은 맞지 않는다.
      if (data.question !== saved.value.question) {
        resetMatches()
        resetFeedback()
      }
    }
    fillForm(data)
    toast.success('자기소개서를 저장했어요.')
  } catch (error) {
    if (token !== loadToken) return
    const parsed = parseError(error)
    if (parsed.fields.experience_ids) {
      parsed.fields.experience_ids = await deletedExperienceMessage()
    }
    if (token !== loadToken) return
    errors.value = parsed.fields
    toast.error(parsed.message)
  } finally {
    saving.value = false
  }
}

async function onDelete() {
  deleteBusy.value = true
  const id = deletingId.value
  const token = loadToken
  const key = draftKey(id)
  try {
    await deleteEssay(app.value.id, id)
    removeEssayDraft(key, readEssayDraft(key))
    if (token !== loadToken) return
    essays.value = essays.value.filter((essay) => essay.id !== id)
    if (selectedId.value === id) openEssay(essays.value[0] ?? null)
    toast.success('문항을 삭제했어요.')
  } catch (error) {
    if (token === loadToken) toast.error(parseError(error).message)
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
      <div v-if="needsRecovery" class="panel mb-3">
        <p class="mb-2" role="status">
          서버에 저장된 내용이 바뀌었어요. 이 브라우저의 초안을 복구할 수 있어요.
        </p>
        <button type="button" class="btn btn-dark btn-sm" @click="restoreDraft">초안 복구</button>
      </div>
      <EssayEditor
        v-model:question="form.question"
        v-model:draft="form.draft"
        :used-experiences="usedExperiences"
        :errors="errors"
        :draft-status="draftStatus"
        :locked="needsRecovery"
        :busy="saving"
        @save="onSave"
        @remove-experience="removeExperience"
      />
      <button
        v-if="localDraft"
        type="button"
        class="btn btn-link btn-sm mt-1"
        :disabled="saving"
        @click="discardingDraft = true"
      >
        임시 초안 지우기
      </button>
    </section>

    <section class="col-lg-4" aria-label="AI 경험 추천">
      <EssayMatchList
        :has-experiences="experiences.length > 0"
        :required-skills="matchResult?.required_skills ?? null"
        :matches="matches"
        :blocked-reason="blockedReason"
        :loading="matching"
        :error="matchError"
        :busy="saving || needsRecovery"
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
        :busy="saving || needsRecovery"
        @request="onRequestFeedback"
        @apply="applyRewrite"
      />
    </section>
  </div>

  <ConfirmModal
    :show="discardingDraft"
    title="임시 초안을 지울까요?"
    message="자동 저장한 내용을 지우고 마지막 저장본으로 돌아가요."
    confirm-label="임시 초안 지우기"
    @confirm="discardDraft"
    @cancel="discardingDraft = false"
  />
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
