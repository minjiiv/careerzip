import { deleteStored, fetchStored, putStored } from '@/api/storage'

// 화면 기록을 계정(서버)에 저장한다. 브라우저 저장소는 빨리 보여 주기 위한 사본으로만 쓴다.
// 같은 기록을 짧게 여러 번 바꾸면 마지막 값만 보내고, 같은 이름의 요청은 차례대로 보낸다.
const SAVE_DELAY = 600
const pending = new Map() // key -> { value, timer, onError }
const chains = new Map() // key -> 마지막 요청 Promise
const failed = new Set() // 마지막 저장에 실패한 기록 이름

function enqueue(key, task) {
  const next = (chains.get(key) ?? Promise.resolve()).then(task, task)
  chains.set(key, next)
  next.finally(() => {
    if (chains.get(key) === next) chains.delete(key)
  })
  return next
}

function send(key) {
  const job = pending.get(key)
  if (!job) return Promise.resolve(true)
  clearTimeout(job.timer)
  pending.delete(key)
  return enqueue(key, async () => {
    try {
      await request('PUT', key, job.value)
      failed.delete(key)
      return true
    } catch {
      failed.add(key)
      job.onError?.()
      return false
    }
  })
}

function csrfToken() {
  const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/)
  return match ? decodeURIComponent(match[1]) : ''
}

function keepaliveFetch(method, key, value) {
  return fetch(`/api/v1/storage/${encodeURIComponent(key)}/`, {
    method,
    keepalive: true,
    credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrfToken() },
    body: value === undefined ? undefined : JSON.stringify({ value }),
  })
}

// keepalive는 보낼 수 있는 크기가 작아서, 보내지 못하면 일반 요청으로 다시 보낸다.
async function request(method, key, value) {
  let response
  try {
    response = await keepaliveFetch(method, key, value)
  } catch {
    return method === 'PUT' ? putStored(key, value) : deleteStored(key)
  }
  if (!response.ok) throw new Error(`storage ${method} ${response.status}`)
}

// 계정에 저장된 값. 저장된 적이 없으면 null, 서버에 닿지 못하면 오류를 던진다.
export async function loadRemote(key) {
  const { data } = await fetchStored(key)
  return data.value ?? null
}

export function saveRemote(key, value, onError) {
  const old = pending.get(key)
  if (old) clearTimeout(old.timer)
  const job = { value, onError, timer: null }
  job.timer = setTimeout(() => send(key), SAVE_DELAY)
  pending.set(key, job)
}

export function removeRemote(key) {
  const old = pending.get(key)
  if (old) clearTimeout(old.timer)
  pending.delete(key)
  failed.delete(key)
  return enqueue(key, () => request('DELETE', key).then(() => true, () => false))
}

// 기다리는 저장을 모두 보내고, 계정에 빠짐없이 저장됐는지 알려 준다.
export async function flushRemote() {
  await Promise.all([...pending.keys()].map(send))
  await Promise.all([...chains.values()])
  return failed.size === 0
}

// 로그아웃할 때 이 사용자의 브라우저 사본을 지운다. 같은 컴퓨터를 다른 사람이 써도 기록이 남지 않는다.
export function clearLocalCopies(userId) {
  if (!userId) return
  // 목표 기록은 goalPlanner 저장소가 따로 관리하므로 건드리지 않는다.
  const mine = (key) =>
    key === `cz-aptitude-${userId}` ||
    key.startsWith(`cz-essay-draft:${userId}:`)
  try {
    Object.keys(localStorage).filter(mine).forEach((key) => localStorage.removeItem(key))
  } catch {
    // 저장소를 쓸 수 없으면 지울 사본도 없다.
  }
}

// 창을 닫거나 새로고침하는 순간에도 이미 보낸 저장이 끊기지 않게 keepalive fetch를 쓴다.
if (typeof window !== 'undefined') {
  window.addEventListener('pagehide', () => {
    for (const [key, job] of pending) {
      clearTimeout(job.timer)
      keepaliveFetch('PUT', key, job.value).catch(() => {})
    }
    pending.clear()
  })
}
