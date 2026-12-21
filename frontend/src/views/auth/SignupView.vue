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

const form = reactive({ username: '', password: '', passwordConfirm: '' })
const errors = ref({})
const message = ref('')
const busy = ref(false)

async function onSubmit() {
  errors.value = {}
  message.value = ''
  if (form.password !== form.passwordConfirm) {
    errors.value = { passwordConfirm: '비밀번호가 서로 달라요.' }
    return
  }
  busy.value = true
  try {
    const credentials = { username: form.username, password: form.password }
    await auth.signup(credentials)
    // 가입 직후 바로 로그인해서 프로필 입력으로 보낸다.
    await auth.login(credentials)
    toast.success('가입을 마쳤어요. 프로필을 채우면 맞춤 공고를 추천해 드려요.')
    router.replace({ name: 'profile' })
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
      <h1 class="page-title mt-2 mb-4">회원가입</h1>
    </div>
    <form novalidate @submit.prevent="onSubmit">
      <div class="mb-3">
        <label for="signup-username" class="form-label">아이디</label>
        <input
          id="signup-username"
          v-model.trim="form.username"
          class="form-control"
          :class="{ 'is-invalid': errors.username }"
          autocomplete="username"
          required
        />
        <div class="invalid-feedback">{{ errors.username }}</div>
      </div>
      <div class="mb-3">
        <label for="signup-password" class="form-label">비밀번호</label>
        <input
          id="signup-password"
          v-model="form.password"
          type="password"
          class="form-control"
          :class="{ 'is-invalid': errors.password }"
          autocomplete="new-password"
          required
        />
        <div class="form-text">8자 이상, 숫자만으로 된 비밀번호는 사용할 수 없어요.</div>
        <div class="invalid-feedback">{{ errors.password }}</div>
      </div>
      <div class="mb-3">
        <label for="signup-password2" class="form-label">비밀번호 확인</label>
        <input
          id="signup-password2"
          v-model="form.passwordConfirm"
          type="password"
          class="form-control"
          :class="{ 'is-invalid': errors.passwordConfirm }"
          autocomplete="new-password"
          required
        />
        <div class="invalid-feedback">{{ errors.passwordConfirm }}</div>
      </div>
      <p v-if="message" class="text-danger small">{{ message }}</p>
      <button type="submit" class="btn btn-dark btn-lg w-100" :disabled="busy">
        {{ busy ? '가입 중…' : '가입하기' }}
      </button>
    </form>
    <p class="text-center text-muted-cz small mt-3 mb-0">
      이미 계정이 있나요?
      <RouterLink :to="{ name: 'login', query: route.query }">로그인</RouterLink>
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
