import client from './client'

// 세션 확인에도 쓰므로 미로그인 403에서 로그인 화면으로 보내지 않는다.
export const fetchProfile = () => client.get('/profile/', { skipAuthRedirect: true })
export const updateProfile = (data) => client.patch('/profile/', data)
