<script setup>
import { RouterLink } from 'vue-router'
import { labelOf } from '@/utils/constants'
import { dDay, deadlineTone, formatMonthDay } from '@/utils/date'

defineProps({
  application: { type: Object, required: true },
  rank: { type: Number, required: true }, // 마감이 가까운 순서
})
</script>

<template>
  <div :class="['deadline', `tone-${deadlineTone(application.deadline)}`]">
    <span class="rank" aria-hidden="true">{{ rank }}</span>
    <div class="card-body">
      <span class="d-day">{{ dDay(application.deadline) }}</span>
      <RouterLink :to="`/applications/${application.id}`" class="stretched-link name">
        {{ application.company }} · {{ application.role }}
      </RouterLink>
      <span class="meta">
        {{ formatMonthDay(application.deadline) }} · {{ labelOf('status', application.status) }}
      </span>
    </div>
  </div>
</template>

<style scoped>
.deadline {
  position: relative;
  display: flex;
  align-items: flex-end;
  height: 100%;
}
.rank {
  font-family: var(--cz-title-font);
  margin-right: -0.5rem;
  color: var(--tone-fill);
  font-size: 9rem;
  font-weight: 900;
  line-height: 0.8;
}
.card-body {
  z-index: 1;
  display: flex;
  flex-direction: column;
  width: 12.5rem;
  height: 100%;
  min-height: 10rem;
  padding: 1rem 1.1rem;
  border: 1px solid var(--tone-fill);
  border-radius: var(--cz-radius);
  background: var(--tone-soft);
}
.d-day {
  font-family: var(--cz-title-font);
  margin-bottom: 0.75rem;
  color: var(--tone-ink);
  font-size: 1.8rem;
  font-weight: 900;
  line-height: 1.1;
}
.name {
  display: -webkit-box;
  overflow: hidden;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  margin-top: auto;
  color: var(--cz-ink);
  font-weight: 700;
  text-decoration: none;
  overflow-wrap: anywhere;
}
.meta {
  margin-top: 0.25rem;
  color: var(--cz-muted);
  font-size: 0.85rem;
}
.deadline:hover .card-body {
  border-color: var(--tone-ink);
}
@media (max-width: 575.98px) {
  .rank {
    font-size: 7rem;
  }
  .card-body {
    width: 11rem;
  }
}
</style>
