<script setup>
import { reactive } from 'vue'
import { STAGE, STAGE_OUTCOME } from '@/utils/constants'
import { fromLocalInput, toLocalInput } from '@/utils/date'

const props = defineProps({
  initial: { type: Object, default: null },
  errors: { type: Object, default: () => ({}) },
  busy: { type: Boolean, default: false },
})
const emit = defineEmits(['submit', 'cancel'])

const src = props.initial ?? {}
const form = reactive({
  stage: src.stage ?? 'document',
  scheduled_at: toLocalInput(src.scheduled_at),
  outcome: src.outcome ?? 'pending',
  memo: src.memo ?? '',
})

function onSubmit() {
  emit('submit', { ...form, scheduled_at: fromLocalInput(form.scheduled_at) })
}
</script>

<template>
  <form class="stage-form" novalidate @submit.prevent="onSubmit">
    <div class="row g-2 mb-2">
      <div class="col-sm-3">
        <label class="form-label small" :for="`stage-${src.id ?? 'new'}`">단계</label>
        <select
          :id="`stage-${src.id ?? 'new'}`"
          v-model="form.stage"
          class="form-select form-select-sm"
          :class="{ 'is-invalid': errors.stage }"
        >
          <option v-for="s in STAGE" :key="s.value" :value="s.value">{{ s.label }}</option>
        </select>
        <div class="invalid-feedback">{{ errors.stage }}</div>
      </div>
      <div class="col-sm-5">
        <label class="form-label small" :for="`stage-at-${src.id ?? 'new'}`">일정</label>
        <input
          :id="`stage-at-${src.id ?? 'new'}`"
          v-model="form.scheduled_at"
          type="datetime-local"
          class="form-control form-control-sm"
          :class="{ 'is-invalid': errors.scheduled_at }"
        />
        <div class="invalid-feedback">{{ errors.scheduled_at }}</div>
      </div>
      <div class="col-sm-4">
        <label class="form-label small" :for="`stage-outcome-${src.id ?? 'new'}`">결과</label>
        <select
          :id="`stage-outcome-${src.id ?? 'new'}`"
          v-model="form.outcome"
          class="form-select form-select-sm"
          :class="{ 'is-invalid': errors.outcome }"
        >
          <option v-for="o in STAGE_OUTCOME" :key="o.value" :value="o.value">
            {{ o.label }}
          </option>
        </select>
        <div class="invalid-feedback">{{ errors.outcome }}</div>
      </div>
    </div>
    <label class="form-label small" :for="`stage-memo-${src.id ?? 'new'}`">메모</label>
    <textarea
      :id="`stage-memo-${src.id ?? 'new'}`"
      v-model="form.memo"
      class="form-control form-control-sm mb-2"
      :class="{ 'is-invalid': errors.memo }"
      rows="2"
      placeholder="예: 결과 발표 12/20, 면접 질문 메모"
    ></textarea>
    <div class="d-flex justify-content-end gap-2">
      <button type="button" class="btn btn-outline-secondary btn-sm" @click="emit('cancel')">
        취소
      </button>
      <button type="submit" class="btn btn-dark btn-sm" :disabled="busy">
        {{ busy ? '저장 중…' : '저장' }}
      </button>
    </div>
  </form>
</template>

<style scoped>
.stage-form {
  background: var(--cz-soft);
  border: 1px solid var(--cz-line);
  border-radius: 0.5rem;
  padding: 1rem;
}
</style>
