<script setup>
import { RouterLink } from 'vue-router'
import { experienceTone, labelOf } from '@/utils/constants'
import { formatPeriod } from '@/utils/date'
import FolderArt from '@/components/common/FolderArt.vue'

defineProps({
  experience: { type: Object, required: true },
  compact: { type: Boolean, default: false }, // 홈에서는 소속·성과·키워드를 뺀다.
})
</script>

<template>
  <RouterLink
    :to="`/experiences/${experience.id}`"
    :class="['exp-card', `tone-${experienceTone(experience.id)}`, { compact }]"
  >
    <FolderArt class="art" :item="experience.category" />
    <div class="body">
      <h3 class="title">{{ experience.title }}</h3>
      <p class="meta">
        {{ labelOf('category', experience.category) }}
        <template v-if="experience.started_on">
          · {{ formatPeriod(experience.started_on, experience.ended_on) }}
        </template>
      </p>
      <template v-if="!compact">
        <p v-if="experience.organization" class="small mb-0">{{ experience.organization }}</p>
        <p v-if="experience.outcomes" class="outcomes small">{{ experience.outcomes }}</p>
        <div v-if="experience.keywords.length" class="mt-2">
          <span v-for="keyword in experience.keywords" :key="keyword" class="chip">
            {{ keyword }}
          </span>
        </div>
      </template>
    </div>
  </RouterLink>
</template>

<style scoped>
.exp-card {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-height: 19rem;
  padding: 1.25rem 1.1rem 1.1rem;
  border-radius: var(--cz-radius);
  background: linear-gradient(165deg, var(--tone-bg) 15%, var(--tone-fill));
  color: var(--cz-ink);
  text-decoration: none;
  transition:
    transform 0.2s ease,
    box-shadow 0.2s ease;
}
.compact {
  width: 13.5rem;
}
.art {
  width: min(100%, 12rem);
  margin-inline: auto;
}
.body {
  margin-top: auto;
  padding-top: 0.75rem;
}
.title {
  display: -webkit-box;
  overflow: hidden;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  margin: 0;
  font-size: 1.25rem;
  font-weight: 800;
  line-height: 1.3;
  overflow-wrap: anywhere;
  text-wrap: balance;
}
.meta {
  margin: 0.4rem 0 0;
  color: var(--tone-ink);
  font-size: 0.85rem;
  font-weight: 600;
}
.outcomes {
  display: -webkit-box;
  overflow: hidden;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  margin: 0.4rem 0 0;
}
.chip {
  border-color: transparent;
}
.exp-card:hover {
  box-shadow: 0 10px 24px rgba(70, 55, 40, 0.18);
}
@media (prefers-reduced-motion: no-preference) {
  .exp-card:hover {
    transform: translateY(-4px);
  }
  .exp-card:hover :deep(.item) {
    transform: translateY(-7px);
  }
}
@media (max-width: 575.98px) {
  .exp-card {
    min-height: 15.5rem;
    padding: 1rem 0.9rem;
  }
  .compact {
    width: 10.5rem;
  }
  .title {
    font-size: 1.08rem;
  }
}
</style>
