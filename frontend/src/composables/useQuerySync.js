import { reactive, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'

// 검색·필터 값을 URL 쿼리와 동기화한다. 새로고침·뒤로가기에도 유지된다.
export function useQuerySync(defaults) {
  const route = useRoute()
  const router = useRouter()
  const state = reactive({ ...defaults })

  const readQuery = () => {
    for (const key of Object.keys(defaults)) {
      state[key] = route.query[key] ?? defaults[key]
    }
  }
  readQuery()
  watch(() => route.query, readQuery)

  function apply(patch = {}) {
    Object.assign(state, patch)
    const query = {}
    for (const [key, value] of Object.entries(state)) {
      if (value !== '' && value !== null && value !== undefined && value !== defaults[key]) {
        query[key] = String(value)
      }
    }
    router.push({ query })
  }

  return { state, apply }
}
