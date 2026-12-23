import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { emptyPlanner, useGoalPlannerStore } from '@/stores/goalPlanner'
import { formatDate } from '@/utils/date'
import {
  addMonths,
  GOAL_POINT,
  ROUTINE_POINT,
  SAMPLE_GOALS,
  SAMPLE_ROUTINES,
  SAMPLE_WEEK_GOALS,
  WEEKLY_POINT,
  weekOf,
} from '@/utils/goals'

export function useGoals() {
  const planner = useGoalPlannerStore()
  const empty = emptyPlanner()
  const data = computed(() => planner.data ?? empty)
  const today = ref(formatDate(new Date()))
  const write = planner.persist

  // 화면을 켜 둔 채 날짜가 바뀌면 오늘의 할 일을 새로 시작한다.
  function onVisible() {
    today.value = formatDate(new Date())
  }
  function onVisibilityChange() {
    onVisible()
    if (!document.hidden) void planner.refresh()
  }
  function onStorage(event) {
    if (event.newValue === null && event.key?.startsWith('cz-goals-pending-')) {
      void planner.refresh()
    }
  }
  onMounted(() => {
    document.addEventListener('visibilitychange', onVisibilityChange)
    window.addEventListener('storage', onStorage)
  })
  onBeforeUnmount(() => {
    document.removeEventListener('visibilitychange', onVisibilityChange)
    window.removeEventListener('storage', onStorage)
  })

  const routines = computed(() => data.value.routines)
  const goals = computed(() => data.value.goals)
  const checkedToday = computed(() => data.value.checks[today.value] ?? [])
  const points = computed(() => {
    const countDone = (list) => list.filter((item) => item.done).length
    const checkCount = Object.values(data.value.checks).reduce((sum, ids) => sum + ids.length, 0)
    return (
      countDone(data.value.goals) * GOAL_POINT +
      countDone(data.value.weekGoals) * WEEKLY_POINT +
      countDone(Object.values(data.value.reviews)) * WEEKLY_POINT +
      checkCount * ROUTINE_POINT +
      data.value.bonus
    )
  })

  function addRoutine(title) {
    data.value.routines.push({ id: data.value.nextId++, title })
    write()
  }

  function rename(listName, id, title) {
    const item = data.value[listName].find((entry) => entry.id === id)
    if (item) item.title = title
    write()
  }

  // 지난 기록은 남겨 두어 성장 점수가 줄지 않는다.
  function removeRoutine(id) {
    data.value.routines = data.value.routines.filter((item) => item.id !== id)
    write()
  }

  function toggleRoutine(id) {
    onVisible()
    const ids = checkedToday.value
    data.value.checks[today.value] = ids.includes(id)
      ? ids.filter((item) => item !== id)
      : [...ids, id]
    write()
  }

  // listName: goals(월별) | weekGoals(주간)
  function addTo(listName, goal) {
    data.value[listName].push({ ...goal, id: data.value.nextId++, done: false })
    write()
  }

  function toggle(listName, id) {
    const goal = data.value[listName].find((item) => item.id === id)
    if (!goal) return
    goal.done = !goal.done
    write()
  }

  function removeFrom(listName, id, point) {
    const goal = data.value[listName].find((item) => item.id === id)
    if (goal?.done) data.value.bonus += point
    data.value[listName] = data.value[listName].filter((item) => item.id !== id)
    write()
  }

  function updateReview(week, patch) {
    data.value.reviews[week] = { ...data.value.reviews[week], ...patch }
    write()
  }

  function setGoalHours(hours) {
    data.value.goalHours = hours
    write()
  }

  // id가 있으면 고치고, 없으면 새로 추가한다.
  function saveCompany(company) {
    const index = data.value.companies.findIndex((item) => item.id === company.id)
    if (index >= 0) data.value.companies[index] = company
    else data.value.companies.push({ ...company, id: data.value.nextId++ })
    write()
  }

  function removeCompany(id) {
    data.value.companies = data.value.companies.filter((item) => item.id !== id)
    write()
  }

  function insertSampleRoutines(record) {
    record.routines.push(...SAMPLE_ROUTINES.map((title) => ({ id: record.nextId++, title })))
  }

  function insertSampleMonth(record, month, titles) {
    for (const title of titles) {
      record.goals.push({ id: record.nextId++, month, title, done: false })
    }
  }

  function addRoutineSamples() {
    const record = planner.data
    if (!record || record.routines.length) return
    insertSampleRoutines(record)
    write()
  }

  function addMonthlySamples(month) {
    const record = planner.data
    if (!record || record.goals.some((goal) => goal.month === month)) return
    insertSampleMonth(record, month, SAMPLE_GOALS[0])
    write()
  }

  function addSamples() {
    const record = planner.data
    if (!record || record.routines.length || record.goals.length) return

    insertSampleRoutines(record)
    if (!record.weekGoals.length) {
      const week = weekOf(today.value)[0]
      record.weekGoals.push(
        ...SAMPLE_WEEK_GOALS.map((title) => ({ id: record.nextId++, week, title, done: false })),
      )
    }
    const month = today.value.slice(0, 7)
    SAMPLE_GOALS.forEach((titles, index) => insertSampleMonth(record, addMonths(month, index), titles))
    write()
  }

  return {
    today,
    routines,
    goals,
    weekGoals: computed(() => data.value.weekGoals),
    checks: computed(() => data.value.checks),
    checkedToday,
    reviews: computed(() => data.value.reviews),
    goalHours: computed(() => data.value.goalHours),
    companies: computed(() => data.value.companies),
    points,
    addRoutine,
    editRoutine: (id, title) => rename('routines', id, title),
    removeRoutine,
    toggleRoutine,
    addGoal: (goal) => addTo('goals', goal),
    toggleGoal: (id) => toggle('goals', id),
    editGoal: (id, title) => rename('goals', id, title),
    removeGoal: (id) => removeFrom('goals', id, GOAL_POINT),
    addWeekGoal: (goal) => addTo('weekGoals', goal),
    toggleWeekGoal: (id) => toggle('weekGoals', id),
    editWeekGoal: (id, title) => rename('weekGoals', id, title),
    removeWeekGoal: (id) => removeFrom('weekGoals', id, WEEKLY_POINT),
    updateReview,
    setGoalHours,
    saveCompany,
    removeCompany,
    addRoutineSamples,
    addMonthlySamples,
    addSamples,
  }
}
