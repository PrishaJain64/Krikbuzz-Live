import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useApp } from './context'

export function Logo() {
  const { theme } = useApp()
  return <Link to="/"><img className="logo" src={`/logo-${theme}.png`} alt="Krikbuzz Live" /></Link>
}

export function ThemeToggle() {
  const { theme, toggleTheme } = useApp()
  return (
    <button type="button" className="btn ghost" onClick={toggleTheme}>
      {theme === 'dark' ? '☀ Light' : '☾ Dark'}
    </button>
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

export function AuthLayout({ headline, blurb, title, intro, children }) {
  return (
    <main className="auth">
      <div className="card">
        <aside>
          <p className="pill"><b>● LIVE</b> IND vs AUS</p>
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
  return (
    <>
      <p className="divider">{text}</p>
      <button type="button" className="btn ghost wide" disabled>Google (coming soon)</button>
    </>
  )
}
