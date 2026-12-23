import client from './client'

const pathFor = (userId) => `/goal-planner/${userId}/`

export const fetchGoalPlanner = (userId) => client.get(pathFor(userId))
export const saveGoalPlanner = (userId, data, revision) =>
  client.put(pathFor(userId), { data, revision })
