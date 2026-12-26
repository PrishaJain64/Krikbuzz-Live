import { useEffect, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useApp } from './context'
import { Avatar } from './art'
import { post } from './api'
import useMatchFeed from './useMatchFeed'
import { liveState } from './LiveScore'
import { overs } from './stats'

export function Logo() {
  const { theme } = useApp()
  return <Link to="/"><img className="logo" src={`/logo-${theme}.png`} alt="Krikbuzz Live" /></Link>
}

export function ThemeToggle() {
  const { theme, toggleTheme } = useApp()
  return (
    <button type="button" className="btn ghost theme" onClick={toggleTheme}>
      {theme === 'dark' ? '☀ Light' : '☾ Dark'}
    </button>
  )
}

// Phone header: account and navigation behind the avatar
export function UserMenu() {
  const { user, signOut } = useApp()
  return (
    <details className="menu">
      <summary aria-label="Account menu"><Avatar id={user.id} /></summary>
      <div>
        <b>{user.name}</b>
        <Link to="/">Home</Link>
        <Link to="/matches">Matches</Link>
        <ThemeToggle />
        <button type="button" className="btn ghost" onClick={signOut}>Log out</button>
      </div>
    </details>
  )
}

export function Field({ label, type = 'text', ...props }) {
  const [show, setShow] = useState(false)
  const secret = type === 'password'
  return (
    <label className="field">
      {label}
      <span>
        <input type={secret && show ? 'text' : type} required {...props} />
        {secret && (
          <button type="button" onClick={() => setShow(!show)}>{show ? 'Hide' : 'Show'}</button>
        )}
      </span>
    </label>
  )
}

function LivePill() {
  const s = liveState(useMatchFeed('demo').balls)
  return (
    <p className="pill"><b>● LIVE</b> {s ? `${s.team} ${s.last.score}/${s.last.wickets} (${overs(s.last.legal_balls)}) vs ${s.other}` : 'IND vs AUS'}</p>
  )
}

export function AuthLayout({ headline, blurb, title, intro, children }) {
  return (
    <main className="auth">
      <div className="card">
        <aside>
          <LivePill />
          <div><h2>{headline}</h2><p>{blurb}</p></div>
        </aside>
        <section>
          <div className="right"><ThemeToggle /></div>
          <Logo />
          <h1>{title}</h1>
          <p className="muted">{intro}</p>
          {children}
        </section>
      </div>
    </main>
  )
}

export function Google({ text }) {
  const { theme, signIn } = useApp()
  const navigate = useNavigate()
  const box = useRef(null)
  const [error, setError] = useState('')
  const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID

  useEffect(() => {
    if (!clientId) return
    let active = true

    async function onCredential({ credential }) {
      try {
        signIn(await post('google', { credential }))
        navigate('/matches')
      } catch (err) {
        setError(err.message)
      }
    }

    function render() {
      if (!active) return
      window.google.accounts.id.initialize({ client_id: clientId, callback: onCredential })
      box.current.replaceChildren()
      window.google.accounts.id.renderButton(box.current, {
        theme: theme === 'dark' ? 'filled_black' : 'outline',
        size: 'large', text: 'continue_with',
        width: Math.min(300, box.current.clientWidth),
      })
    }

    let script = document.getElementById('gsi')
    if (!script) {
      script = document.createElement('script')
      script.id = 'gsi'
      script.src = 'https://accounts.google.com/gsi/client'
      script.async = true
      document.head.appendChild(script)
    }
    const failed = () => { script.remove(); setError('Could not load Google sign-in. Reload to try again.') }
    if (window.google?.accounts) render()
    else {
      script.addEventListener('load', render)
      script.addEventListener('error', failed)
    }

    return () => {
      active = false
      script.removeEventListener('load', render)
      script.removeEventListener('error', failed)
    }
  }, [theme])

  return (
    <>
      <p className="divider">{text}</p>
      {clientId
        ? <div className="google" ref={box} />
        : <p className="muted">Google sign-in is not configured.</p>}
      {error && <p className="error" role="alert">{error}</p>}
    </>
  )
}
