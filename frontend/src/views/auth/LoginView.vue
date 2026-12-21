<script setup>
import { reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useToastStore } from '@/stores/toast'
import { parseError } from '@/utils/errors'
import FolderMascot from '@/components/common/FolderMascot.vue'

const auth = useAuthStore()
const toast = useToastStore()
const route = useRoute()
const router = useRouter()

const form = reactive({ username: '', password: '' })
const errors = ref({})
const message = ref('')
const busy = ref(false)

// 외부 주소로 이동하지 않도록 앱 내부 경로만 허용한다.
function safeRedirect(value) {
  return typeof value === 'string' && value.startsWith('/') && !value.startsWith('//') ? value : '/'
}

async function onSubmit() {
  busy.value = true
  errors.value = {}
  message.value = ''
  try {
    await auth.login(form)
    toast.success(`${auth.user.username} 님, 환영해요.`)
    router.replace(safeRedirect(route.query.redirect))
  } catch (error) {
    const parsed = parseError(error)
    errors.value = parsed.fields
    message.value = parsed.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <section class="auth-box panel mx-auto">
    <div class="text-center">
      <FolderMascot class="mascot" />
      <h1 class="page-title mt-2 mb-4">로그인</h1>
    </div>
    <form novalidate @submit.prevent="onSubmit">
      <div class="mb-3">
        <label for="login-username" class="form-label">아이디</label>
        <input
          id="login-username"
          v-model.trim="form.username"
          class="form-control"
          :class="{ 'is-invalid': errors.username }"
          autocomplete="username"
          required
        />
        <div class="invalid-feedback">{{ errors.username }}</div>
      </div>
      <div class="mb-3">
        <label for="login-password" class="form-label">비밀번호</label>
        <input
          id="login-password"
          v-model="form.password"
          type="password"
          class="form-control"
          :class="{ 'is-invalid': errors.password }"
          autocomplete="current-password"
          required
        />
        <div class="invalid-feedback">{{ errors.password }}</div>
      </div>
      <p v-if="message" class="text-danger small">{{ message }}</p>
      <button type="submit" class="btn btn-dark btn-lg w-100" :disabled="busy">
        {{ busy ? '로그인 중…' : '로그인' }}
      </button>
    </form>
    <p class="text-center text-muted-cz small mt-3 mb-0">
      계정이 없나요?
      <RouterLink :to="{ name: 'signup', query: route.query }">회원가입</RouterLink>
    </p>
  </section>
</template>

<style scoped>
.auth-box {
  max-width: 440px;
  margin-top: 1.5rem;
  padding: 2rem;
}
.mascot {
  width: 7rem;
}
</style>
