<script setup>
import { ref } from 'vue'

// 메모장처럼 바로 적고 고치는 체크 목록. 월별 목표와 오늘의 할 일이 함께 쓴다.
defineProps({
  items: { type: Array, required: true }, // [{ id, title, done }]
  addLabel: { type: String, required: true },
  placeholder: { type: String, default: '' },
})
const emit = defineEmits(['add', 'toggle', 'edit', 'remove'])

const draft = ref('')

function onAdd() {
  const title = draft.value.trim()
  if (title) emit('add', title)
  draft.value = ''
}

function onEdit(item, event) {
  const title = event.target.value.trim()
  if (title && title !== item.title) emit('edit', item.id, title)
  else event.target.value = item.title // 비워 두면 원래 내용으로 되돌린다.
}

function onEnter(event) {
  if (event.isComposing) return // 한글을 조합하는 중의 Enter
  event.preventDefault()
  event.target.blur()
}
</script>

<template>
  <div>
    <ul class="list-unstyled mb-0">
      <li v-for="item in items" :key="item.id" class="check-row">
        <input
          type="checkbox"
          class="form-check-input"
          :checked="item.done"
          :aria-label="item.title"
          @change="emit('toggle', item.id)"
        />
        <!-- 숨은 복사본이 높이를 잡아 주어 긴 내용도 줄바꿈되어 모두 보인다. -->
        <span class="editable" :data-text="item.title">
          <textarea
            :value="item.title"
            :class="{ done: item.done }"
            :aria-label="`${item.title} 내용`"
            rows="1"
            maxlength="100"
            @keydown.enter="onEnter"
            @change="onEdit(item, $event)"
          ></textarea>
        </span>
        <button
          type="button"
          class="btn-close"
          :aria-label="`${item.title} 삭제`"
          @click="emit('remove', item.id)"
        ></button>
      </li>
    </ul>
    <form class="check-row add" @submit.prevent="onAdd">
      <span class="plus" aria-hidden="true">+</span>
      <input
        v-model="draft"
        maxlength="100"
        :aria-label="addLabel"
        :placeholder="placeholder"
        @blur="onAdd"
      />
    </form>
  </div>
</template>

<style scoped>
.check-row {
  display: flex;
  align-items: flex-start;
  gap: 0.75rem;
  padding: 0.6rem 0;
  border-bottom: 1px solid #f1ede5;
}
.form-check-input {
  flex-shrink: 0;
  width: 1.25rem;
  height: 1.25rem;
  margin-top: 0.12rem;
}
.editable {
  display: grid;
  flex: 1;
  min-width: 0;
}
.editable::after {
  content: attr(data-text) ' ';
  visibility: hidden;
}
.editable::after,
.editable textarea {
  grid-area: 1 / 1;
  width: 100%;
  padding: 0 0.25rem;
  border: 0;
  background: none;
  color: inherit;
  font: inherit;
  letter-spacing: inherit;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.editable textarea {
  overflow: hidden;
  resize: none;
}
.editable .done {
  color: var(--cz-muted);
  text-decoration: line-through;
}
.btn-close {
  flex-shrink: 0;
  margin-top: 0.3rem;
  font-size: 0.6rem;
  opacity: 0.35;
}
.btn-close:hover,
.btn-close:focus-visible {
  opacity: 1;
}
.add {
  border-bottom: 0;
}
.add input {
  flex: 1;
  min-width: 0;
  padding: 0 0.25rem;
  border: 0;
  background: none;
  color: inherit;
}
.add input::placeholder {
  color: #7d756d;
}
.plus {
  width: 1.25rem;
  color: var(--cz-primary);
  font-weight: 700;
  text-align: center;
}
.editable textarea:focus,
.add input:focus {
  outline: 0;
}
.check-row:has(textarea:focus),
.add:focus-within {
  border-bottom: 1px solid var(--cz-primary);
}
</style>
