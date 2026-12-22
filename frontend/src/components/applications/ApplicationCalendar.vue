<script setup>
import { computed, ref, watch } from 'vue'
import { RouterLink } from 'vue-router'
import AppIcon from '@/components/common/AppIcon.vue'
import { formatDate, formatMonthDay } from '@/utils/date'

const props = defineProps({
  month: { type: String, required: true }, // 'YYYY-MM'
  // [{ key, date: 'YYYY-MM-DD', tone, label, title, time, to }]
  events: { type: Array, default: () => [] },
})
const emit = defineEmits(['change-month'])

const MAX_CHIPS = 2
const WEEKDAYS = '일월화수목금토'
const today = formatDate(new Date())

const year = computed(() => Number(props.month.slice(0, 4)))
const monthIndex = computed(() => Number(props.month.slice(5, 7)) - 1)
const title = computed(() => `${year.value}년 ${monthIndex.value + 1}월`)

const byDate = computed(() => {
  const map = {}
  for (const event of props.events) (map[event.date] ??= []).push(event)
  return map
})

// 일요일부터 시작하는 주 단위 칸. 이번 달이 아닌 날은 비워 둔다.
const weeks = computed(() => {
  const first = new Date(year.value, monthIndex.value, 1)
  const days = new Date(year.value, monthIndex.value + 1, 0).getDate()
  const cells = Array(first.getDay()).fill(null)
  for (let day = 1; day <= days; day += 1) {
    const date = formatDate(new Date(year.value, monthIndex.value, day))
    cells.push({ day, date, events: byDate.value[date] ?? [] })
  }
  while (cells.length % 7) cells.push(null)
  return Array.from({ length: cells.length / 7 }, (_, i) => cells.slice(i * 7, i * 7 + 7))
})

const selected = ref('')
// 달이 바뀌면 오늘, 아니면 첫 일정이 있는 날, 그것도 없으면 1일을 고른다.
watch(
  () => [props.month, props.events],
  () => {
    if (selected.value.startsWith(props.month)) return
    const firstEvent = Object.keys(byDate.value)
      .filter((date) => date.startsWith(props.month))
      .sort()[0]
    selected.value = today.startsWith(props.month) ? today : (firstEvent ?? `${props.month}-01`)
  },
  { immediate: true },
)
const selectedEvents = computed(() => byDate.value[selected.value] ?? [])
const monthCount = computed(
  () => props.events.filter((event) => event.date.startsWith(props.month)).length,
)

function shift(delta) {
  const d = new Date(year.value, monthIndex.value + delta, 1)
  emit('change-month', formatDate(d).slice(0, 7))
}
function goToday() {
  selected.value = today
  emit('change-month', today.slice(0, 7))
}
const dayLabel = (cell) =>
  `${formatMonthDay(cell.date)}${cell.date === today ? ', 오늘' : ''}, 일정 ${cell.events.length}개`
</script>

<template>
  <section class="panel calendar" aria-labelledby="calendar-title">
    <div class="calendar-head">
      <button
        type="button"
        class="btn btn-outline-dark btn-sm"
        aria-label="이전 달"
        @click="shift(-1)"
      >
        <AppIcon name="chevron" class="flip" />
      </button>
      <h2 id="calendar-title" class="h4 mb-0">{{ title }}</h2>
      <button
        type="button"
        class="btn btn-outline-dark btn-sm"
        aria-label="다음 달"
        @click="shift(1)"
      >
        <AppIcon name="chevron" />
      </button>
      <button type="button" class="btn btn-link btn-sm ms-auto" @click="goToday">오늘</button>
    </div>
    <p class="text-muted-cz small mb-3">
      이번 달 일정 {{ monthCount }}개 · 날짜를 누르면 아래에 그날 일정이 보여요.
    </p>

    <table class="grid">
      <thead>
        <tr>
          <th
            v-for="(name, index) in WEEKDAYS"
            :key="name"
            scope="col"
            :class="{ sun: index === 0 }"
          >
            {{ name }}
          </th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="(week, w) in weeks" :key="w">
          <td v-for="(cell, d) in week" :key="d">
            <button
              v-if="cell"
              type="button"
              :class="['day', { today: cell.date === today, selected: cell.date === selected }]"
              :aria-label="dayLabel(cell)"
              :aria-pressed="cell.date === selected"
              @click="selected = cell.date"
            >
              <span :class="['num', { sun: d === 0 }]">{{ cell.day }}</span>
              <span
                v-for="event in cell.events.slice(0, MAX_CHIPS)"
                :key="event.key"
                :class="['chip-event', `tone-${event.tone}`]"
                aria-hidden="true"
              >
                <b>{{ event.label }}</b> {{ event.title }}
              </span>
              <span v-if="cell.events.length > MAX_CHIPS" class="more" aria-hidden="true">
                +{{ cell.events.length - MAX_CHIPS }}
              </span>
              <span class="dots" aria-hidden="true">
                <i v-for="event in cell.events" :key="event.key" :class="`tone-${event.tone}`"></i>
              </span>
            </button>
          </td>
        </tr>
      </tbody>
    </table>

    <div class="day-list" aria-live="polite">
      <h3 class="h6 fw-bold mb-2">{{ formatMonthDay(selected) }} 일정</h3>
      <p v-if="!selectedEvents.length" class="text-muted-cz small mb-0">이날은 일정이 없어요.</p>
      <ul v-else class="list-unstyled mb-0">
        <li v-for="event in selectedEvents" :key="event.key" class="event-row">
          <span :class="['tone-badge', `tone-${event.tone}`]">{{ event.label }}</span>
          <RouterLink :to="event.to" class="title-link">{{ event.title }}</RouterLink>
          <span v-if="event.time" class="text-muted-cz small">{{ event.time }}</span>
        </li>
      </ul>
    </div>
  </section>
</template>

<style scoped>
.calendar-head {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  margin-bottom: 0.4rem;
}
.calendar-head h2 {
  white-space: nowrap;
}
.flip {
  transform: rotate(180deg);
}
.grid {
  width: 100%;
  table-layout: fixed;
  border-collapse: separate;
  border-spacing: 0.3rem;
}
.grid th {
  color: var(--cz-muted);
  font-size: 0.85rem;
  font-weight: 600;
  text-align: center;
}
.sun {
  color: var(--cz-danger);
}
.grid td {
  padding: 0;
  vertical-align: top;
}
.day {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  width: 100%;
  height: 6.2rem;
  padding: 0.35rem;
  overflow: hidden;
  border: 1px solid var(--cz-line);
  border-radius: 0.75rem;
  background: #fff;
  color: inherit;
  text-align: left;
}
.day:hover {
  border-color: var(--cz-primary);
}
.day.selected {
  border-color: var(--cz-primary);
  box-shadow: 0 0 0 2px rgba(88, 120, 63, 0.25);
}
.num {
  font-size: 0.85rem;
  font-weight: 700;
}
.day.today .num {
  display: inline-grid;
  place-items: center;
  width: 1.6rem;
  height: 1.6rem;
  border-radius: 50%;
  background: var(--cz-primary);
  color: #fff;
}
.chip-event {
  overflow: hidden;
  padding: 0.05rem 0.4rem;
  border-radius: 0.4rem;
  background: var(--tone-bg);
  color: var(--tone-ink);
  font-size: 0.72rem;
  white-space: nowrap;
  text-overflow: ellipsis;
}
.more {
  color: var(--cz-muted);
  font-size: 0.72rem;
}
.dots {
  display: none;
  flex-wrap: wrap;
  gap: 0.15rem;
}
.dots i {
  width: 0.45rem;
  height: 0.45rem;
  border-radius: 50%;
  background: var(--tone-ink);
}
.day-list {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid var(--cz-line);
}
.event-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.25rem 0.6rem;
  padding: 0.4rem 0;
  overflow-wrap: anywhere;
}

/* 좁은 화면에서는 일정 이름 대신 점으로 보여 준다. */
@media (max-width: 767.98px) {
  .calendar-head h2 {
    font-size: 1.2rem;
  }
  .grid {
    border-spacing: 0.15rem;
  }
  .day {
    align-items: center;
    height: 3.3rem;
    padding: 0.25rem 0.1rem;
  }
  .chip-event,
  .more {
    display: none;
  }
  .dots {
    display: flex;
    justify-content: center;
  }
}
</style>
