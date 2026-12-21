<script setup>
import { labelOf } from '@/utils/constants'
import { formatDateTime } from '@/utils/date'
import StatusBadge from '@/components/common/StatusBadge.vue'
import StageForm from './StageForm.vue'

defineProps({
  stages: { type: Array, required: true },
  editingId: { type: Number, default: null },
  errors: { type: Object, default: () => ({}) },
  busy: { type: Boolean, default: false },
})
const emit = defineEmits(['edit', 'save-stage', 'cancel-edit', 'delete-stage'])
</script>

<template>
  <ol class="timeline list-unstyled mb-0">
    <li v-for="stage in stages" :key="stage.id" class="timeline-item">
      <StageForm
        v-if="editingId === stage.id"
        :initial="stage"
        :errors="errors"
        :busy="busy"
        @submit="(payload) => emit('save-stage', stage.id, payload)"
        @cancel="emit('cancel-edit')"
      />
      <template v-else>
        <div class="d-flex align-items-center gap-2 flex-wrap">
          <strong>{{ labelOf('stage', stage.stage) }}</strong>
          <StatusBadge kind="outcome" :value="stage.outcome" />
          <span class="text-muted-cz small">
            {{ stage.scheduled_at ? formatDateTime(stage.scheduled_at) : '일정 미정' }}
          </span>
        </div>
        <p v-if="stage.memo" class="memo small mb-1 mt-1">{{ stage.memo }}</p>
        <div class="small">
          <button type="button" class="btn btn-link btn-sm p-0" @click="emit('edit', stage.id)">
            수정
          </button>
          <span class="text-muted-cz mx-1">·</span>
          <button
            type="button"
            class="btn btn-link btn-sm p-0 text-danger"
            @click="emit('delete-stage', stage.id)"
          >
            삭제
          </button>
        </div>
      </template>
    </li>
  </ol>
</template>

<style scoped>
.timeline {
  border-left: 2px solid var(--cz-line);
  margin-left: 0.5rem;
}
.timeline-item {
  position: relative;
  padding: 0 0 1.25rem 1.25rem;
}
.timeline-item::before {
  content: '';
  position: absolute;
  left: -7px;
  top: 0.35rem;
  width: 12px;
  height: 12px;
  border: 2px solid var(--cz-primary);
  border-radius: 50%;
  background: #fff;
}
.memo {
  white-space: pre-line;
  color: var(--cz-muted);
}
</style>
