import { fetchStoredList } from '@/api/storage'
import { removeRemote, saveRemote } from '@/utils/serverSync'

// 저장 버튼을 누르기 전의 초안은 계정에도 자동 저장한다.
// 브라우저에는 같은 초안의 사본을 두어 바로 보여 주고, 다른 컴퓨터에서는 계정에서 가져온다.
const LOCAL_PREFIX = 'cz-essay-draft:'

export function essayDraftKey(userId, applicationId, essayId) {
  return userId && applicationId
    ? `${LOCAL_PREFIX}${userId}:${applicationId}:${essayId ?? 'new'}`
    : null
}

// cz-essay-draft:<사용자>:<지원>:<문항> → essay-draft-<지원>-<문항> (계정은 서버가 안다)
const remoteKeyOf = (key) => `essay-draft-${key.slice(LOCAL_PREFIX.length).split(':').slice(1).join('-')}`

function parseEntry(raw) {
  try {
    const entry = typeof raw === 'string' ? JSON.parse(raw) : raw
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
    return entry
  } catch {
    return null
  }
}

export function readEssayDraft(key) {
  if (!key) return null
  try {
    const raw = localStorage.getItem(key)
    const entry = parseEntry(raw)
    return entry ? { ...entry, raw } : null
  } catch {
    return null
  }
}

// 계정에 있는 이 지원의 초안 중 브라우저 사본보다 새 것을 사본으로 옮긴다.
// 서버에 닿지 못하면 브라우저 사본만으로 계속한다.
export async function pullEssayDrafts(userId, applicationId) {
  if (!userId || !applicationId) return
  let items
  try {
    ;({ data: items } = await fetchStoredList(`essay-draft-${applicationId}-`))
  } catch {
    return
  }
  for (const item of items) {
    const remote = parseEntry(item.value)
    const essayId = item.key.split('-')[3]
    const key = essayDraftKey(userId, applicationId, essayId === 'new' ? null : essayId)
    if (!remote) continue
    const local = readEssayDraft(key)
    if (local && local.editedAt >= remote.editedAt) continue
    try {
      const { fields, baseUpdatedAt, editedAt } = remote
      localStorage.setItem(key, JSON.stringify({ fields, baseUpdatedAt, editedAt }))
    } catch {
      // 사본을 못 남기면 이 컴퓨터에서는 복구 안내만 빠진다.
    }
  }
}

// 브라우저 사본을 남긴 뒤 계정에도 저장한다. 사본을 남기지 못하면 null.
export function writeEssayDraft(key, fields, baseUpdatedAt, onRemoteError) {
  if (!key) return null
  const entry = { fields, baseUpdatedAt, editedAt: Date.now() }
  const raw = JSON.stringify(entry)
  try {
    localStorage.setItem(key, raw)
  } catch {
    return null
  }
  saveRemote(remoteKeyOf(key), entry, onRemoteError)
  return { ...entry, raw }
}

export function removeEssayDraft(key, entry) {
  if (!key || !entry) return true
  try {
    // 다른 탭에서 갱신한 초안은 현재 화면의 저장이나 삭제로 지우지 않는다.
    const current = localStorage.getItem(key)
    if (current !== null && current !== entry.raw) return true
    if (current !== null) localStorage.removeItem(key)
  } catch {
    return false
  }
  removeRemote(remoteKeyOf(key))
  return true
}
