<script setup>
import { reactive, ref } from 'vue'
import { EXPERIENCE_CATEGORY } from '@/utils/constants'
import TagInput from '@/components/common/TagInput.vue'

const props = defineProps({
  initial: { type: Object, default: null },
  errors: { type: Object, default: () => ({}) },
  busy: { type: Boolean, default: false },
  submitLabel: { type: String, default: '등록' },
})
const emit = defineEmits(['submit', 'cancel'])

const src = props.initial ?? {}
const form = reactive({
  category: src.category ?? 'project',
  title: src.title ?? '',
  organization: src.organization ?? '',
  role: src.role ?? '',
  started_on: src.started_on ?? '',
  ended_on: src.ended_on ?? '',
  description: src.description ?? '',
  outcomes: src.outcomes ?? '',
  keywords: [...(src.keywords ?? [])],
})
const localErrors = ref({})

function fieldError(name) {
  return localErrors.value[name] || props.errors[name]
}

function onSubmit() {
  const errs = {}
  if (!form.title.trim()) errs.title = '제목을 입력해 주세요.'
  if (!form.started_on) errs.started_on = '시작일을 입력해 주세요.'
  if (form.started_on && form.ended_on && form.ended_on < form.started_on) {
    errs.ended_on = '종료일은 시작일 이후여야 합니다.'
  }
  localErrors.value = errs
  if (Object.keys(errs).length) return
  emit('submit', { ...form, title: form.title.trim(), ended_on: form.ended_on || null })
}
</script>

<template>
  <form novalidate @submit.prevent="onSubmit">
    <div class="row g-3 mb-3">
      <div class="col-6">
        <label for="exp-category" class="form-label">분류</label>
        <select id="exp-category" v-model="form.category" class="form-select">
          <option v-for="c in EXPERIENCE_CATEGORY" :key="c.value" :value="c.value">
            {{ c.label }}
          </option>
        </select>
      </div>
      <div class="col-6">
        <label for="exp-org" class="form-label">소속</label>
        <input
          id="exp-org"
          v-model.trim="form.organization"
          class="form-control"
          :class="{ 'is-invalid': fieldError('organization') }"
          maxlength="200"
          placeholder="예: SSAFY"
        />
        <div class="invalid-feedback">{{ fieldError('organization') }}</div>
      </div>
    </div>
    <div class="mb-3">
      <label for="exp-title" class="form-label">제목 <span class="text-danger">*</span></label>
      <input
        id="exp-title"
        v-model="form.title"
        class="form-control"
        :class="{ 'is-invalid': fieldError('title') }"
        maxlength="200"
      />
      <div class="invalid-feedback">{{ fieldError('title') }}</div>
    </div>
    <div class="row g-3 mb-3">
      <div class="col-6">
        <label for="exp-start" class="form-label">
          시작일 <span class="text-danger">*</span>
        </label>
        <input
          id="exp-start"
          v-model="form.started_on"
          type="date"
          class="form-control"
          :class="{ 'is-invalid': fieldError('started_on') }"
        />
        <div class="invalid-feedback">{{ fieldError('started_on') }}</div>
      </div>
      <div class="col-6">
        <label for="exp-end" class="form-label">종료일</label>
        <input
          id="exp-end"
          v-model="form.ended_on"
          type="date"
          class="form-control"
          :class="{ 'is-invalid': fieldError('ended_on') }"
        />
        <div class="invalid-feedback">{{ fieldError('ended_on') }}</div>
      </div>
    </div>
    <div class="mb-3">
      <label for="exp-role" class="form-label">역할</label>
      <input
        id="exp-role"
        v-model.trim="form.role"
        class="form-control"
        :class="{ 'is-invalid': fieldError('role') }"
        maxlength="200"
      />
      <div class="invalid-feedback">{{ fieldError('role') }}</div>
    </div>
    <div class="mb-3">
      <label for="exp-desc" class="form-label">상황·수행 내용</label>
      <textarea
        id="exp-desc"
        v-model="form.description"
        class="form-control"
        :class="{ 'is-invalid': fieldError('description') }"
        rows="4"
      ></textarea>
      <div class="invalid-feedback">{{ fieldError('description') }}</div>
    </div>
    <div class="mb-3">
      <label for="exp-outcomes" class="form-label">성과 (수치 포함 권장)</label>
      <textarea
        id="exp-outcomes"
        v-model="form.outcomes"
        class="form-control"
        :class="{ 'is-invalid': fieldError('outcomes') }"
        rows="3"
      ></textarea>
      <div class="invalid-feedback">{{ fieldError('outcomes') }}</div>
    </div>
    <div class="mb-4">
      <label for="exp-keywords" class="form-label">키워드</label>
      <TagInput
        v-model="form.keywords"
        input-id="exp-keywords"
        placeholder="예: 협업 입력 후 Enter"
      />
      <div v-if="fieldError('keywords')" class="text-danger small mt-1">
        {{ fieldError('keywords') }}
      </div>
    </div>
    <div class="d-flex justify-content-end gap-2">
      <button type="button" class="btn btn-outline-secondary" @click="emit('cancel')">취소</button>
      <button type="submit" class="btn btn-dark" :disabled="busy">
        {{ busy ? '저장 중…' : submitLabel }}
      </button>
    </div>
  </form>
</template>
