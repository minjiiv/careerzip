import 'bootstrap/dist/css/bootstrap.min.css'
import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'

import App from './App.vue'
import router from './router'
import { onUnauthenticated } from './api/client'
import { useAuthStore } from './stores/auth'
import { useToastStore } from './stores/toast'

const app = createApp(App)
app.use(createPinia())
app.use(router)

// 세션이 끊긴 상태에서 회원 전용 API를 부르면 로그인 화면으로 보낸다.
onUnauthenticated(() => {
  useAuthStore().reset()
  const current = router.currentRoute.value
  if (current.name !== 'login') {
    useToastStore().error('로그인이 필요해요.')
    router.push({ name: 'login', query: { redirect: current.fullPath } })
  }
})

app.mount('#app')
