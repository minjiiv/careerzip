<script setup>
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { confirmLeave, discardUnsaved } from '@/composables/useUnsavedGuard'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { parseError } from '@/utils/errors'

const auth = useAuthStore()
const toast = useToastStore()
const router = useRouter()
const loggingOut = ref(false)

const menus = [
  { to: '/jobs', label: '채용공고' },
  { to: '/experiences', label: '경험 보관함' },
  { to: '/applications', label: '지원 관리' },
  { to: '/community', label: '커뮤니티' },
  { to: '/dashboard', label: '대시보드' },
]

async function onLogout() {
  if (loggingOut.value || !(await confirmLeave())) return
  loggingOut.value = true
  try {
    await auth.logout()
    discardUnsaved()
    toast.show('로그아웃했어요.')
    await router.push({ name: 'home' })
  } catch (error) {
    toast.error(parseError(error).message)
  } finally {
    loggingOut.value = false
  }
}
</script>

<template>
  <header class="app-header">
    <nav class="container d-flex align-items-center gap-4 py-3">
      <RouterLink to="/" class="logo">Career.zip</RouterLink>
      <ul class="nav gap-3 flex-grow-1">
        <li v-for="menu in menus" :key="menu.to">
          <RouterLink :to="menu.to" class="menu-link">{{ menu.label }}</RouterLink>
        </li>
      </ul>
      <div v-if="auth.isLoggedIn" class="d-flex align-items-center gap-3">
        <RouterLink to="/profile" class="menu-link">{{ auth.user.username }} 님</RouterLink>
        <button
          type="button"
          class="btn btn-outline-dark btn-sm"
          :disabled="loggingOut"
          @click="onLogout"
        >
          로그아웃
        </button>
      </div>
      <div v-else class="d-flex gap-2">
        <RouterLink to="/login" class="btn btn-outline-dark btn-sm">로그인</RouterLink>
        <RouterLink to="/signup" class="btn btn-dark btn-sm">회원가입</RouterLink>
      </div>
    </nav>
  </header>
</template>

<style scoped>
.app-header {
  border-bottom: 2px solid var(--cz-ink);
  background: #fff;
}
.logo {
  font-size: 1.4rem;
  font-weight: 800;
  color: var(--cz-ink);
  text-decoration: none;
}
.menu-link {
  color: var(--cz-muted);
  text-decoration: none;
  padding-bottom: 2px;
}
.menu-link.router-link-active {
  color: var(--cz-ink);
  font-weight: 700;
  border-bottom: 2px solid var(--cz-ink);
}
</style>
