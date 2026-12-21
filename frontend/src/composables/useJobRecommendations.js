import { ref, watch } from 'vue'
import { fetchJobRecommendations } from '@/api/jobPostings'
import { useAuthStore } from '@/stores/auth'
import { parseError } from '@/utils/errors'

export function useJobRecommendations() {
  const auth = useAuthStore()
  const results = ref([])
  const needsProfile = ref(false)
  const loading = ref(false)
  const error = ref('')
  let requestId = 0

  async function load() {
    const current = ++requestId
    results.value = []
    needsProfile.value = false
    error.value = ''
    loading.value = auth.isLoggedIn
    if (!auth.isLoggedIn) return
    try {
      const { data } = await fetchJobRecommendations()
      if (current !== requestId) return
      results.value = data.results
      needsProfile.value = data.needs_profile
    } catch (cause) {
      if (current === requestId) error.value = parseError(cause).message
    } finally {
      if (current === requestId) loading.value = false
    }
  }

  watch(() => auth.user, load, { immediate: true })
  return { results, needsProfile, loading, error, load }
}
