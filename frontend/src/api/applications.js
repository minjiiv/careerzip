import client from './client'

export const fetchApplications = (params) => client.get('/applications/', { params })
export const createApplication = (data) => client.post('/applications/', data)
export const fetchApplication = (id) => client.get(`/applications/${id}/`)
export const updateApplication = (id, data) => client.patch(`/applications/${id}/`, data)
export const deleteApplication = (id) => client.delete(`/applications/${id}/`)

export const fetchStages = (appId, params) =>
  client.get(`/applications/${appId}/stages/`, { params })
export const createStage = (appId, data) => client.post(`/applications/${appId}/stages/`, data)
export const updateStage = (appId, stageId, data) =>
  client.patch(`/applications/${appId}/stages/${stageId}/`, data)
export const deleteStage = (appId, stageId) =>
  client.delete(`/applications/${appId}/stages/${stageId}/`)
