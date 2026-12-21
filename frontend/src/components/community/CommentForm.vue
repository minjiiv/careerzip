<script setup>
import { ref } from 'vue'

const props = defineProps({
  initial: { type: Object, default: null },
  errors: { type: Object, default: () => ({}) },
  busy: { type: Boolean, default: false },
})
defineEmits(['submit', 'cancel'])
const body = ref(props.initial?.body ?? '')
</script>

<template>
  <form @submit.prevent="$emit('submit', { body })">
    <label :for="`comment-body-${initial?.id ?? 'new'}`" class="form-label">댓글 내용</label>
    <textarea
      :id="`comment-body-${initial?.id ?? 'new'}`"
      v-model="body"
      class="form-control mb-2"
      rows="3"
      required
      :class="{ 'is-invalid': errors.body }"
    ></textarea>
    <div class="invalid-feedback">{{ errors.body }}</div>
    <div class="d-flex gap-2 justify-content-end">
      <button
        v-if="initial"
        class="btn btn-outline-secondary btn-sm"
        type="button"
        :disabled="busy"
        @click="$emit('cancel')"
      >
        취소
      </button>
      <button class="btn btn-dark btn-sm" type="submit" :disabled="busy">
        {{ busy ? '저장 중…' : initial ? '댓글 저장' : '댓글 등록' }}
      </button>
    </div>
  </form>
</template>
