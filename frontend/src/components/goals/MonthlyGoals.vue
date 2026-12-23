<script setup>
import { computed, ref } from 'vue'
import { addMonths } from '@/utils/goals'
import CheckList from '@/components/goals/CheckList.vue'
import GoalGauge from '@/components/goals/GoalGauge.vue'
import PeriodPicker from '@/components/goals/PeriodPicker.vue'

const props = defineProps({
  goals: { type: Array, required: true },
  currentMonth: { type: String, required: true }, // 'YYYY-MM'
  showSamples: { type: Boolean, required: true },
})
const emit = defineEmits(['add', 'toggle', 'edit', 'remove', 'add-samples'])

const selected = ref(props.currentMonth)
const items = computed(() => props.goals.filter((goal) => goal.month === selected.value))

// 이번 달부터 1년과, 목표를 적은 달, 지금 보고 있는 달을 고를 수 있다.
const months = computed(() => {
  const year = Array.from({ length: 12 }, (_, index) => addMonths(props.currentMonth, index))
  return [...new Set([...year, ...props.goals.map((goal) => goal.month), selected.value])].sort()
})
const fullLabel = (month) => `${month.slice(0, 4)}년 ${Number(month.slice(5))}월`
</script>

<template>
  <section aria-label="월별 목표">
    <div class="mb-3">
      <PeriodPicker unit="달" @move="(step) => (selected = addMonths(selected, step))">
        <select v-model="selected" class="month" aria-label="월 선택">
          <option v-for="month in months" :key="month" :value="month">
            {{ fullLabel(month) }}
          </option>
        </select>
      </PeriodPicker>
    </div>
    <GoalGauge :items="items" label="이달의 달성률" />

    <button
      v-if="!items.length && (showSamples || selected !== currentMonth)"
      type="button"
      class="btn btn-outline-dark btn-sm mb-3"
      @click="emit('add-samples', selected)"
    >
      추천 목표 추가
    </button>

    <CheckList
      :items="items"
      add-label="새 목표"
      placeholder="이달의 목표를 적고 Enter를 눌러 주세요"
      @add="(title) => emit('add', { month: selected, title })"
      @toggle="(id) => emit('toggle', id)"
      @edit="(id, title) => emit('edit', id, title)"
      @remove="(id) => emit('remove', id)"
    />
  </section>
</template>

<style scoped>
.month {
  font-family: var(--cz-title-font);
  padding: 0.25rem 0.5rem;
  border: 0;
  border-radius: 0.6rem;
  background: none;
  color: var(--cz-ink);
  font-size: 1.2rem;
  font-weight: 800;
  cursor: pointer;
}
.month:hover {
  background: var(--cz-soft);
}
</style>
