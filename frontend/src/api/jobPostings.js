import client from './client'

export const fetchJobPostings = (params) => client.get('/job-postings/', { params })
export const fetchJobPosting = (id) => client.get(`/job-postings/${id}/`)
export const fetchJobRecommendations = () => client.get('/job-posting-recommendations/')
