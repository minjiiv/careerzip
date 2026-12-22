<script setup>
import { computed } from 'vue'

const question = defineModel('question', { type: String, default: '' })
const draft = defineModel('draft', { type: String, default: '' })
const props = defineProps({
  // [{ id, title }]
  usedExperiences: { type: Array, default: () => [] },
  errors: { type: Object, default: () => ({}) },
  draftStatus: { type: String, default: '' },
  locked: { type: Boolean, default: false },
  busy: { type: Boolean, default: false },
})
const emit = defineEmits(['save', 'remove-experience'])

const length = computed(() => [...draft.value].length)
// 문항에 '700자'처럼 적혀 있으면 기준으로 보여준다. '500자 이상'은 최대 글자 수가 아니라 제외한다.
const limit = computed(() => {
  const found = [...question.value.matchAll(/(\d[\d,]*)\s*자(?!\s*이상)/g)]
    .map((match) => Number(match[1].replaceAll(',', '')))
    .filter((value) => value >= 100)
  return found.length ? Math.max(...found) : null
})
const fieldError = (name) => props.errors[name]
</script>

<template>
  <form class="panel" novalidate @submit.prevent="emit('save')">
    <fieldset :disabled="busy || locked">
      <div class="mb-3">
        <label for="essay-question" class="form-label">
          문항 <span class="text-danger">*</span>
        </label>
        <textarea
          id="essay-question"
          v-model="question"
          class="form-control"
          :class="{ 'is-invalid': fieldError('question') }"
          rows="2"
          placeholder="예: 팀 프로젝트에서 갈등을 해결한 경험을 서술하시오. (700자)"
        ></textarea>
        <div class="invalid-feedback">{{ fieldError('question') }}</div>
      </div>
      <div class="mb-3">
        <div class="d-flex justify-content-between align-items-baseline">
          <label for="essay-draft" class="form-label">초안</label>
          <span
            class="small"
            :class="limit && length > limit ? 'text-danger' : 'text-muted-cz'"
            data-testid="essay-length"
          >
            {{ length }}{{ limit ? ` / ${limit}` : '' }}자 (공백 포함)
          </span>
        </div>
        <textarea
          id="essay-draft"
          v-model="draft"
          class="form-control"
          :class="{ 'is-invalid': fieldError('draft') }"
          rows="14"
        ></textarea>
        <div class="invalid-feedback">{{ fieldError('draft') }}</div>
      </div>
      <div class="mb-3">
        <h2 class="h6 fw-bold">사용 경험</h2>
        <span v-for="item in usedExperiences" :key="item.id" class="chip">
          {{ item.title }}
          <button
            type="button"
            class="btn-close ms-1"
            :aria-label="`${item.title} 제거`"
            @click="emit('remove-experience', item.id)"
          ></button>
        </span>
        <p v-if="!usedExperiences.length" class="text-muted-cz small mb-0">
          추천받은 경험에서 ‘이 경험 사용’을 누르면 여기에 추가돼요.
        </p>
        <div v-if="fieldError('experience_ids')" class="text-danger small mt-1">
          {{ fieldError('experience_ids') }}
        </div>
      </div>
      <div class="d-flex justify-content-end align-items-center gap-3">
        <span v-if="draftStatus" class="text-muted-cz small" role="status">{{ draftStatus }}</span>
        <button type="submit" class="btn btn-dark">{{ busy ? '저장 중…' : '저장' }}</button>
      </div>
    </fieldset>
  </form>
</template>

<style scoped>
.btn-close {
  font-size: 0.55rem;
  vertical-align: middle;
}
</style>
