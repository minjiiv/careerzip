<script setup>
import { RouterLink } from 'vue-router'
import { labelOf } from '@/utils/constants'
import { formatPeriod } from '@/utils/date'

defineProps({ experience: { type: Object, required: true } })
</script>

<template>
  <RouterLink :to="`/experiences/${experience.id}`" class="exp-card panel d-block h-100">
    <span class="chip">{{ labelOf('category', experience.category) }}</span>
    <h3 class="h6 fw-bold mt-2 mb-1">{{ experience.title }}</h3>
    <p class="text-muted-cz small mb-2">
      <span v-if="experience.organization">{{ experience.organization }} · </span>
      {{ formatPeriod(experience.started_on, experience.ended_on) }}
    </p>
    <p v-if="experience.outcomes" class="outcomes small mb-2">{{ experience.outcomes }}</p>
    <div>
      <span v-for="keyword in experience.keywords" :key="keyword" class="chip">
        {{ keyword }}
      </span>
    </div>
  </RouterLink>
</template>

<style scoped>
.exp-card {
  color: inherit;
  text-decoration: none;
  transition: border-color 0.15s;
}
.exp-card:hover {
  border-color: var(--cz-ink);
}
.outcomes {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
