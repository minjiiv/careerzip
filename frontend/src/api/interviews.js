import client from './client'

const notesUrl = (applicationId) => `/applications/${applicationId}/interview-notes/`
const questionsUrl = (applicationId) => `/applications/${applicationId}/interview-question-sets/`

export const fetchInterviewNotes = (applicationId, params) =>
  client.get(notesUrl(applicationId), { params })
export const createInterviewNote = (applicationId, data) =>
  client.post(notesUrl(applicationId), data)
export const updateInterviewNote = (applicationId, noteId, data) =>
  client.patch(`${notesUrl(applicationId)}${noteId}/`, data)
export const deleteInterviewNote = (applicationId, noteId) =>
  client.delete(`${notesUrl(applicationId)}${noteId}/`)
export const fetchInterviewQuestionSets = (applicationId, params) =>
  client.get(questionsUrl(applicationId), { params })
export const createInterviewQuestionSet = (applicationId, experienceIds) =>
  client.post(questionsUrl(applicationId), { experience_ids: experienceIds })
