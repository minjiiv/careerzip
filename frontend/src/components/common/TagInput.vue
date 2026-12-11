<script setup>
import { ref } from 'vue'

const model = defineModel({ type: Array, default: () => [] })
defineProps({
  placeholder: { type: String, default: '입력 후 Enter' },
  inputId: { type: String, default: undefined },
})

const draft = ref('')

function add() {
  const value = draft.value.trim().replace(/,$/, '').trim()
  if (value && !model.value.includes(value)) model.value = [...model.value, value]
  draft.value = ''
}

function remove(index) {
  model.value = model.value.filter((_, i) => i !== index)
}

function onKeydown(event) {
  if (event.isComposing) return // 한글 조합 중 Enter 무시
  if (event.key === 'Enter' || event.key === ',') {
    event.preventDefault()
    add()
  } else if (event.key === 'Backspace' && !draft.value && model.value.length) {
    remove(model.value.length - 1)
  }
}
</script>

<template>
  <div class="tag-input form-control d-flex flex-wrap align-items-center gap-1">
    <span v-for="(tag, index) in model" :key="tag" class="chip mb-0">
      {{ tag }}
      <button
        type="button"
        class="btn-close btn-sm ms-1"
        aria-label="삭제"
        @click="remove(index)"
      />
    </span>
    <input
      :id="inputId"
      v-model="draft"
      class="flex-grow-1 border-0"
      :placeholder="placeholder"
      @keydown="onKeydown"
      @blur="add"
    />
  </div>
</template>

<style scoped>
.tag-input input {
  outline: none;
  min-width: 8rem;
}
.btn-close {
  font-size: 0.55rem;
  vertical-align: middle;
}
</style>
