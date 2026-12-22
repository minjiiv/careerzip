import client from './client'
import { getCsrf } from './auth'

export const fetchJobPostings = (params) => client.get('/job-postings/', { params })
export const fetchJobPosting = (id) => client.get(`/job-postings/${id}/`)
export const saveJobBookmark = (id) => client.put(`/job-postings/${id}/bookmark/`)
export const removeJobBookmark = (id) => client.delete(`/job-postings/${id}/bookmark/`)
export const fetchJobRecommendations = () => client.get('/job-posting-recommendations/')
export const fetchJobRefreshStatus = () => client.get('/job-postings/refresh/')
export async function refreshJobPostings() {
  await getCsrf()
  return client.post('/job-postings/refresh/', null, { timeout: 150_000 })
}
