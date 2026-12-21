const pad = (n) => String(n).padStart(2, '0')

export function formatDate(value) {
  if (!value) return ''
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return value
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`
}

export function formatDateTime(value) {
  if (!value) return ''
  const d = new Date(value)
  if (Number.isNaN(d.getTime())) return value
  return `${formatDate(d)} ${pad(d.getHours())}:${pad(d.getMinutes())}`
}

// 'YYYY-MM-DD' → '1월 29일 (수)'
export function formatMonthDay(value) {
  if (!value) return ''
  const [y, m, d] = value.split('-').map(Number)
  const weekday = '일월화수목금토'[new Date(y, m - 1, d).getDay()]
  return `${m}월 ${d}일 (${weekday})`
}

// 'YYYY-MM-DD' 마감일 → 'D-5', 'D-Day', 'D+2'
export function dDay(value) {
  if (!value) return ''
  const [y, m, d] = value.split('-').map(Number)
  const target = new Date(y, m - 1, d)
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const diff = Math.round((target - today) / 86400000)
  if (diff === 0) return 'D-Day'
  return diff > 0 ? `D-${diff}` : `D+${-diff}`
}

// D-day 배지 색: 3일 이내 분홍, 7일 이내 노랑, 지난 마감은 회색
export function deadlineTone(value) {
  const label = dDay(value)
  if (!label || label.startsWith('D+')) return 'gray'
  const days = label === 'D-Day' ? 0 : Number(label.slice(2))
  if (days <= 3) return 'pink'
  return days <= 7 ? 'yellow' : 'green'
}

// 경험 기간 표시: 2025.07~08, 2025.03~2026.02, 2026.11~
export function formatPeriod(start, end) {
  if (!start) return ''
  const [sy, sm] = start.split('-')
  if (!end) return `${sy}.${sm}~`
  const [ey, em] = end.split('-')
  if (sy === ey && sm === em) return `${sy}.${sm}`
  return sy === ey ? `${sy}.${sm}~${em}` : `${sy}.${sm}~${ey}.${em}`
}

// <input type="datetime-local"> 값 ↔ ISO 문자열
export function toLocalInput(value) {
  if (!value) return ''
  const d = new Date(value)
  return `${formatDate(d)}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

export function fromLocalInput(value) {
  return value ? new Date(value).toISOString() : null
}
