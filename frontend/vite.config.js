import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  server: {
    // Vue와 Django를 같은 출처로 맞춰 세션 쿠키·CSRF가 그대로 동작하게 한다.
    // 브라우저의 Host를 그대로 넘겨 포트가 바뀌어도 Origin과 일치하게 한다.
    proxy: { '/api': { target: 'http://127.0.0.1:8000', changeOrigin: false } },
  },
})
