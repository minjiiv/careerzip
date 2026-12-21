import client from './client'

const notesUrl = (applicationId) => `/applications/${applicationId}/interview-notes/`

export const fetchInterviewNotes = (applicationId, params) =>
  client.get(notesUrl(applicationId), { params })
export const createInterviewNote = (applicationId, data) =>
  client.post(notesUrl(applicationId), data)
export const updateInterviewNote = (applicationId, noteId, data) =>
  client.patch(`${notesUrl(applicationId)}${noteId}/`, data)
export const deleteInterviewNote = (applicationId, noteId) =>
  client.delete(`${notesUrl(applicationId)}${noteId}/`)
