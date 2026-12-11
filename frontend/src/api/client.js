import axios from 'axios'

const client = axios.create({
  baseURL: '/api/v1',
  // Django 기본 CSRF 쿠키/헤더 이름. 로그인 후 바뀐 쿠키 값도 요청마다 다시 읽는다.
  xsrfCookieName: 'csrftoken',
  xsrfHeaderName: 'X-CSRFToken',
  withCredentials: true,
  timeout: 35000, // GMS 호출 대비 (서버 제한 시간보다 약간 길게)
})

// 403 not_authenticated 처리는 화면 이동이 필요하므로 main.js에서 등록한다.
let unauthenticatedHandler = null
export function onUnauthenticated(handler) {
  unauthenticatedHandler = handler
}

client.interceptors.response.use(
  (response) => response,
  (error) => {
    const { status, data } = error.response ?? {}
    const skip = error.config?.skipAuthRedirect
    if (status === 403 && data?.code === 'not_authenticated' && !skip && unauthenticatedHandler) {
      unauthenticatedHandler()
    }
    return Promise.reject(error)
  },
)

export default client
