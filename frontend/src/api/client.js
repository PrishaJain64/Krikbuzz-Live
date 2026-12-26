export async function request(url, { token, method, body } = {}) {
  let res
  const form = body instanceof FormData // the browser sets its own Content-Type
  try {
    res = await fetch(url, {
      method: method || (body ? 'POST' : 'GET'),
      headers: {
        ...(token && { Authorization: `Bearer ${token}` }),
        ...(body && !form && { 'Content-Type': 'application/json' }),
      },
      body: form ? body : body && JSON.stringify(body),
    })
  } catch {
    throw new Error('Cannot reach the server. Check that the backend is running.')
  }
  const data = await res.json().catch(() => ({}))
  if (res.ok) return data
  if (res.status === 401 && token) window.dispatchEvent(new Event('session-expired'))
  const detail = Array.isArray(data.detail) ? data.detail.map((d) => d.msg).join('. ') : data.detail
  const error = new Error(detail || `Request failed (${res.status}).`)
  error.status = res.status
  throw error
}
