<script setup>
import { computed } from 'vue'

// 체크한 만큼 차오르는 게이지
const props = defineProps({
  items: { type: Array, required: true }, // [{ done }]
  label: { type: String, required: true },
})

const doneCount = computed(() => props.items.filter((item) => item.done).length)
const percent = computed(() =>
  props.items.length ? Math.round((doneCount.value / props.items.length) * 100) : 0,
)
</script>

<template>
  <div class="gauge">
    <div class="d-flex justify-content-between align-items-baseline mb-2">
      <span v-if="!items.length" class="text-muted-cz small">
        목표를 적고 체크하면 게이지가 차올라요.
      </span>
      <span v-else class="small">
        {{ percent === 100 ? '모두 이뤘어요! 🎉' : `${items.length}개 중 ${doneCount}개 달성` }}
      </span>
      <strong class="percent">{{ percent }}%</strong>
    </div>
    <div
      class="bar"
      role="progressbar"
      :aria-label="label"
      aria-valuemin="0"
      aria-valuemax="100"
      :aria-valuenow="percent"
    >
      <span :style="{ width: `${percent}%` }"></span>
    </div>
  </div>
</template>

<style scoped>
.gauge {
  margin-bottom: 1rem;
}
.percent {
  color: var(--cz-green-ink);
  font-size: 1.2rem;
}
.bar {
  height: 0.9rem;
  overflow: hidden;
  border-radius: 999px;
  background: var(--cz-soft);
}
.bar span {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: linear-gradient(90deg, #a9c888, var(--cz-primary));
  transition: width 0.5s ease;
}
@media (prefers-reduced-motion: reduce) {
  .bar span {
    transition: none;
  }
}
</style>
