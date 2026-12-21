<script setup>
import { computed, reactive, ref } from 'vue'
import ConfirmModal from '@/components/common/ConfirmModal.vue'
import LoadingSkeleton from '@/components/common/LoadingSkeleton.vue'
import TagInput from '@/components/common/TagInput.vue'

const editing = defineModel('editing', { type: Boolean, default: false })
const props = defineProps({
  analysis: { type: Object, default: null },
  loading: { type: Boolean, default: false },
  loadError: { type: String, default: '' },
  analyzing: { type: Boolean, default: false },
  analyzeError: { type: String, default: '' },
  saving: { type: Boolean, default: false },
  errors: { type: Object, default: () => ({}) },
})
const emit = defineEmits(['reload', 'analyze', 'save'])

const STAR_FIELDS = [
  { name: 'situation', tone: 'green', letter: 'S', label: '상황' },
  { name: 'task', tone: 'yellow', letter: 'T', label: '과제' },
  { name: 'action', tone: 'pink', letter: 'A', label: '행동' },
  { name: 'result', tone: 'blue', letter: 'R', label: '결과' },
]
// 서버 제한(experiences/serializers.py)과 값이 같아야 한다.
const MAX_ITEMS = 20
const MAX_ITEM_LENGTH = 500

const confirmReanalyze = ref(false)
const localErrors = ref({})
const fieldErrors = computed(() => ({ ...props.errors, ...localErrors.value }))
const form = reactive({
  situation: '',
  task: '',
  action: '',
  result: '',
  competency_tags: [],
  strengths: '',
  gaps: '',
})

function reanalyze() {
  confirmReanalyze.value = false
  emit('analyze')
}

function startEdit() {
  for (const { name } of STAR_FIELDS) form[name] = props.analysis[name]
  form.competency_tags = [...new Set(props.analysis.competency_tags)]
  form.strengths = props.analysis.strengths.join('\n')
  form.gaps = props.analysis.gaps.join('\n')
  localErrors.value = {}
  editing.value = true
}

const toLines = (text) =>
  text
    .split('\n')
    .map((line) => line.trim())
    .filter(Boolean)

function onSubmit() {
  const payload = {
    competency_tags: form.competency_tags,
    strengths: toLines(form.strengths),
    gaps: toLines(form.gaps),
  }
  const errs = {}
  for (const [name, items] of Object.entries(payload)) {
    if (items.length > MAX_ITEMS) errs[name] = `최대 ${MAX_ITEMS}개까지 입력할 수 있어요.`
    else if (items.some((item) => item.length > MAX_ITEM_LENGTH)) {
      errs[name] = `항목마다 ${MAX_ITEM_LENGTH}자까지 입력할 수 있어요.`
    }
  }
  for (const { name, label } of STAR_FIELDS) {
    payload[name] = form[name].trim()
    if (!payload[name]) errs[name] = `${label} 내용을 입력해 주세요.`
  }
  localErrors.value = errs
  if (!Object.keys(errs).length) emit('save', payload)
}
</script>

<template>
  <div class="panel">
    <div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-3">
      <h2 class="h5 fw-bold mb-0">AI STAR 분석</h2>
      <div v-if="analysis && !editing" class="d-flex gap-2">
        <button
          type="button"
          class="btn btn-outline-dark btn-sm"
          :disabled="analyzing"
          @click="startEdit"
        >
          결과 수정
        </button>
        <button
          type="button"
          class="btn btn-dark btn-sm"
          :disabled="analyzing"
          @click="confirmReanalyze = true"
        >
          {{ analyzing ? '분석 중…' : '다시 분석' }}
        </button>
      </div>
    </div>

    <LoadingSkeleton v-if="loading" />

    <div v-else-if="loadError" role="alert">
      <p class="small mb-2">{{ loadError }}</p>
      <button type="button" class="btn btn-outline-dark btn-sm" @click="emit('reload')">
        다시 불러오기
      </button>
    </div>

    <template v-else>
      <p v-if="analyzing" class="text-muted-cz small" role="status">분석 중… (최대 30초)</p>
      <div v-if="analyzeError" class="alert alert-danger small" role="alert">
        <p class="mb-2">
          {{ analyzeError }}
          <template v-if="analysis">기존 분석 결과는 그대로 있어요.</template>
        </p>
        <button type="button" class="btn btn-outline-danger btn-sm" @click="emit('analyze')">
          다시 시도
        </button>
      </div>

      <form v-if="editing" novalidate @submit.prevent="onSubmit">
        <div v-for="field in STAR_FIELDS" :key="field.name" class="mb-3">
          <label :for="`star-${field.name}`" class="form-label">
            {{ field.letter }} · {{ field.label }} <span class="text-danger">*</span>
          </label>
          <textarea
            :id="`star-${field.name}`"
            v-model="form[field.name]"
            class="form-control"
            :class="{ 'is-invalid': fieldErrors[field.name] }"
            rows="3"
            maxlength="10000"
          ></textarea>
          <div class="invalid-feedback">{{ fieldErrors[field.name] }}</div>
        </div>
        <div class="mb-3">
          <label for="star-tags" class="form-label">핵심 역량</label>
          <TagInput
            v-model="form.competency_tags"
            input-id="star-tags"
            placeholder="예: 협업 입력 후 Enter"
          />
          <div v-if="fieldErrors.competency_tags" class="text-danger small mt-1">
            {{ fieldErrors.competency_tags }}
          </div>
        </div>
        <div class="mb-3">
          <label for="star-strengths" class="form-label">강점 (한 줄에 하나씩)</label>
          <textarea
            id="star-strengths"
            v-model="form.strengths"
            class="form-control"
            :class="{ 'is-invalid': fieldErrors.strengths }"
            rows="3"
          ></textarea>
          <div class="invalid-feedback">{{ fieldErrors.strengths }}</div>
        </div>
        <div class="mb-4">
          <label for="star-gaps" class="form-label">보완점·확인 질문 (한 줄에 하나씩)</label>
          <textarea
            id="star-gaps"
            v-model="form.gaps"
            class="form-control"
            :class="{ 'is-invalid': fieldErrors.gaps }"
            rows="3"
          ></textarea>
          <div class="invalid-feedback">{{ fieldErrors.gaps }}</div>
        </div>
        <div class="d-flex justify-content-end gap-2">
          <button
            type="button"
            class="btn btn-outline-secondary"
            :disabled="saving"
            @click="editing = false"
          >
            취소
          </button>
          <button type="submit" class="btn btn-dark" :disabled="saving">
            {{ saving ? '저장 중…' : '저장' }}
          </button>
        </div>
      </form>

      <template v-else-if="analysis">
        <dl class="mb-3">
          <div v-for="field in STAR_FIELDS" :key="field.name" class="d-flex gap-3 mb-3">
            <dt :class="['star-letter', `tone-${field.tone}`]" :title="field.label">
              <span aria-hidden="true">{{ field.letter }}</span>
              <span class="visually-hidden">{{ field.label }}</span>
            </dt>
            <dd class="pre-line mb-0">{{ analysis[field.name] }}</dd>
          </div>
        </dl>
        <div class="summary row g-3 small">
          <div class="col-md-4">
            <h3 class="h6 small fw-bold">핵심 역량</h3>
            <span v-for="(tag, index) in analysis.competency_tags" :key="index" class="chip">
              {{ tag }}
            </span>
            <span v-if="!analysis.competency_tags.length">-</span>
          </div>
          <div class="col-md-4">
            <h3 class="h6 small fw-bold">강점</h3>
            <ul v-if="analysis.strengths.length" class="ps-3 mb-0">
              <li v-for="(item, index) in analysis.strengths" :key="index">{{ item }}</li>
            </ul>
            <span v-else>-</span>
          </div>
          <div class="col-md-4">
            <h3 class="h6 small fw-bold">보완점·확인 질문</h3>
            <ul v-if="analysis.gaps.length" class="ps-3 mb-0">
              <li v-for="(item, index) in analysis.gaps" :key="index">{{ item }}</li>
            </ul>
            <span v-else>-</span>
          </div>
        </div>
        <p class="text-muted-cz small mt-3 mb-0">
          AI가 정리한 내용이에요. 사실과 다른 부분은 ‘결과 수정’에서 고쳐 주세요.
        </p>
      </template>

      <div v-else class="empty-analysis">
        <p class="mb-1">아직 STAR 분석이 없어요.</p>
        <p class="text-muted-cz small">
          저장된 경험 내용으로 분석해요. 상황과 성과를 자세히 적을수록 결과가 좋아져요.
        </p>
        <button type="button" class="btn btn-dark" :disabled="analyzing" @click="emit('analyze')">
          {{ analyzing ? '분석 중…' : 'AI STAR 분석' }}
        </button>
      </div>
    </template>
  </div>

  <ConfirmModal
    :show="confirmReanalyze"
    title="다시 분석할까요?"
    message="새 분석 결과로 바뀌며, 직접 수정한 내용은 사라져요."
    confirm-label="다시 분석"
    @confirm="reanalyze"
    @cancel="confirmReanalyze = false"
  />
</template>

<style scoped>
.pre-line {
  white-space: pre-line;
  overflow-wrap: anywhere;
}
.star-letter {
  flex: 0 0 2rem;
  height: 2rem;
  line-height: 2rem;
  text-align: center;
  color: var(--tone-ink);
  background: var(--tone-bg);
  border-radius: 0.6rem;
}
.empty-analysis {
  background: var(--cz-soft);
  border-radius: 0.9rem;
  padding: 1.5rem;
  text-align: center;
}
.summary {
  margin: 1.25rem 0 0;
  padding: 0 0.75rem 1.1rem;
  border-radius: 0.9rem;
  background: #faf7f1;
}
</style>
