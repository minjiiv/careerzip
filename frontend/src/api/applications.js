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

export const fetchEssays = (appId, params) =>
  client.get(`/applications/${appId}/essays/`, { params })
export const createEssay = (appId, data) => client.post(`/applications/${appId}/essays/`, data)
export const updateEssay = (appId, essayId, data) =>
  client.patch(`/applications/${appId}/essays/${essayId}/`, data)
export const deleteEssay = (appId, essayId) =>
  client.delete(`/applications/${appId}/essays/${essayId}/`)
export const requestEssayMatches = (appId, essayId) =>
  client.post(`/applications/${appId}/essay-matches/`, { essay_id: essayId })
export const requestEssayFeedback = (appId, essayId, draft) =>
  client.post(`/applications/${appId}/essay-feedback/`, { essay_id: essayId, draft })
