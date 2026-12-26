export async function post(path, body) {
  let res
  try {
    res = await fetch(`/api/auth/${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
  } catch {
    throw new Error('Cannot reach the server. Check that the backend is running.')
  }
  const data = await res.json().catch(() => ({}))
  if (res.ok) return data
  const detail = Array.isArray(data.detail)
    ? data.detail.map((d) => d.msg).join('. ')
    : data.detail
  throw new Error(detail || `Request failed (${res.status}). Check the backend logs.`)
}

export async function getUpcoming(token) {
  const res = await fetch('/api/matches/upcoming', {
    headers: { Authorization: `Bearer ${token}` },
  })
  const data = await res.json().catch(() => ({}))
  if (res.ok) return data
  const error = new Error(data.detail || `Could not load matches (${res.status}).`)
  error.status = res.status
  throw error
}

export async function getCurrent(token) {
  const res = await fetch('/api/matches/current', { headers: { Authorization: `Bearer ${token}` } })
  const data = await res.json().catch(() => ({}))
  if (res.ok) return data
  throw new Error(data.detail || `Could not load live matches (${res.status}).`)
}

async function authed(path, token, body) {
  let res
  try {
    res = await fetch(`/api/matches/${path}`, {
      method: body ? 'POST' : 'GET',
      headers: { Authorization: `Bearer ${token}`, ...(body && { 'Content-Type': 'application/json' }) },
      body: body && JSON.stringify(body),
    })
  } catch {
    throw new Error('Cannot reach the server. Check that the backend is running.')
  }
  const data = await res.json().catch(() => ({}))
  if (res.ok) return data
  const error = new Error(typeof data.detail === 'string' ? data.detail : `Request failed (${res.status}).`)
  error.status = res.status
  throw error
}

export const getPredictions = (id, token) => authed(`${id}/predictions/me`, token)
export const getLeaderboard = (id, token) => authed(`${id}/leaderboard`, token)
export const getChat = (id, token) => authed(`${id}/chat`, token)
export const sendChat = (id, token, text) => authed(`${id}/chat`, token, { text })
export const askMatch = (id, token, question) => authed(`${id}/ask`, token, { question })
export const getSummaries = (id, token) => authed(`${id}/summaries`, token)
export const getCommentary = (id, token, since) => authed(`${id}/commentary?since=${since}&limit=100`, token)
export const predict = (id, token, body) => authed(`${id}/predictions`, token, body)
