<script setup>
import { RouterLink } from 'vue-router'

defineProps({ job: { type: Object, required: true } }) // 추천 공고
</script>

<template>
  <div class="job panel">
    <span class="tone-badge tone-green">{{ job.score }}점</span>
    <RouterLink :to="`/jobs/${job.id}`" class="title-link stretched-link title">{{
      job.title
    }}</RouterLink>
    <div class="reason">
      <span v-if="job.matched_role" class="d-block">직무: {{ job.matched_role }}</span>
      <span v-if="job.matched_keywords?.length" class="d-block">
        일치 기술·역량: {{ job.matched_keywords.join(', ') }}
      </span>
    </div>
  </div>
</template>

<style scoped>
.job {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  width: min(19rem, 78vw);
  height: 100%;
  min-height: 11rem;
  padding: 1.2rem;
}
.job:hover {
  border-color: var(--cz-primary);
}
.title {
  display: -webkit-box;
  overflow: hidden;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  margin: 0.75rem 0;
  font-family: var(--cz-title-font);
  font-size: 1.1rem;
  overflow-wrap: anywhere;
}
.reason {
  margin-top: auto;
  color: var(--cz-muted);
  font-size: 0.85rem;
}
</style>
