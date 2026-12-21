<script setup>
import { computed } from 'vue'
import { RouterLink } from 'vue-router'
import { experienceTone, labelOf } from '@/utils/constants'
import { formatPeriod } from '@/utils/date'
import FolderIcon from '@/components/experiences/FolderIcon.vue'

const props = defineProps({
  experience: { type: Object, required: true },
  compact: { type: Boolean, default: false }, // 홈에서는 제목과 키워드 2개만 보여준다.
})

const keywords = computed(() =>
  props.compact ? props.experience.keywords.slice(0, 2) : props.experience.keywords,
)
</script>

<template>
  <RouterLink
    :to="`/experiences/${experience.id}`"
    :class="['exp-card', `tone-${experienceTone(experience.id)}`]"
  >
    <FolderIcon />
    <div class="body">
      <h3 class="title">{{ experience.title }}</h3>
      <p v-if="!compact" class="text-muted-cz small mb-2">
        {{ labelOf('category', experience.category) }} ·
        <span v-if="experience.organization">{{ experience.organization }} · </span>
        {{ formatPeriod(experience.started_on, experience.ended_on) }}
      </p>
      <p v-if="!compact && experience.outcomes" class="outcomes small mb-2">
        {{ experience.outcomes }}
      </p>
      <span v-for="keyword in keywords" :key="keyword" class="chip">{{ keyword }}</span>
    </div>
  </RouterLink>
</template>

<style scoped>
.exp-card {
  display: flex;
  gap: 0.9rem;
  height: 100%;
  padding: 1.35rem 1.25rem;
  border: 1px solid var(--tone-bg);
  border-radius: var(--cz-radius);
  background: var(--tone-soft);
  color: inherit;
  text-decoration: none;
  transition: border-color 0.15s;
}
.exp-card:hover {
  border-color: var(--tone-ink);
}
.body {
  min-width: 0;
}
.title {
  margin: 0.35rem 0 0.5rem;
  font-size: 1.1rem;
  font-weight: 700;
  overflow-wrap: anywhere;
}
.outcomes {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
