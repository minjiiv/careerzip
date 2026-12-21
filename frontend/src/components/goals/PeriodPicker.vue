<script setup>
import AppIcon from '@/components/common/AppIcon.vue'

// ‹ 기간 › 이동 버튼. 가운데에는 월 선택이나 주 이름을 넣는다.
defineProps({
  unit: { type: String, required: true }, // 달 | 주
  nextDisabled: { type: Boolean, default: false },
})
const emit = defineEmits(['move'])
</script>

<template>
  <div class="d-flex align-items-center gap-1">
    <button type="button" class="arrow" :aria-label="`이전 ${unit}`" @click="emit('move', -1)">
      <AppIcon name="chevron" class="prev" />
    </button>
    <slot />
    <button
      type="button"
      class="arrow"
      :aria-label="`다음 ${unit}`"
      :disabled="nextDisabled"
      @click="emit('move', 1)"
    >
      <AppIcon name="chevron" />
    </button>
  </div>
</template>

<style scoped>
.arrow {
  display: grid;
  place-items: center;
  width: 2.25rem;
  height: 2.25rem;
  border: 0;
  border-radius: 50%;
  background: none;
  color: var(--cz-green-ink);
  font-size: 1.2rem;
}
.arrow:hover {
  background: var(--cz-soft);
}
.arrow:disabled {
  background: none;
  opacity: 0.3;
}
.prev {
  transform: rotate(180deg);
}
</style>
