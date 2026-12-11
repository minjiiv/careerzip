import client from './client'

export const getCsrf = () => client.get('/auth/csrf/')
export const signup = (data) => client.post('/auth/signup/', data)
export const login = (data) => client.post('/auth/login/', data)
export const logout = () => client.post('/auth/logout/')
