import { request } from './client'

const authed = (path, token, body) => request(`/api/matches/${path}`, { token, body })

export const getUpcoming = (token) => authed('upcoming', token)
export const getCurrent = (token) => authed('current', token)
export const getPredictions = (id, token) => authed(`${id}/predictions/me`, token)
export const getLeaderboard = (id, token) => authed(`${id}/leaderboard`, token)
export const getChat = (id, token) => authed(`${id}/chat`, token)
export const sendChat = (id, token, text) => authed(`${id}/chat`, token, { text })
export const askMatch = (id, token, question) => authed(`${id}/ask`, token, { question })
export const getSummaries = (id, token) => authed(`${id}/summaries`, token)
export const getCommentary = (id, token, since) => authed(`${id}/commentary?since=${since}&limit=100`, token)
export const predict = (id, token, body) => authed(`${id}/predictions`, token, body)
export const getCompletedSummaries = (id, token) => authed(`${id}/completed-summaries`, token)
