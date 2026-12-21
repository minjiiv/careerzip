// 서버 열거형(applications/models.py)과 값이 같아야 한다.
export const APPLICATION_STATUS = [
  { value: 'planned', label: '지원 예정' },
  { value: 'submitted', label: '지원 완료' },
  { value: 'document', label: '서류' },
  { value: 'written', label: '필기' },
  { value: 'interview', label: '면접' },
  { value: 'accepted', label: '최종 합격' },
  { value: 'rejected', label: '불합격' },
]

export const STAGE = [
  { value: 'document', label: '서류' },
  { value: 'written', label: '필기' },
  { value: 'interview', label: '면접' },
  { value: 'final', label: '최종' },
]

export const STAGE_OUTCOME = [
  { value: 'pending', label: '대기' },
  { value: 'pass', label: '합격' },
  { value: 'fail', label: '불합격' },
]

// 서버는 category를 자유 문자열(최대 50자)로 저장한다. 화면에서 쓰는 값을 여기서 고정한다.
export const EXPERIENCE_CATEGORY = [
  { value: 'project', label: '프로젝트' },
  { value: 'internship', label: '인턴' },
  { value: 'club', label: '동아리' },
  { value: 'parttime', label: '아르바이트' },
  { value: 'award', label: '수상' },
  { value: 'education', label: '교육' },
  { value: 'volunteer', label: '봉사' },
  { value: 'other', label: '기타' },
]

const toMap = (list) => Object.fromEntries(list.map((item) => [item.value, item.label]))
const maps = {
  status: toMap(APPLICATION_STATUS),
  stage: toMap(STAGE),
  outcome: toMap(STAGE_OUTCOME),
  category: toMap(EXPERIENCE_CATEGORY),
}

export const labelOf = (kind, value) => maps[kind]?.[value] ?? value ?? ''

// 같은 경험은 어느 화면에서나 같은 색 폴더로 보인다.
const EXPERIENCE_TONES = ['yellow', 'green', 'pink']
export const experienceTone = (id) => EXPERIENCE_TONES[id % EXPERIENCE_TONES.length]

// 배지 색(main.css의 .tone-*)
export const STATUS_TONE = {
  planned: 'gray',
  submitted: 'blue',
  document: 'blue',
  written: 'blue',
  interview: 'yellow',
  accepted: 'green',
  rejected: 'pink',
  pending: 'gray',
  pass: 'green',
  fail: 'pink',
}
