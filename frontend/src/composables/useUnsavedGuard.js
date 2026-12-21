import { onBeforeUnmount, onMounted, ref } from 'vue'
import { onBeforeRouteLeave, onBeforeRouteUpdate } from 'vue-router'

// 로그아웃처럼 화면 이동 전에 서버 처리가 먼저 필요한 동작에서 쓴다.
let active = null
export const confirmLeave = () => active?.ask() ?? true
export const discardUnsaved = () => active?.discard()

// 저장하지 않은 내용이 있으면 화면을 떠나기 전에 확인받는다. 라우트 View의 setup에서 호출한다.
export function useUnsavedGuard(dirty) {
  const asking = ref(false)
  let resolve = null
  let discarded = false

  function answer(ok) {
    asking.value = false
    resolve?.(ok)
    resolve = null
  }

  function ask() {
    if (!dirty.value || discarded) return true
    answer(false) // 먼저 물어보던 이동은 취소한다.
    asking.value = true
    return new Promise((done) => (resolve = done))
  }

  const guard = { ask, discard: () => (discarded = true) }

  function onBeforeUnload(event) {
    if (dirty.value) event.preventDefault()
  }

  onBeforeRouteLeave(ask)
  onBeforeRouteUpdate(ask)
  onMounted(() => {
    active = guard
    window.addEventListener('beforeunload', onBeforeUnload)
  })
  onBeforeUnmount(() => {
    if (active === guard) active = null
    window.removeEventListener('beforeunload', onBeforeUnload)
  })

  return { asking, ask, answer }
}
