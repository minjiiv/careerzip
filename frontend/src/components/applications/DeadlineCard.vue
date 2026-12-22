<script setup>
import { RouterLink } from 'vue-router'
import { labelOf } from '@/utils/constants'
import { dDay, deadlineTone, formatMonthDay } from '@/utils/date'

defineProps({
  application: { type: Object, required: true },
  highlighted: { type: Boolean, default: false },
})
</script>

<template>
  <div
    class="deadline panel"
    :class="[`tone-${deadlineTone(application.deadline)}`, { highlighted }]"
  >
    <div class="deadline-info">
      <span class="d-day">{{ dDay(application.deadline) }}</span>
      <div>
        <h3 class="name">{{ application.company }} · {{ application.role }}</h3>
        <p class="text-muted-cz small mb-0">
          <time :datetime="application.deadline">{{ formatMonthDay(application.deadline) }}</time>
          마감 · {{ labelOf('status', application.status) }}
        </p>
      </div>
    </div>
    <div class="deadline-actions">
      <RouterLink
        v-if="highlighted"
        :to="{ name: 'essays', params: { id: application.id } }"
        class="btn btn-dark position-relative z-2"
      >
        자소서 열기
      </RouterLink>
      <RouterLink
        :to="{ name: 'application-detail', params: { id: application.id } }"
        class="btn btn-outline-dark stretched-link"
      >
        지원 상세<span class="visually-hidden">
          · {{ application.company }} · {{ application.role }}</span
        >
      </RouterLink>
    </div>
  </div>
</template>

<style scoped>
.deadline {
  position: relative;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem 1rem;
  padding: 1rem 1.25rem;
}
.deadline.highlighted {
  border-color: var(--tone-fill);
  background: var(--tone-soft);
}
.deadline-info {
  display: flex;
  flex: 1 1 20rem;
  min-width: 0;
  align-items: center;
  gap: 0.75rem;
}
.d-day {
  flex-shrink: 0;
  min-width: 4.25rem;
  padding: 0.35rem 0.6rem;
  border-radius: 0.65rem;
  background: var(--tone-bg);
  color: var(--tone-ink);
  font-family: var(--cz-title-font);
  font-size: 1.1rem;
  text-align: center;
}
.name {
  margin: 0 0 0.2rem;
  font-size: 1.1rem;
  overflow-wrap: anywhere;
}
.deadline-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}
@media (max-width: 575.98px) {
  .deadline {
    padding: 0.9rem;
  }
  .deadline-actions {
    flex-basis: 100%;
  }
}
</style>
