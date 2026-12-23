import { formatDate } from '@/utils/date'

// 하나 이룰 때마다 얻는 성장 점수
export const GOAL_POINT = 10
export const WEEKLY_POINT = 5 // 주간 목표 하나, 주간 점검 한 번
export const ROUTINE_POINT = 2

// 성장 단계. need는 그 단계가 되는 데 필요한 누적 점수다.
export const STAGES = [
  { need: 0, name: '씨앗', message: '아직 자고 있어요. 첫 목표를 이루면 깨어날 거예요.' },
  { need: 10, name: '새싹', message: '싹이 텄어요! 오늘 할 일부터 하나씩 해 봐요.' },
  { need: 80, name: '어린잎', message: '잎이 쑥쑥 자라요. 꾸준함이 보여요.' },
  { need: 250, name: '꽃봉오리', message: '곧 꽃이 필 것 같아요. 조금만 더 힘내요!' },
  { need: 600, name: '꽃', message: '활짝 피었어요! 그동안의 노력이 빛나요.' },
  { need: 1200, name: '취업 나무', message: '튼튼한 나무가 됐어요. 이제 열매를 거둘 차례예요!' },
]

export const COMPANY_TYPE = [
  { value: 'public', label: '공기업', tone: 'green' },
  { value: 'large', label: '대기업', tone: 'blue' },
  { value: 'middle', label: '중견·중소', tone: 'yellow' },
  { value: 'etc', label: '기타', tone: 'gray' },
]
export const companyType = (value) =>
  COMPANY_TYPE.find((item) => item.value === value) ?? COMPANY_TYPE.at(-1)

// 점수 → 현재 단계, 다음 단계까지의 진행률, 전체 성장률(캐릭터 크기에 쓴다)
export function growthOf(points) {
  const level = STAGES.findLastIndex((stage) => points >= stage.need)
  const stage = STAGES[level]
  const next = STAGES[level + 1] ?? null
  const progress = next ? (points - stage.need) / (next.need - stage.need) : 1
  return {
    level,
    stage,
    next,
    percent: Math.floor(progress * 100),
    overall: Math.min(1, (level + progress) / (STAGES.length - 1)),
  }
}

// 'YYYY-MM' ± n개월
export function addMonths(month, amount) {
  const [y, m] = month.split('-').map(Number)
  const date = new Date(y, m - 1 + amount, 1)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}`
}

// 'YYYY-MM-DD' ± n일
export function addDays(value, amount) {
  const [y, m, d] = value.split('-').map(Number)
  return formatDate(new Date(y, m - 1, d + amount))
}

// 그 날이 속한 주의 월요일부터 일요일까지
export function weekOf(value) {
  const [y, m, d] = value.split('-').map(Number)
  const monday = addDays(value, -((new Date(y, m - 1, d).getDay() + 6) % 7))
  return Array.from({ length: 7 }, (_, index) => addDays(monday, index))
}

// 처음 시작할 때 고를 수 있는 예시. 첫 묶음이 이번 달 목표가 된다.
export const SAMPLE_ROUTINES = [
  '채용공고 확인',
  'NCS·인적성 풀기',
  '자격증·전공 공부',
  '어학 연습',
  '자소서·경험 정리',
]
export const SAMPLE_WEEK_GOALS = [
  '맞는 공고 2건 지원하기',
  '기업 분석 2개',
  '경험 정리 1개',
  '모의고사 1회',
]
export const SAMPLE_GOALS = [
  [
    '프로젝트와 교육 경험 정리',
    '자소서에 쓸 경험 소재 모으기',
    '목표 기업 목록 만들기',
    '기업별 어학·가점 요건 확인',
    '자격증 응시 자격과 시험 일정 확인',
  ],
  [
    '어학 시험 응시',
    '자격증 필기 이론 1회독',
    'NCS 의사소통·수리·문제해결 익히기',
    '인턴·신입 지원 시작',
  ],
  [
    '자격증 필기 기출 반복과 응시',
    'NCS 시간 재고 풀기',
    '인적성 모의고사 풀기',
    '기업별 자소서 작성',
  ],
  ['상반기 신입·인턴 지원', '자격증 실기 준비', '기업별 필기·면접 대비'],
  ['면접 집중 연습', '추가 채용 지원', '합격률과 탈락 원인 돌아보기'],
]

export function isUntouchedSamplePlanner(record) {
  const hasTitles = (items, titles) =>
    items.length === titles.length && items.every((item, index) => item.title === titles[index])
  if (
    record.bonus ||
    record.goalHours ||
    record.companies.length ||
    Object.keys(record.reviews).length ||
    Object.values(record.checks).some((ids) => ids.length) ||
    !hasTitles(record.routines, SAMPLE_ROUTINES) ||
    !hasTitles(record.weekGoals, SAMPLE_WEEK_GOALS) ||
    !hasTitles(record.goals, SAMPLE_GOALS.flat())
  ) {
    return false
  }

  const firstWeek = record.weekGoals[0].week
  const firstMonth = record.goals[0].month
  const sampleMonths = SAMPLE_GOALS.flatMap((titles, index) =>
    titles.map(() => addMonths(firstMonth, index)),
  )
  return (
    record.weekGoals.every((goal) => !goal.done && goal.week === firstWeek) &&
    record.goals.every((goal, index) => !goal.done && goal.month === sampleMonths[index])
  )
}
