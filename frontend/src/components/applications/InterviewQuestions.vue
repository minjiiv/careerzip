<script setup>
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { fetchExperiences } from '@/api/experiences'
import { createInterviewQuestionSet, fetchInterviewQuestionSets } from '@/api/interviews'
import PaginationBar from '@/components/common/PaginationBar.vue'
import { formatDateTime } from '@/utils/date'
import { parseError } from '@/utils/errors'

const props = defineProps({ applicationId: { type: Number, required: true } })
const MAX_EXPERIENCES = 5
const experiences = ref([])
const experiencePage = ref(1)
const experienceCount = ref(0)
const experienceLoading = ref(true)
const experienceError = ref('')
const search = ref('')
const query = ref('')
const selected = ref([])
const selectedIds = computed(() => selected.value.map((experience) => experience.id))
const sets = ref([])
const historyPage = ref(1)
const historyCount = ref(0)
const historyLoading = ref(true)
const historyError = ref('')
const generating = ref(false)
const generateError = ref('')
const expandedId = ref(null)

async function loadExperiences(target = experiencePage.value) {
  experienceLoading.value = true
  experienceError.value = ''
  try {
    const { data } = await fetchExperiences({ page: target, q: query.value || undefined })
    experiences.value = data.results
    experienceCount.value = data.count
    experiencePage.value = target
  } catch (cause) {
    if (target > 1 && cause.response?.status === 404) return await loadExperiences(1)
    experienceError.value = parseError(cause).message
  } finally {
    experienceLoading.value = false
  }
}

async function loadHistory(target = historyPage.value) {
  historyLoading.value = true
  historyError.value = ''
  try {
    const { data } = await fetchInterviewQuestionSets(props.applicationId, { page: target })
    sets.value = data.results
    historyCount.value = data.count
    historyPage.value = target
  } catch (cause) {
    historyError.value = parseError(cause).message
  } finally {
    historyLoading.value = false
  }
}

onMounted(() => {
  loadExperiences()
  loadHistory()
})

function submitSearch() {
  query.value = search.value.trim()
  loadExperiences(1)
}

function toggle(experience) {
  if (selectedIds.value.includes(experience.id)) {
    selected.value = selected.value.filter((item) => item.id !== experience.id)
  } else if (selected.value.length < MAX_EXPERIENCES) {
    selected.value.push(experience)
  }
}

async function generate() {
  if (generating.value || !selectedIds.value.length) return
  generating.value = true
  generateError.value = ''
  try {
    const { data } = await createInterviewQuestionSet(props.applicationId, selectedIds.value)
    expandedId.value = data.id
    await loadHistory(1)
  } catch (cause) {
    const parsed = parseError(cause)
    generateError.value = parsed.fields.experience_ids || parsed.message
  } finally {
    generating.value = false
  }
}
</script>

<template>
  <section class="panel" aria-labelledby="interview-questions-title">
    <h2 id="interview-questions-title" class="h5 fw-bold">AI 예상 면접 질문</h2>
    <p class="small text-muted-cz mb-3">
      지원 직무와 선택한 경험으로 질문을 만들어요. 경험의 제목, 역할, 설명과 성과 일부를 AI에
      보내요.
    </p>

    <form class="d-flex gap-2 mb-3" role="search" @submit.prevent="submitSearch">
      <input
        v-model="search"
        type="search"
        class="form-control"
        aria-label="면접에 사용할 경험 검색"
        placeholder="경험 제목 또는 키워드"
        :disabled="experienceLoading || generating"
      />
      <button
        type="submit"
        class="btn btn-outline-dark"
        :disabled="experienceLoading || generating"
      >
        검색
      </button>
    </form>

    <p v-if="experienceLoading" class="small text-muted-cz" role="status">경험을 불러오는 중…</p>
    <div v-else-if="experienceError" class="alert alert-danger" role="alert">
      {{ experienceError }}
      <button type="button" class="btn btn-outline-dark btn-sm ms-2" @click="loadExperiences()">
        다시 시도
      </button>
    </div>
    <p v-else-if="!experiences.length" class="text-muted-cz">
      {{ query ? '검색 결과가 없어요.' : '등록한 경험이 없어요.' }}
      <RouterLink v-if="!query" :to="{ name: 'experiences' }">경험 보관함</RouterLink>
    </p>
    <fieldset v-else :disabled="generating" class="mb-3">
      <legend class="form-label fs-6 fw-bold">
        사용할 경험 선택 ({{ selected.length }}/{{ MAX_EXPERIENCES }})
      </legend>
      <label
        v-for="experience in experiences"
        :key="experience.id"
        class="d-flex align-items-start gap-2 mb-2"
      >
        <input
          type="checkbox"
          class="form-check-input flex-shrink-0"
          :checked="selectedIds.includes(experience.id)"
          :disabled="!selectedIds.includes(experience.id) && selected.length >= MAX_EXPERIENCES"
          @change="toggle(experience)"
        />
        <span class="text-break">{{ experience.title }}</span>
      </label>
      <PaginationBar :page="experiencePage" :count="experienceCount" @change="loadExperiences" />
    </fieldset>

    <ul
      v-if="selected.length"
      class="list-unstyled d-flex gap-2 flex-wrap mb-3"
      aria-label="선택한 경험"
    >
      <li v-for="experience in selected" :key="experience.id">
        <button
          type="button"
          class="btn btn-outline-secondary btn-sm text-break"
          :aria-label="`${experience.title} 선택 해제`"
          :disabled="generating"
          @click="toggle(experience)"
        >
          {{ experience.title }} ×
        </button>
      </li>
    </ul>
    <button
      type="button"
      class="btn btn-dark mb-3"
      :disabled="generating || !selected.length"
      @click="generate"
    >
      {{ generating ? '질문 생성 중…' : '질문 생성' }}
    </button>
    <p v-if="generateError" class="alert alert-danger" role="alert">{{ generateError }}</p>

    <h3 class="h6 fw-bold mt-3">생성 이력</h3>
    <p v-if="historyLoading" class="small text-muted-cz mb-0" role="status">
      생성 이력을 불러오는 중…
    </p>
    <div v-else-if="historyError" class="alert alert-danger mb-0" role="alert">
      {{ historyError }}
      <button type="button" class="btn btn-outline-dark btn-sm ms-2" @click="loadHistory()">
        다시 시도
      </button>
    </div>
    <p v-else-if="!sets.length" class="text-muted-cz mb-0">생성한 면접 질문이 없어요.</p>
    <template v-else>
      <details
        v-for="questionSet in sets"
        :key="questionSet.id"
        :open="questionSet.id === expandedId"
        class="border-top py-2"
      >
        <summary class="fw-bold">
          <time :datetime="questionSet.created_at">{{
            formatDateTime(questionSet.created_at)
          }}</time>
          <span class="small text-muted-cz ms-2">질문 {{ questionSet.questions.length }}개</span>
        </summary>
        <ol class="mt-3 mb-0 ps-4">
          <li v-for="item in questionSet.questions" :key="item.question" class="mb-3 text-break">
            <p class="fw-bold mb-2">{{ item.question }}</p>
            <dl class="small mb-0">
              <dt>꼬리질문</dt>
              <dd>{{ item.follow_up }}</dd>
              <dt>질문 의도</dt>
              <dd>{{ item.intent }}</dd>
            </dl>
          </li>
        </ol>
      </details>
      <PaginationBar
        v-if="!generating"
        :page="historyPage"
        :count="historyCount"
        @change="loadHistory"
      />
    </template>
  </section>
</template>
