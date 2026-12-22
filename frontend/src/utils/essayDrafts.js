export function essayDraftKey(userId, applicationId, essayId) {
  return userId && applicationId
    ? `cz-essay-draft:${userId}:${applicationId}:${essayId ?? 'new'}`
    : null
}

export function readEssayDraft(key) {
  if (!key) return null
  try {
    const raw = localStorage.getItem(key)
    const entry = JSON.parse(raw)
    const fields = entry?.fields
    if (
      typeof fields?.question !== 'string' ||
      typeof fields.draft !== 'string' ||
      !Array.isArray(fields.experience_ids) ||
      !fields.experience_ids.every(Number.isSafeInteger) ||
      !Number.isFinite(entry.editedAt) ||
      (entry.baseUpdatedAt !== null && typeof entry.baseUpdatedAt !== 'string')
    ) {
      return null
    }
    return { ...entry, raw }
  } catch {
    return null
  }
}

export function writeEssayDraft(key, fields, baseUpdatedAt) {
  if (!key) return null
  const entry = { fields, baseUpdatedAt, editedAt: Date.now() }
  const raw = JSON.stringify(entry)
  try {
    localStorage.setItem(key, raw)
    return { ...entry, raw }
  } catch {
    return null
  }
}

export function removeEssayDraft(key, entry) {
  if (!key || !entry) return true
  try {
    // 다른 탭에서 갱신한 초안은 현재 화면의 저장이나 삭제로 지우지 않는다.
    if (localStorage.getItem(key) === entry.raw) localStorage.removeItem(key)
    return true
  } catch {
    return false
  }
}
