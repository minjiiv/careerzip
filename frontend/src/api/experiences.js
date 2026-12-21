import client from './client'

export const fetchExperiences = (params) => client.get('/experiences/', { params })
export const createExperience = (data) => client.post('/experiences/', data)
export const fetchExperience = (id) => client.get(`/experiences/${id}/`)
export const updateExperience = (id, data) => client.patch(`/experiences/${id}/`, data)
export const deleteExperience = (id) => client.delete(`/experiences/${id}/`)
export const fetchAnalysis = (id) => client.get(`/experiences/${id}/analysis/`)
export const requestAnalysis = (id) => client.post(`/experiences/${id}/analysis/`, {})
export const updateAnalysis = (id, data) => client.patch(`/experiences/${id}/analysis/`, data)
