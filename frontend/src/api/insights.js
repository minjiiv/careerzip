import client from './client'

export const fetchDashboard = () => client.get('/dashboard/')
export const fetchStrategyReports = (params) => client.get('/strategy-reports/', { params })
export const createStrategyReport = () => client.post('/strategy-reports/', {})
