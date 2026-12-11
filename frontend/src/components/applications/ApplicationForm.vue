<script setup>
import { reactive, ref } from 'vue'
import { APPLICATION_STATUS } from '@/utils/constants'

const props = defineProps({
  initial: { type: Object, default: null },
  errors: { type: Object, default: () => ({}) },
  busy: { type: Boolean, default: false },
  submitLabel: { type: String, default: '등록' },
})
const emit = defineEmits(['submit', 'cancel'])

const src = props.initial ?? {}
const form = reactive({
  company: src.company ?? '',
  role: src.role ?? '',
  posting_url: src.posting_url ?? '',
  deadline: src.deadline ?? '',
  status: src.status ?? 'planned',
  values: src.values ?? '',
})
const localErrors = ref({})

function fieldError(name) {
  return localErrors.value[name] || props.errors[name]
}

function onSubmit() {
  const errs = {}
  if (!form.company.trim()) errs.company = '기업명을 입력해 주세요.'
  if (!form.role.trim()) errs.role = '직무를 입력해 주세요.'
  if (form.posting_url && !/^https?:\/\//.test(form.posting_url)) {
    errs.posting_url = 'http:// 또는 https://로 시작하는 주소를 입력해 주세요.'
  }
  localErrors.value = errs
  if (Object.keys(errs).length) return
  emit('submit', {
    ...form,
    company: form.company.trim(),
    role: form.role.trim(),
    posting_url: form.posting_url.trim(),
    deadline: form.deadline || null,
  })
}
</script>

<template>
  <form novalidate @submit.prevent="onSubmit">
    <div class="row g-3 mb-3">
      <div class="col-6">
        <label for="app-company" class="form-label">
          기업명 <span class="text-danger">*</span>
        </label>
        <input
          id="app-company"
          v-model="form.company"
          class="form-control"
          :class="{ 'is-invalid': fieldError('company') }"
          maxlength="200"
        />
        <div class="invalid-feedback">{{ fieldError('company') }}</div>
      </div>
      <div class="col-6">
        <label for="app-role" class="form-label">직무 <span class="text-danger">*</span></label>
        <input
          id="app-role"
          v-model="form.role"
          class="form-control"
          :class="{ 'is-invalid': fieldError('role') }"
          maxlength="150"
        />
        <div class="invalid-feedback">{{ fieldError('role') }}</div>
      </div>
    </div>
    <div class="row g-3 mb-3">
      <div class="col-6">
        <label for="app-deadline" class="form-label">마감일</label>
        <input
          id="app-deadline"
          v-model="form.deadline"
          type="date"
          class="form-control"
          :class="{ 'is-invalid': fieldError('deadline') }"
        />
        <div class="invalid-feedback">{{ fieldError('deadline') }}</div>
      </div>
      <div class="col-6">
        <label for="app-status" class="form-label">진행 상태</label>
        <select
          id="app-status"
          v-model="form.status"
          class="form-select"
          :class="{ 'is-invalid': fieldError('status') }"
        >
          <option v-for="s in APPLICATION_STATUS" :key="s.value" :value="s.value">
            {{ s.label }}
          </option>
        </select>
        <div class="invalid-feedback">{{ fieldError('status') }}</div>
      </div>
    </div>
    <div class="mb-3">
      <label for="app-url" class="form-label">공고 URL</label>
      <input
        id="app-url"
        v-model="form.posting_url"
        type="url"
        class="form-control"
        :class="{ 'is-invalid': fieldError('posting_url') }"
        maxlength="500"
        placeholder="https://"
      />
      <div class="invalid-feedback">{{ fieldError('posting_url') }}</div>
    </div>
    <div class="mb-4">
      <label for="app-values" class="form-label">기업 인재상</label>
      <textarea
        id="app-values"
        v-model="form.values"
        class="form-control"
        :class="{ 'is-invalid': fieldError('values') }"
        rows="3"
        placeholder="자기소개서 경험 매칭에 사용돼요."
      ></textarea>
      <div class="invalid-feedback">{{ fieldError('values') }}</div>
    </div>
    <div class="d-flex justify-content-end gap-2">
      <button type="button" class="btn btn-outline-secondary" @click="emit('cancel')">취소</button>
      <button type="submit" class="btn btn-dark" :disabled="busy">
        {{ busy ? '저장 중…' : submitLabel }}
      </button>
    </div>
  </form>
</template>
