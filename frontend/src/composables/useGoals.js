import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { formatDate } from '@/utils/date'
import { loadRemote, saveRemote } from '@/utils/serverSync'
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

const emptyData = () => ({
  nextId: 1,
  routines: [],
  checks: {}, // { 'YYYY-MM-DD': [그날 마친 할 일 id] }
  goals: [], // [{ id, month, title, done }]
  weekGoals: [], // [{ id, week: '월요일 날짜', title, done }]
  bonus: 0, // 이룬 뒤 삭제한 목표의 점수
  reviews: {}, // { '월요일 날짜': { hours, good, lack, plan, done } }
  goalHours: '', // 주간 목표 공부 시간
  companies: [],
})

const isPlanner = (value) => Array.isArray(value?.goals) && Array.isArray(value?.routines)
const REMOTE_KEY = 'goals'

// 목표, 오늘의 할 일, 주간 점검, 목표 기업을 계정에 저장한다.
// 어느 컴퓨터에서 로그인해도 같은 기록이 보이도록 서버에 두고, 브라우저에는 빨리 보여 줄 사본만 둔다.
export function useGoals(userId, onSaveError) {
  const key = `cz-goals-${userId}`
  const data = ref(read())
  const today = ref(formatDate(new Date()))
  let loaded = false
  let changedBeforeLoad = false

  function read() {
    try {
      const saved = JSON.parse(localStorage.getItem(key))
      if (isPlanner(saved)) return { ...emptyData(), ...saved }
    } catch {
      // 저장된 값이 깨졌거나 저장소를 쓸 수 없으면 처음 상태로 시작한다.
    }
    return emptyData()
  }

  function cache() {
    try {
      localStorage.setItem(key, JSON.stringify(data.value))
    } catch {
      // 사본을 못 남겨도 계정에는 저장되므로 괜찮다.
    }
  }

  const snapshot = () => JSON.parse(JSON.stringify(data.value))

  function write() {
    cache()
    if (!userId) return
    if (!loaded) changedBeforeLoad = true
    saveRemote(REMOTE_KEY, snapshot(), onSaveError)
  }

  // 계정에 저장된 기록을 가져온다. 계정에 아직 없으면 이 브라우저에만 있던 기록을 옮겨 둔다.
  async function pull() {
    if (!userId) return
    try {
      const remote = await loadRemote(REMOTE_KEY)
      if (changedBeforeLoad) return
      if (isPlanner(remote)) {
        data.value = { ...emptyData(), ...remote }
        cache()
      } else if (JSON.stringify(data.value) !== JSON.stringify(emptyData())) {
        saveRemote(REMOTE_KEY, snapshot(), onSaveError)
      }
    } catch {
      // 서버에 닿지 못하면 브라우저 사본으로 보여 준다.
    } finally {
      loaded = true
    }
  }
  pull()

  // 다른 탭에서 바꾼 내용을 가져온다.
  function onStorage(event) {
    if (event.key === key) data.value = read()
  }
  // 화면을 켜 둔 채 날짜가 바뀌면 오늘의 할 일을 새로 시작한다.
  function onVisible() {
    today.value = formatDate(new Date())
  }
  onMounted(() => {
    window.addEventListener('storage', onStorage)
    document.addEventListener('visibilitychange', onVisible)
  })
  onBeforeUnmount(() => {
    window.removeEventListener('storage', onStorage)
    document.removeEventListener('visibilitychange', onVisible)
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

  function addSamples() {
    const month = today.value.slice(0, 7)
    const next = () => data.value.nextId++
    const week = weekOf(today.value)[0]
    data.value.routines.push(...SAMPLE_ROUTINES.map((title) => ({ id: next(), title })))
    data.value.weekGoals.push(
      ...SAMPLE_WEEK_GOALS.map((title) => ({ id: next(), week, title, done: false })),
    )
    SAMPLE_GOALS.forEach((group, index) => {
      for (const title of group) {
        data.value.goals.push({ id: next(), month: addMonths(month, index), title, done: false })
      }
    })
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
    addSamples,
  }
}
