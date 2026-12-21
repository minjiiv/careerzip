<script setup>
import { canEdit, canDelete } from '@/utils/community'
import { formatDateTime } from '@/utils/date'
import CommentForm from './CommentForm.vue'

defineProps({
  comments: { type: Array, required: true },
  user: { type: Object, default: null },
  editingId: { type: Number, default: null },
  errors: { type: Object, default: () => ({}) },
  busy: { type: Boolean, default: false },
})
defineEmits(['edit', 'save', 'cancel', 'delete'])
</script>

<template>
  <ul class="list-unstyled">
    <li v-for="comment in comments" :key="comment.id" class="comment-item">
      <p class="small">
        <strong>{{ comment.author.username }}</strong> · {{ formatDateTime(comment.created_at) }}
      </p>
      <CommentForm
        v-if="editingId === comment.id"
        :initial="comment"
        :errors="errors"
        :busy="busy"
        @submit="(data) => $emit('save', comment.id, data)"
        @cancel="$emit('cancel')"
      />
      <template v-else>
        <p class="comment-body">{{ comment.body }}</p>
        <div class="d-flex gap-2">
          <button
            v-if="canEdit(comment, user)"
            class="btn btn-outline-dark btn-sm"
            :disabled="busy"
            @click="$emit('edit', comment.id)"
          >
            댓글 수정
          </button>
          <button
            v-if="canDelete(comment, user)"
            class="btn btn-outline-danger btn-sm"
            :disabled="busy"
            @click="$emit('delete', comment.id)"
          >
            댓글 삭제
          </button>
        </div>
      </template>
    </li>
  </ul>
</template>

<style scoped>
.comment-body {
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
.comment-item {
  margin-bottom: 0.75rem;
  padding: 1rem 1.25rem;
  border-radius: 0.9rem;
  background: #faf7f1;
}
</style>
