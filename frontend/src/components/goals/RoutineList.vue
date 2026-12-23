<script setup>
import { computed } from 'vue'
import { formatMonthDay } from '@/utils/date'
import { weekOf } from '@/utils/goals'
import CheckList from '@/components/goals/CheckList.vue'

const props = defineProps({
  routines: { type: Array, required: true },
  today: { type: String, required: true }, // 'YYYY-MM-DD'
  checks: { type: Object, required: true }, // { 'YYYY-MM-DD': [id] }
  showSamples: { type: Boolean, required: true },
})
const emit = defineEmits(['add', 'toggle', 'edit', 'remove', 'add-samples'])

const items = computed(() => {
  const checked = props.checks[props.today] ?? []
  return props.routines.map((item) => ({ ...item, done: checked.includes(item.id) }))
})
const doneCount = computed(() => items.value.filter((item) => item.done).length)

// 월요일부터 일요일까지 하루에 마친 개수
const week = computed(() =>
  weekOf(props.today).map((date, index) => ({
    name: '월화수목금토일'[index],
    date,
    count: props.checks[date]?.length ?? 0,
  })),
)
</script>

<template>
  <section class="panel h-100" aria-label="오늘의 할 일">
    <div class="d-flex justify-content-between align-items-center gap-2 mb-3">
      <div>
        <h2 class="h5 fw-bold mb-0">오늘의 할 일</h2>
        <span class="text-muted-cz small">{{ formatMonthDay(today) }} · 매일 새로 시작해요</span>
      </div>
      <span class="tone-badge tone-green">{{ doneCount }} / {{ routines.length }}</span>
    </div>

    <ol class="week">
      <li v-for="day in week" :key="day.date" :class="{ today: day.date === today }">
        <span class="small">{{ day.name }}</span>
        <span :class="['dot', { filled: day.count }]">
          {{ day.count || '' }}<span class="visually-hidden">개 완료</span>
        </span>
      </li>
    </ol>

    <button
      v-if="showSamples && !items.length"
      type="button"
      class="btn btn-outline-dark btn-sm mb-3"
      @click="emit('add-samples')"
    >
      추천 할 일 추가
    </button>

    <CheckList
      :items="items"
      add-label="새 할 일"
      placeholder="매일 할 일을 적고 Enter를 눌러 주세요"
      @add="(title) => emit('add', title)"
      @toggle="(id) => emit('toggle', id)"
      @edit="(id, title) => emit('edit', id, title)"
      @remove="(id) => emit('remove', id)"
    />
  </section>
</template>

<style scoped>
.week {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  margin: 0 0 1rem;
  padding: 0.75rem 0.25rem;
  border-radius: 0.9rem;
  background: #faf7f1;
  list-style: none;
  text-align: center;
}
.week li {
  display: grid;
  justify-items: center;
  gap: 0.25rem;
  color: var(--cz-muted);
}
.week .today {
  color: var(--cz-green-ink);
  font-weight: 700;
}
.dot {
  display: grid;
  place-items: center;
  width: 1.9rem;
  height: 1.9rem;
  border: 1px dashed #cfc7b9;
  border-radius: 50%;
  font-size: 0.85rem;
}
.dot.filled {
  border: 0;
  background: #cfe0b9;
  color: var(--cz-green-ink);
  font-weight: 700;
}
.today .dot {
  outline: 2px solid var(--cz-primary);
  outline-offset: 1px;
}
</style>
