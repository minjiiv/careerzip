<script setup>
import { nextTick, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { confirmLeave, discardUnsaved } from '@/composables/useUnsavedGuard'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { parseError } from '@/utils/errors'
import AppIcon from '@/components/common/AppIcon.vue'

const auth = useAuthStore()
const toast = useToastStore()
const route = useRoute()
const router = useRouter()
const loggingOut = ref(false)
const menuEl = ref(null)

const menus = [
  { to: '/', label: '홈' },
  { to: '/experiences', label: '경험 보관함' },
  { to: '/jobs', label: '채용공고' },
  { to: '/applications', label: '지원 관리' },
  { to: '/essays', label: '자소서' },
  { to: '/goals', label: '목표' },
  { to: '/community', label: '커뮤니티' },
  { to: '/dashboard', label: '대시보드' },
]

// 상세 화면에서도 메뉴를 표시한다. 지원 건의 자소서 화면은 '자소서'에 속한다.
function isActive(to) {
  const path = route.name === 'essays' ? '/essays' : route.path
  return path === to || (to !== '/' && path.startsWith(`${to}/`))
}

// 메뉴를 옆으로 넘기는 좁은 화면에서 현재 메뉴가 가려지지 않게 한다.
watch(
  () => route.path,
  async () => {
    await nextTick()
    const active = menuEl.value?.querySelector('.active')
    if (active) {
      menuEl.value.scrollLeft =
        active.offsetLeft - (menuEl.value.clientWidth - active.offsetWidth) / 2
    }
  },
  { immediate: true },
)

async function onLogout() {
  if (loggingOut.value || !(await confirmLeave())) return
  loggingOut.value = true
  try {
    await auth.logout()
    discardUnsaved()
    toast.show('로그아웃했어요.')
    await router.push({ name: 'start' })
  } catch (error) {
    toast.error(parseError(error).message)
  } finally {
    loggingOut.value = false
  }
}
</script>

<template>
  <header class="app-header">
    <div class="container header-inner">
      <RouterLink to="/start" class="logo">
        <img src="/favicon.svg" alt="" width="44" height="44" />
        Career.zip
      </RouterLink>
      <nav ref="menuEl" class="menu" aria-label="주요 메뉴">
        <RouterLink
          v-for="menu in menus"
          :key="menu.to"
          :to="menu.to"
          :class="['menu-link', { active: isActive(menu.to) }]"
          >{{ menu.label }}</RouterLink
        >
      </nav>
      <div v-if="auth.isLoggedIn" class="account">
        <RouterLink to="/profile" class="profile-link">
          <span class="avatar"><AppIcon name="user" /></span>
          <span class="username">{{ auth.user.username }} 님</span>
        </RouterLink>
        <button
          type="button"
          class="btn btn-outline-secondary btn-sm"
          :disabled="loggingOut"
          @click="onLogout"
        >
          로그아웃
        </button>
      </div>
      <div v-else class="account">
        <RouterLink to="/login" class="btn btn-outline-dark btn-sm">로그인</RouterLink>
        <RouterLink to="/signup" class="btn btn-dark btn-sm">회원가입</RouterLink>
      </div>
    </div>
  </header>
</template>

<style scoped>
.app-header {
  border-bottom: 1px solid var(--cz-line);
}
.header-inner {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem 1rem;
  padding-top: 0.75rem;
  padding-bottom: 0.75rem;
}
.logo {
  font-family: var(--cz-title-font);
  display: flex;
  align-items: center;
  gap: 0.6rem;
  font-size: 1.4rem;
  font-weight: 800;
  color: var(--cz-ink);
  text-decoration: none;
}
.menu {
  position: relative;
  display: flex;
  gap: 0.25rem;
}
.menu-link {
  flex-shrink: 0;
  padding: 0.4rem 0.95rem;
  border-radius: 999px;
  color: var(--cz-ink);
  font-weight: 600;
  text-decoration: none;
}
.menu-link:hover {
  background: var(--cz-soft);
}
.menu-link.active {
  background: var(--cz-green);
  color: var(--cz-green-ink);
}
.account {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}
.profile-link {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: var(--cz-ink);
  font-weight: 600;
  text-decoration: none;
}
.avatar {
  display: grid;
  place-items: center;
  width: 2.25rem;
  height: 2.25rem;
  border-radius: 50%;
  background: var(--cz-gray);
  color: var(--cz-gray-ink);
  font-size: 1.2rem;
}
.username {
  max-width: 8rem;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* 좁은 화면: 메뉴를 둘째 줄로 내리고 옆으로 넘긴다. */
@media (max-width: 1199.98px) {
  .menu {
    order: 1;
    flex-basis: 100%;
    overflow-x: auto;
    scrollbar-width: none;
  }
}
@media (max-width: 767.98px) {
  /* 오른쪽을 흐리게 해 메뉴가 더 있음을 알린다. */
  .menu {
    padding-right: 2.5rem;
    mask-image: linear-gradient(to right, #000 calc(100% - 3rem), transparent);
  }
}

/* 휴대폰에서는 사용자 이름을 스크린 리더에만 남긴다. */
@media (max-width: 575.98px) {
  .username {
    position: absolute;
    width: 1px;
    height: 1px;
    clip-path: inset(50%);
  }
}
</style>
