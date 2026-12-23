<script setup>
import { computed, nextTick, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import { fetchJobPostings } from '@/api/jobPostings'
import { updateProfile } from '@/api/profile'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { formatDate } from '@/utils/date'
import { parseError } from '@/utils/errors'
import {
  MAX_SCORE,
  QUESTIONS,
  TYPE_ORDER,
  TYPES,
  optionsOf,
  pullResult,
  readResult,
  saveResult,
  scoreAnswers,
} from '@/utils/aptitude'
import AptitudeMascot from '@/components/aptitude/AptitudeMascot.vue'
import FolderMascot from '@/components/common/FolderMascot.vue'
import PageBanner from '@/components/common/PageBanner.vue'

const auth = useAuthStore()
const toast = useToastStore()

const phase = ref('intro') // intro | quiz | result
const answers = ref([])
const result = ref(null)
const saved = ref(readResult(auth.user?.id))
const questionEl = ref(null)

// 사용자가 바뀌거나 화면을 열면 계정에 저장된 지난 결과를 가져온다.
let pullToken = 0
watch(
  () => auth.user?.id,
  async (id) => {
    const token = ++pullToken
    saved.value = readResult(id)
    const remote = await pullResult(id)
    if (token === pullToken) saved.value = remote
  },
  { immediate: true },
)

const index = computed(() => answers.value.length)
const question = computed(() => QUESTIONS[index.value])
const options = computed(() => optionsOf(index.value))
const progress = computed(() => Math.round((index.value / QUESTIONS.length) * 100))
const main = computed(() => (result.value ? TYPES[result.value.main] : null))
const sub = computed(() => (result.value ? TYPES[result.value.sub] : null))

async function focusQuestion() {
  await nextTick()
  questionEl.value?.focus()
}

function start() {
  answers.value = []
  result.value = null
  phase.value = 'quiz'
  focusQuestion()
}

function choose(type) {
  answers.value = [...answers.value, type]
  if (answers.value.length < QUESTIONS.length) {
    focusQuestion()
    return
  }
  const scored = { ...scoreAnswers(answers.value), date: formatDate(new Date()) }
  pullToken += 1
  saved.value = scored
  showResult(scored)
  saveResult(auth.user?.id, scored).then((ok) => {
    if (!ok) toast.error('결과를 저장하지 못했어요. 새로고침하면 결과가 사라질 수 있어요.')
  })
}

function back() {
  answers.value = answers.value.slice(0, -1)
  focusQuestion()
}

function showResult(value) {
  result.value = value
  phase.value = 'result'
  loadCounts()
  window.scrollTo({ top: 0 })
}

// 결과 유형의 직종마다 지금 접수 중인 공고 수를 보여준다. 실패하면 숫자만 숨긴다.
const counts = ref({})
let countRequestId = 0
async function loadCounts() {
  const current = ++countRequestId
  const categories = main.value.categories
  counts.value = Object.fromEntries(categories.map((name) => [name, null]))
  await Promise.all(
    categories.map(async (name) => {
      try {
        const { data } = await fetchJobPostings({ job_category: name, status: 'open' })
        if (current === countRequestId) counts.value = { ...counts.value, [name]: data.count }
      } catch {
        if (current === countRequestId) counts.value = { ...counts.value, [name]: undefined }
      }
    }),
  )
}

function countLabel(name) {
  const count = counts.value[name]
  if (count === null) return '공고 수 확인 중…'
  if (count === undefined) return '공고 수를 불러오지 못했어요'
  return `지금 접수 중 ${count}건`
}

// 고른 직종을 프로필의 희망 직무로 저장하면 공고 추천의 직무 점수에 반영된다.
const confirming = ref('')
const savingRole = ref(false)
const currentRole = computed(() => auth.user?.target_role ?? '')

function askRole(name) {
  if (currentRole.value && currentRole.value !== name) confirming.value = name
  else saveRole(name)
}

async function saveRole(name) {
  savingRole.value = true
  try {
    const { data } = await updateProfile({ target_role: name })
    auth.setUser(data)
    confirming.value = ''
    toast.success(`희망 직무를 ‘${name}’(으)로 저장했어요. 추천 공고에 반영돼요.`)
  } catch (error) {
    toast.error(parseError(error).message)
  } finally {
    savingRole.value = false
  }
}
</script>

<template>
  <PageBanner
    class="aptitude-banner"
    title="직무 성향 퀴즈"
    description="12문항에 답하면 나와 잘 맞는 직무 유형과 지금 열린 공고를 알려 드려요."
    :tone="main?.tone ?? 'green'"
  >
    <template #art><FolderMascot :sparkle="phase !== 'intro'" /></template>
  </PageBanner>

  <section v-if="phase === 'intro'" class="panel intro" aria-label="퀴즈 시작">
    <h2 class="h4 fw-bold">나는 어떤 일에 끌릴까?</h2>
    <p class="text-muted-cz">
      정답은 없어요. 가장 나다운 보기를 하나씩 고르면 돼요. 1분이면 끝나요.
    </p>
    <ul class="intro-list">
      <li>12문항, 문항마다 보기 3개</li>
      <li>6가지 성향 캐릭터 중 나와 닮은 캐릭터가 나와요</li>
      <li>결과에 맞는 직종의 채용공고로 바로 이어져요</li>
    </ul>
    <div class="d-flex flex-wrap gap-2 mt-4">
      <button type="button" class="btn btn-dark btn-lg" @click="start">퀴즈 시작하기</button>
      <button
        v-if="saved"
        type="button"
        class="btn btn-outline-dark btn-lg"
        @click="showResult(saved)"
      >
        지난 결과 보기 · {{ TYPES[saved.main].name }}
      </button>
    </div>
  </section>

  <section v-else-if="phase === 'quiz'" class="panel quiz" aria-label="퀴즈 문항">
    <div class="d-flex justify-content-between align-items-center mb-2">
      <span class="fw-bold">Q{{ index + 1 }} / {{ QUESTIONS.length }}</span>
      <button type="button" class="btn btn-link btn-sm p-0" :disabled="index === 0" @click="back">
        ← 이전 문항
      </button>
    </div>
    <div
      class="progress mb-4"
      role="progressbar"
      aria-label="퀴즈 진행률"
      :aria-valuenow="progress"
      aria-valuemin="0"
      aria-valuemax="100"
    >
      <div class="progress-bar" :style="{ width: `${progress}%` }"></div>
    </div>
    <h2 ref="questionEl" class="question" tabindex="-1">{{ question.text }}</h2>
    <div class="options">
      <button
        v-for="option in options"
        :key="`${index}-${option.type}`"
        type="button"
        class="option"
        @click="choose(option.type)"
      >
        {{ option.text }}
      </button>
    </div>
  </section>

  <template v-else>
    <section :class="['panel result', `tone-${main.tone}`]" aria-labelledby="result-title">
      <div class="result-art"><AptitudeMascot :type="result.main" /></div>
      <div class="result-text">
        <span class="tone-badge">나의 직무 성향</span>
        <h2 id="result-title" class="result-title">{{ main.name }} · {{ main.character }}</h2>
        <p class="fs-5 fw-bold mb-2">{{ main.tagline }}</p>
        <p class="mb-3">{{ main.description }}</p>
        <div class="mb-2">
          <span v-for="item in main.strengths" :key="item" class="chip">{{ item }}</span>
        </div>
        <p class="small text-muted-cz mb-0">
          두 번째로 강한 성향은 <strong>{{ sub.name }}({{ sub.character }})</strong>이에요.
          {{ sub.tagline }}
        </p>
      </div>
    </section>

    <div class="row g-4 mt-0">
      <div class="col-lg-5">
        <section class="panel h-100" aria-labelledby="score-title">
          <h3 id="score-title" class="h5 fw-bold mb-3">성향 점수</h3>
          <ul class="scores">
            <li v-for="type in TYPE_ORDER" :key="type" :class="{ top: type === result.main }">
              <span class="score-name">{{ TYPES[type].name }}</span>
              <span class="score-bar" aria-hidden="true">
                <span
                  :style="{
                    width: `${(result.scores[type] / MAX_SCORE) * 100}%`,
                    background: TYPES[type].colors.badge,
                  }"
                ></span>
              </span>
              <span class="score-value">{{ result.scores[type] }} / {{ MAX_SCORE }}</span>
            </li>
          </ul>
          <p class="small text-muted-cz mb-0">결과 날짜 {{ result.date }}</p>
        </section>
      </div>
      <div class="col-lg-7">
        <section class="panel h-100" aria-labelledby="category-title">
          <h3 id="category-title" class="h5 fw-bold mb-1">{{ main.name }}에게 맞는 직종</h3>
          <p class="small text-muted-cz mb-3">
            희망 직무로 저장하면 공고 추천에서 이 직종의 공고가 위로 올라와요.
          </p>
          <ul class="categories">
            <li v-for="name in main.categories" :key="name" class="category">
              <div class="category-head">
                <div>
                  <strong>{{ name }}</strong>
                  <span class="d-block small text-muted-cz">{{ countLabel(name) }}</span>
                </div>
                <div class="d-flex flex-wrap gap-2">
                  <RouterLink
                    :to="{ path: '/jobs', query: { job_category: name, status: 'open' } }"
                    class="btn btn-outline-dark btn-sm"
                    >공고 보기</RouterLink
                  >
                  <template v-if="auth.isLoggedIn">
                    <span v-if="currentRole === name" class="btn btn-sm btn-success disabled">
                      희망 직무
                    </span>
                    <button
                      v-else
                      type="button"
                      class="btn btn-dark btn-sm"
                      :disabled="savingRole"
                      @click="askRole(name)"
                    >
                      희망 직무로 저장
                    </button>
                  </template>
                </div>
              </div>
              <div
                v-if="confirming === name"
                class="confirm"
                role="group"
                aria-label="희망 직무 변경 확인"
              >
                <p class="small mb-2">
                  지금 희망 직무 ‘{{ currentRole }}’을(를) ‘{{ name }}’(으)로 바꿀까요?
                </p>
                <div class="d-flex gap-2">
                  <button
                    type="button"
                    class="btn btn-dark btn-sm"
                    :disabled="savingRole"
                    @click="saveRole(name)"
                  >
                    {{ savingRole ? '저장 중…' : '바꾸기' }}
                  </button>
                  <button
                    type="button"
                    class="btn btn-outline-secondary btn-sm"
                    @click="confirming = ''"
                  >
                    취소
                  </button>
                </div>
              </div>
            </li>
          </ul>
          <p v-if="!auth.isLoggedIn" class="small mb-0">
            <RouterLink :to="{ name: 'login', query: { redirect: '/aptitude' } }">로그인</RouterLink
            >하면 결과를 희망 직무로 저장할 수 있어요.
          </p>
        </section>
      </div>
    </div>

    <div class="d-flex flex-wrap gap-2 mt-4">
      <button type="button" class="btn btn-dark" @click="start">다시 하기</button>
      <RouterLink to="/jobs" class="btn btn-outline-dark">전체 채용공고 보기</RouterLink>
    </div>
  </template>

  <p :class="['text-muted-cz small mt-4 mb-0', { 'text-center': phase !== 'result' }]">
    홀랜드 직업흥미 6유형을 참고해 만든 간단한 자가 진단이에요. 정식 검사가 아니니 참고로만 봐
    주세요. 결과는 지금 쓰는 브라우저에만 저장돼요.
  </p>
</template>

<style scoped>
.intro,
.quiz {
  max-width: 46rem;
  margin-inline: auto;
}
.intro-list {
  padding-left: 1.2rem;
  margin-bottom: 0;
}
.intro-list li + li {
  margin-top: 0.3rem;
}
.progress {
  height: 0.6rem;
  background: var(--cz-soft);
}
.progress-bar {
  background: var(--cz-primary);
  transition: width 0.25s ease;
}
.question {
  font-family: var(--cz-title-font);
  font-size: clamp(1.35rem, 3vw, 1.75rem);
  margin-bottom: 1.25rem;
  outline: none;
}
.options {
  display: grid;
  gap: 0.75rem;
}
.option {
  padding: 1rem 1.25rem;
  border: 2px solid var(--cz-line);
  border-radius: var(--cz-radius);
  background: #fff;
  color: var(--cz-ink);
  font-size: 1.05rem;
  text-align: left;
  transition:
    border-color 0.15s,
    background 0.15s,
    transform 0.15s;
}
.option:hover,
.option:focus-visible {
  border-color: var(--cz-primary);
  background: var(--cz-soft);
  transform: translateY(-2px);
}
.result {
  display: flex;
  align-items: center;
  gap: 2rem;
  background: linear-gradient(110deg, #fff 30%, var(--tone-soft));
}
.result-art {
  flex: 0 0 13rem;
}
.result-text {
  min-width: 0;
}
.result-title {
  font-family: var(--cz-title-font);
  font-size: clamp(1.6rem, 3.4vw, 2.3rem);
  margin: 0.6rem 0 0.4rem;
  overflow-wrap: anywhere;
}
.scores {
  list-style: none;
  padding: 0;
  margin: 0 0 1rem;
}
.scores li {
  display: grid;
  grid-template-columns: 4.5rem 1fr 3.2rem;
  align-items: center;
  gap: 0.75rem;
  padding: 0.35rem 0;
}
.scores li.top {
  font-weight: 800;
}
.score-bar {
  height: 0.75rem;
  border-radius: 999px;
  background: var(--cz-gray);
  overflow: hidden;
}
.score-bar span {
  display: block;
  height: 100%;
  border-radius: inherit;
}
.score-value {
  text-align: right;
  font-size: 0.9rem;
}
.categories {
  list-style: none;
  padding: 0;
  margin: 0 0 1rem;
}
.category {
  padding: 0.85rem 0;
  border-top: 1px solid var(--cz-line);
}
.category:first-child {
  border-top: 0;
  padding-top: 0;
}
.category-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}
.category strong {
  overflow-wrap: anywhere;
}
.confirm {
  margin-top: 0.75rem;
  padding: 0.75rem 1rem;
  border-radius: 0.8rem;
  background: var(--cz-soft);
}
@media (max-width: 767.98px) {
  .result {
    flex-direction: column;
    align-items: stretch;
    text-align: center;
  }
  .result-art {
    flex-basis: auto;
    width: 10rem;
    margin-inline: auto;
  }
}
</style>
