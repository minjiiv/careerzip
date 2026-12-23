import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as authApi from '@/api/auth'
import { fetchProfile } from '@/api/profile'
import { clearLocalCopies, flushRemote } from '@/utils/serverSync'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const checked = ref(false) // 새로고침 후 세션 확인을 마쳤는지
  const isLoggedIn = computed(() => !!user.value)
  const isStaff = computed(() => !!user.value?.is_staff)

  async function fetchMe({ throwOnError = false } = {}) {
    try {
      const { data } = await fetchProfile() // 로그인 상태면 200, 아니면 403
      user.value = data
    } catch (error) {
      user.value = null
      if (throwOnError) throw error
    } finally {
      checked.value = true
    }
  }

  async function login(form) {
    await authApi.getCsrf()
    await authApi.login(form)
    await fetchMe({ throwOnError: true })
  }

  async function signup(form) {
    await authApi.getCsrf()
    await authApi.signup(form)
  }

  async function logout() {
    // 아직 보내지 못한 기록을 계정에 저장한 뒤 로그아웃한다.
    const synced = await flushRemote()
    await authApi.logout()
    // 계정에 모두 저장됐을 때만 이 컴퓨터의 사본을 지운다.
    if (synced) clearLocalCopies(user.value?.id)
    user.value = null
  }

  function setUser(data) {
    user.value = data
  }

  function reset() {
    user.value = null
  }

  return { user, checked, isLoggedIn, isStaff, fetchMe, login, signup, logout, setUser, reset }
})
