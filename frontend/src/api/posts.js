import client from './client'

export const fetchPosts = (params) => client.get('/posts/', { params })
export const createPost = (data) => client.post('/posts/', data)
export const fetchPost = (id) => client.get(`/posts/${id}/`)
export const updatePost = (id, data) => client.patch(`/posts/${id}/`, data)
export const deletePost = (id) => client.delete(`/posts/${id}/`)
export const fetchComments = (postId, params) =>
  client.get(`/posts/${postId}/comments/`, { params })
export const createComment = (postId, data) => client.post(`/posts/${postId}/comments/`, data)
export const updateComment = (postId, id, data) =>
  client.patch(`/posts/${postId}/comments/${id}/`, data)
export const deleteComment = (postId, id) => client.delete(`/posts/${postId}/comments/${id}/`)
