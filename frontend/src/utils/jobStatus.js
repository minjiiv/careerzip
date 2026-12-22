export const jobStatusLabels = {
  upcoming: '접수 예정',
  open: '접수 중',
  closed: '마감',
  unknown: '상태 미상',
}

function daysRemaining(job, asOf) {
  if (!asOf || !job.deadline) return null
  const days = Math.round((Date.parse(job.deadline) - Date.parse(asOf)) / 86400000)
  return Number.isFinite(days) ? days : null
}

export function jobCountdown(job, asOf) {
  if (job.status !== 'open') return jobStatusLabels[job.status] || jobStatusLabels.unknown
  const days = daysRemaining(job, asOf)
  return days === null || days < 0 ? jobStatusLabels.open : days === 0 ? 'D-Day' : `D-${days}`
}

export function jobTone(job, asOf) {
  if (job.status !== 'open') return job.status === 'upcoming' ? 'yellow' : 'gray'
  const days = daysRemaining(job, asOf)
  return days === null || days < 0 ? 'gray' : days <= 3 ? 'pink' : days <= 7 ? 'yellow' : 'green'
}
