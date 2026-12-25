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
