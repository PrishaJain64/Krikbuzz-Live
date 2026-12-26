import { createContext, useContext, useEffect, useState } from 'react'
import { getMe } from '../api'

const Ctx = createContext(null)
export const useApp = () => useContext(Ctx)

// A token past its expiry counts as logged out
function readSession() {
  try {
    const raw = localStorage.getItem('session') || sessionStorage.getItem('session')
    const s = JSON.parse(raw)
    const part = s.token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    return JSON.parse(atob(part)).exp * 1000 > Date.now() ? s : null
  } catch {
    return null
  }
}

export function AppProvider({ children }) {
  const [theme, setTheme] = useState(
    () => localStorage.getItem('theme') ||
      (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'),
  )
  const [session, setSession] = useState(readSession)

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    localStorage.setItem('theme', theme)
  }, [theme])

  const clear = () => {
    localStorage.removeItem('session')
    sessionStorage.removeItem('session')
  }
  const signIn = (data, remember = true) => {
    clear()
    ;(remember ? localStorage : sessionStorage).setItem('session', JSON.stringify(data))
    setSession(data)
  }
  const signOut = () => { clear(); setSession(null) }
  // Saves profile edits into whichever storage holds the session
  const updateUser = (user) => setSession((current) => {
    if (!current) return current
    const next = { ...current, user }
    const store = localStorage.getItem('session') ? localStorage : sessionStorage
    store.setItem('session', JSON.stringify(next))
    return next
  })
  useEffect(() => {
    window.addEventListener('session-expired', signOut)
    return () => window.removeEventListener('session-expired', signOut)
  }, [])
  // Picks up name or avatar changes made on another device
  useEffect(() => { if (session?.token) getMe(session.token).then(updateUser).catch(() => {}) }, [session?.token])

  const toggleTheme = () => setTheme(theme === 'dark' ? 'light' : 'dark')

  return (
    <Ctx.Provider value={{ theme, toggleTheme, user: session?.user, token: session?.token, signIn, signOut, updateUser }}>
      {children}
    </Ctx.Provider>
  )
}
