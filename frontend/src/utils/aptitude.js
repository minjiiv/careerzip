import { putStored } from '@/api/storage'
import { loadRemote } from '@/utils/serverSync'

// 직무 성향 퀴즈. 홀랜드 직업흥미 6유형(RIASEC)을 참고한 간단한 자가 진단이며 정식 검사가 아니다.
// categories는 잡알리오 공고의 직종 이름 그대로다. 공고 목록의 직종 필터(부분 일치)에 그대로 넘긴다.

export const TYPES = {
  R: {
    name: '현실형',
    character: '뚝딱 기술자',
    tagline: '직접 만들고 고치면서 답을 찾아요.',
    description:
      '눈에 보이는 결과물을 손으로 만들 때 힘이 나요. 장비와 도구를 다루고, 현장에서 바로 문제를 해결하는 일이 잘 맞아요.',
    strengths: ['손재주와 실행력', '현장 문제 해결', '장비·도구 활용'],
    categories: ['기계', '전기.전자', '건설', '환경.에너지.안전'],
    tone: 'blue',
    colors: { back: '#b9cfe0', front: '#eef4f9', badge: '#4d7396' },
  },
  I: {
    name: '탐구형',
    character: '꼼꼼 탐구가',
    tagline: '왜 그런지 끝까지 파고들어요.',
    description:
      '궁금한 건 자료를 찾아 원리를 이해해야 마음이 놓여요. 분석하고 실험하며 새로운 사실을 알아내는 일이 잘 맞아요.',
    strengths: ['분석력', '논리적 사고', '깊이 있는 학습'],
    categories: ['연구', '정보통신', '화학'],
    tone: 'green',
    colors: { back: '#c9dbb2', front: '#f4f8ec', badge: '#58783f' },
  },
  A: {
    name: '예술형',
    character: '반짝 아이디어 뱅크',
    tagline: '나만의 방식으로 새로운 걸 만들어요.',
    description:
      '틀에 박힌 방법보다 새로운 시도를 좋아해요. 보고 듣고 느끼는 것을 표현하고, 분위기와 디자인을 만드는 일이 잘 맞아요.',
    strengths: ['창의력', '표현력', '감각적인 기획'],
    categories: ['문화.예술.디자인.방송', '음식서비스', '섬유.의복'],
    tone: 'pink',
    colors: { back: '#f2c1b9', front: '#fdf1ef', badge: '#b0574c' },
  },
  S: {
    name: '사회형',
    character: '다정한 도우미',
    tagline: '사람을 돕고 함께 성장해요.',
    description:
      '누군가에게 도움이 될 때 가장 보람을 느껴요. 이야기를 듣고, 가르치고, 돌보는 일처럼 사람을 직접 만나는 일이 잘 맞아요.',
    strengths: ['공감 능력', '소통과 설명', '돌봄과 배려'],
    categories: ['보건.의료', '사회복지.종교', '교육.자연.사회과학'],
    tone: 'yellow',
    colors: { back: '#f5d58f', front: '#fff8e8', badge: '#a7791a' },
  },
  E: {
    name: '진취형',
    character: '앞장서는 리더',
    tagline: '목표를 세우고 사람을 이끌어요.',
    description:
      '먼저 나서서 방향을 정하고 사람을 설득하는 데 자신 있어요. 사업을 기획하고 성과를 만들어 내는 일이 잘 맞아요.',
    strengths: ['리더십', '설득과 협상', '목표 지향'],
    categories: ['사업관리', '영업판매', '이용.숙박.여행.오락.스포츠'],
    tone: 'pink',
    colors: { back: '#e7b7d0', front: '#fbf0f6', badge: '#8f4a70' },
  },
  C: {
    name: '관습형',
    character: '차곡차곡 관리자',
    tagline: '정해진 기준대로 정확하게 처리해요.',
    description:
      '계획과 절차가 분명할 때 실력을 발휘해요. 자료를 정리하고 숫자를 맞추며 실수 없이 일을 마무리하는 일이 잘 맞아요.',
    strengths: ['꼼꼼함', '계획과 정리', '규칙 준수'],
    categories: ['경영.회계.사무', '금융.보험', '법률.경찰.소방.교도.국방'],
    tone: 'gray',
    colors: { back: '#d6cec2', front: '#f8f6f2', badge: '#6b6158' },
  },
}

export const TYPE_ORDER = ['R', 'I', 'A', 'S', 'E', 'C']

// 문항마다 서로 다른 세 유형의 보기가 있고, 12문항에서 각 유형이 6번씩 나온다.
export const QUESTIONS = [
  {
    text: '주말에 하루가 통째로 비면 나는…',
    options: [
      { type: 'R', text: '고장 난 물건을 고치거나 가구를 조립해요' },
      { type: 'I', text: '궁금했던 주제를 찾아보며 깊이 파고들어요' },
      { type: 'A', text: '그림, 사진, 글처럼 무언가를 만들어요' },
    ],
  },
  {
    text: '팀 과제를 시작하면 나는 먼저…',
    options: [
      { type: 'S', text: '팀원들이 어떤 상황인지 이야기를 들어요' },
      { type: 'E', text: '목표를 정하고 역할을 나눠요' },
      { type: 'C', text: '일정표와 공유 폴더부터 정리해요' },
    ],
  },
  {
    text: '동아리 행사 날, 내가 맡고 싶은 일은…',
    options: [
      { type: 'R', text: '무대와 장비를 설치하고 점검하기' },
      { type: 'S', text: '처음 온 사람들을 안내하고 챙기기' },
      { type: 'E', text: '행사를 홍보하고 사람을 모으기' },
    ],
  },
  {
    text: '새 앱을 처음 쓸 때 나는…',
    options: [
      { type: 'I', text: '어떤 원리로 돌아가는지 궁금해요' },
      { type: 'A', text: '디자인과 분위기가 먼저 눈에 들어와요' },
      { type: 'C', text: '설정과 메뉴를 하나씩 확인해요' },
    ],
  },
  {
    text: '친구 선물을 고를 때 나는…',
    options: [
      { type: 'R', text: '오래 쓸 수 있는 튼튼하고 실용적인 물건' },
      { type: 'A', text: '세상에 하나뿐인 직접 만든 선물' },
      { type: 'C', text: '정해 둔 예산 안에서 꼼꼼히 비교한 물건' },
    ],
  },
  {
    text: '친구가 고민을 털어놓으면…',
    options: [
      { type: 'I', text: '원인이 뭔지 차근차근 따져 봐요' },
      { type: 'S', text: '일단 끝까지 들어 주고 공감해요' },
      { type: 'E', text: '해결 방법을 같이 정하고 밀어 줘요' },
    ],
  },
  {
    text: '학교 수업에서 가장 즐거웠던 시간은…',
    options: [
      { type: 'R', text: '실험 도구나 기계를 직접 다뤄 본 시간' },
      { type: 'I', text: '어려운 문제를 끝까지 풀어낸 시간' },
      { type: 'S', text: '친구에게 설명해 주며 같이 공부한 시간' },
    ],
  },
  {
    text: '아르바이트를 고른다면…',
    options: [
      { type: 'A', text: '매장을 꾸미거나 콘텐츠를 만드는 곳' },
      { type: 'E', text: '손님을 상대하고 매출 목표가 있는 곳' },
      { type: 'C', text: '재고와 정산을 꼼꼼하게 맡는 곳' },
    ],
  },
  {
    text: '여행 계획을 짤 때 나는…',
    options: [
      { type: 'R', text: '몸으로 부딪히는 체험 활동을 꼭 넣어요' },
      { type: 'E', text: '친구들을 설득해서 갈 곳을 정해요' },
      { type: 'C', text: '시간표와 예산표를 표로 만들어요' },
    ],
  },
  {
    text: '들으면 가장 기분 좋은 칭찬은…',
    options: [
      { type: 'I', text: '“그걸 어떻게 알아냈어?”' },
      { type: 'A', text: '“역시 아이디어가 남달라!”' },
      { type: 'S', text: '“네 덕분에 힘이 났어.”' },
    ],
  },
  {
    text: '갑자기 문제가 생기면 나는…',
    options: [
      { type: 'R', text: '일단 직접 만져 보며 해결해요' },
      { type: 'I', text: '자료를 찾아 원인부터 분석해요' },
      { type: 'E', text: '필요한 사람을 모아 빠르게 결정해요' },
    ],
  },
  {
    text: '내가 일하고 싶은 곳은…',
    options: [
      { type: 'A', text: '자유롭게 새로운 시도를 할 수 있는 곳' },
      { type: 'S', text: '사람을 돕고 고맙다는 말을 듣는 곳' },
      { type: 'C', text: '규칙과 절차가 분명해 예측할 수 있는 곳' },
    ],
  },
]

// 같은 유형이 늘 같은 자리에 오지 않도록 문항마다 보기 순서를 돌린다.
export function optionsOf(index) {
  const options = QUESTIONS[index].options
  const shift = index % options.length
  return [...options.slice(shift), ...options.slice(0, shift)]
}

// answers: 문항 순서대로 고른 유형 코드. 점수가 같으면 나중 문항에서 고른 유형을, 그래도 같으면 TYPE_ORDER를 따른다.
export function scoreAnswers(answers) {
  const scores = Object.fromEntries(TYPE_ORDER.map((type) => [type, 0]))
  const lastPicked = Object.fromEntries(TYPE_ORDER.map((type) => [type, -1]))
  answers.forEach((type, index) => {
    if (type in scores) {
      scores[type] += 1
      lastPicked[type] = index
    }
  })
  const ranked = [...TYPE_ORDER].sort(
    (a, b) =>
      scores[b] - scores[a] ||
      lastPicked[b] - lastPicked[a] ||
      TYPE_ORDER.indexOf(a) - TYPE_ORDER.indexOf(b),
  )
  return { scores, main: ranked[0], sub: ranked[1] }
}

// 각 유형이 나오는 문항 수. 점수 막대의 최댓값이다.
export const MAX_SCORE = QUESTIONS.filter((question) =>
  question.options.some((option) => option.type === 'R'),
).length

// 마지막 결과를 사용자별로 브라우저에 저장한다. 로그인하지 않았으면 guest로 저장한다.
const keyOf = (userId) => `cz-aptitude-${userId ?? 'guest'}`
const REMOTE_KEY = 'aptitude'
const isResult = (value) =>
  !!value && value.main in TYPES && value.sub in TYPES && !!value.scores

// 로그인한 사용자의 결과는 계정에 저장하고, 브라우저에는 빨리 보여 줄 사본만 둔다.
// 로그인하지 않은 사용자의 결과는 이 브라우저에만 남는다.
export function readResult(userId) {
  try {
    const saved = JSON.parse(localStorage.getItem(keyOf(userId)))
    if (isResult(saved)) return saved
  } catch {
    // 깨진 값이나 저장소를 쓸 수 없는 경우에는 결과가 없는 것으로 본다.
  }
  return null
}

function cacheResult(userId, result) {
  try {
    localStorage.setItem(keyOf(userId), JSON.stringify(result))
    return true
  } catch {
    return false
  }
}

// 계정에 저장된 결과를 가져와 사본을 맞춘다. 계정에 없으면 이 브라우저의 결과를 옮겨 둔다.
export async function pullResult(userId) {
  const local = readResult(userId)
  if (!userId) return local
  try {
    const remote = await loadRemote(REMOTE_KEY)
    if (isResult(remote)) {
      cacheResult(userId, remote)
      return remote
    }
    if (local) await putStored(REMOTE_KEY, local)
  } catch {
    // 서버에 닿지 못하면 브라우저 사본으로 보여 준다.
  }
  return local
}

// 저장에 성공하면 true. 로그인한 사용자는 계정 저장까지 성공해야 한다.
export async function saveResult(userId, result) {
  const cached = cacheResult(userId, result)
  if (!userId) return cached
  try {
    await putStored(REMOTE_KEY, result)
    return true
  } catch {
    return false
  }
}
