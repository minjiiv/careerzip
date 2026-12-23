import client from './client'

// 목표, 직무 성향 결과, 자소서 임시 초안처럼 화면에서 만든 기록을 계정에 저장한다.
const path = (key) => `/storage/${encodeURIComponent(key)}/`

export const fetchStored = (key) => client.get(path(key), { skipAuthRedirect: true })
export const putStored = (key, value) => client.put(path(key), { value })
export const deleteStored = (key) => client.delete(path(key))
export const fetchStoredList = (prefix) =>
  client.get('/storage/', { params: { prefix }, skipAuthRedirect: true })
