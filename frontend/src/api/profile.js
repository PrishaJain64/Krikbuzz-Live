import { request } from './client'

const profile = (path, token, options) => request(`/api/profile/${path}`, { token, ...options })

export const getMe = (token) => profile('me', token)
export const updateMe = (token, body) => profile('me', token, { method: 'PATCH', body })
export const getAvatars = () => profile('avatars')
export const getStats = (token) => profile('stats', token)
export const getRecentPredictions = (token) => profile('recent-predictions', token)
export const getRecentMatches = (token) => profile('recent-matches', token)
export const getNotifications = (token) => profile('notifications', token)
export const saveNotifications = (token, body) => profile('notifications', token, { method: 'PATCH', body })
export const uploadAvatar = (token, file) => {
  const body = new FormData()
  body.append('file', file)
  return profile('avatar', token, { body })
}
