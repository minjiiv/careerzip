<script setup>
import { computed, ref } from 'vue'
import { formatMonthDay } from '@/utils/date'
import { addDays, WEEKLY_POINT, weekOf } from '@/utils/goals'
import CheckList from '@/components/goals/CheckList.vue'
import GoalGauge from '@/components/goals/GoalGauge.vue'
import PeriodPicker from '@/components/goals/PeriodPicker.vue'

const props = defineProps({
  goals: { type: Array, required: true }, // [{ id, week, title, done }]
  reviews: { type: Object, required: true }, // { '월요일 날짜': { hours, good, lack, plan, done } }
  checks: { type: Object, required: true },
  goalHours: { type: [Number, String], default: '' },
  today: { type: String, required: true },
})
const emit = defineEmits(['add', 'toggle', 'edit', 'remove', 'update', 'update-goal-hours'])

const FIELDS = [
  { name: 'good', label: '잘한 점', placeholder: '예: 매일 NCS를 풀었다.' },
  { name: 'lack', label: '부족했던 점', placeholder: '예: 수리 영역 시간이 모자랐다.' },
  { name: 'plan', label: '다음 주 계획', placeholder: '예: 모의고사 1회, 자소서 1개 쓰기' },
]

const thisWeek = computed(() => weekOf(props.today)[0])
const selected = ref(thisWeek.value)
const days = computed(() => weekOf(selected.value))
const items = computed(() => props.goals.filter((goal) => goal.week === selected.value))
const review = computed(() => props.reviews[selected.value] ?? {})
const lastPlan = computed(() => props.reviews[addDays(selected.value, -7)]?.plan)
const routineCount = computed(() =>
  days.value.reduce((sum, date) => sum + (props.checks[date]?.length ?? 0), 0),
)
const written = computed(() => FIELDS.some((field) => review.value[field.name]?.trim()))

const update = (patch) => emit('update', selected.value, patch)
</script>

<template>
  <section aria-label="주간 점검">
    <div class="d-flex justify-content-between align-items-center gap-2 mb-3">
      <PeriodPicker
        unit="주"
        :next-disabled="selected >= thisWeek"
        @move="(step) => (selected = addDays(selected, step * 7))"
      >
        <strong class="week">{{ formatMonthDay(days[0]) }} ~ {{ formatMonthDay(days[6]) }}</strong>
      </PeriodPicker>
      <span v-if="review.done" class="tone-badge tone-green">점검 완료</span>
    </div>

    <p v-if="lastPlan" class="last-plan">
      <strong class="d-block small mb-1">지난주에 세운 계획</strong>{{ lastPlan }}
    </p>

    <GoalGauge :items="items" label="이번 주 달성률" />
    <CheckList
      :items="items"
      add-label="새 주간 목표"
      placeholder="이번 주 목표를 적고 Enter를 눌러 주세요"
      @add="(title) => emit('add', { week: selected, title })"
      @toggle="(id) => emit('toggle', id)"
      @edit="(id, title) => emit('edit', id, title)"
      @remove="(id) => emit('remove', id)"
    />

    <h3 class="h6 fw-bold border-top pt-4 mt-3 mb-3">한 주 돌아보기</h3>
    <div class="hours mb-3">
      공부 시간
      <input
        type="number"
        class="form-control form-control-sm"
        min="0"
        max="168"
        aria-label="이번 주 공부 시간"
        :value="review.hours"
        @input="update({ hours: $event.target.value })"
      />
      /
      <input
        type="number"
        class="form-control form-control-sm"
        min="0"
        max="168"
        placeholder="40"
        aria-label="주간 목표 시간"
        :value="goalHours"
        @input="emit('update-goal-hours', $event.target.value)"
      />
      시간
      <span class="text-muted-cz small ms-sm-3">오늘의 할 일은 {{ routineCount }}번 해냈어요.</span>
    </div>
    <div class="row g-3 mb-3">
      <div v-for="field in FIELDS" :key="field.name" class="col-md-4">
        <label :for="`review-${field.name}`" class="form-label">{{ field.label }}</label>
        <textarea
          :id="`review-${field.name}`"
          class="form-control"
          rows="4"
          maxlength="1000"
          :placeholder="field.placeholder"
          :value="review[field.name]"
          @input="update({ [field.name]: $event.target.value })"
        ></textarea>
      </div>
    </div>
    <div class="d-flex justify-content-end align-items-center gap-3">
      <span class="text-muted-cz small">적는 대로 저장돼요.</span>
      <button
        type="button"
        :class="['btn', review.done ? 'btn-outline-secondary' : 'btn-dark']"
        :disabled="!review.done && !written"
        @click="update({ done: !review.done })"
      >
        {{ review.done ? '완료 취소' : `점검 마치기 (+${WEEKLY_POINT}점)` }}
      </button>
    </div>
  </section>
</template>

<style scoped>
.week {
  font-size: 1.1rem;
}
.hours {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
}
.hours input {
  width: 5rem;
}
.last-plan {
  padding: 0.9rem 1.25rem;
  border-radius: 0.9rem;
  background: #fff8e8;
  white-space: pre-line;
  overflow-wrap: anywhere;
}

@media (max-width: 575.98px) {
  .week {
    font-size: 0.95rem;
  }
}
</style>
