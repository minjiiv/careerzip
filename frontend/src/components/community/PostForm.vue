<script setup>
import { reactive, watch } from 'vue'
import { POST_CATEGORY } from '@/utils/community'

const props = defineProps({
  initial: { type: Object, default: null },
  errors: { type: Object, default: () => ({}) },
  busy: { type: Boolean, default: false },
})
const emit = defineEmits(['submit', 'cancel', 'dirty'])
const form = reactive({
  title: props.initial?.title ?? '',
  category: props.initial?.category ?? 'information',
  body: props.initial?.body ?? '',
})
const initialSnapshot = JSON.stringify(form)
watch(form, () => emit('dirty', JSON.stringify(form) !== initialSnapshot), { immediate: true })
</script>

<template>
  <form @submit.prevent="$emit('submit', { ...form })">
    <div class="mb-3">
      <label for="post-title" class="form-label">제목</label>
      <input
        id="post-title"
        :disabled="busy"
        v-model.trim="form.title"
        class="form-control"
        maxlength="200"
        required
        :class="{ 'is-invalid': errors.title }"
      />
      <div class="invalid-feedback">{{ errors.title }}</div>
    </div>
    <div class="mb-3">
      <label for="post-category" class="form-label">분류</label>
      <select
        id="post-category"
        :disabled="busy"
        v-model="form.category"
        class="form-select"
        :class="{ 'is-invalid': errors.category }"
      >
        <option
          v-if="!POST_CATEGORY.some((item) => item.value === form.category)"
          :value="form.category"
        >
          {{ form.category }}
        </option>
        <option v-for="item in POST_CATEGORY" :key="item.value" :value="item.value">
          {{ item.label }}
        </option>
      </select>
      <div class="invalid-feedback">{{ errors.category }}</div>
    </div>
    <div class="mb-3">
      <label for="post-body" class="form-label">본문</label>
      <textarea
        id="post-body"
        :disabled="busy"
        v-model="form.body"
        class="form-control"
        rows="10"
        required
        :class="{ 'is-invalid': errors.body }"
      ></textarea>
      <div class="invalid-feedback">{{ errors.body }}</div>
      <p class="form-text">공개할 내용만 작성해 주세요.</p>
    </div>
    <div class="d-flex gap-2 justify-content-end">
      <button
        type="button"
        class="btn btn-outline-secondary"
        :disabled="busy"
        @click="$emit('cancel')"
      >
        취소
      </button>
      <button class="btn btn-dark" type="submit" :disabled="busy">
        {{ busy ? '저장 중…' : '게시글 저장' }}
      </button>
    </div>
  </form>
</template>
