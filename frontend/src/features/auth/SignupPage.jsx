import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import AuthLayout from './AuthLayout'
import Google from './GoogleButton'
import { Field } from '../../components/ui/Field'
import { useApp } from '../../context/AppContext'
import { post } from '../../api'

const strength = (p) =>
  [p.length >= 8, /[A-Z]/.test(p) && /[a-z]/.test(p), /\d/.test(p), /[^A-Za-z0-9]/.test(p)]
    .filter(Boolean).length

export default function Signup() {
  const { signIn } = useApp()
  const navigate = useNavigate()
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e) {
    e.preventDefault()
    const f = new FormData(e.target)
    if (password !== f.get('confirm')) return setError('Passwords do not match.')
    setError(''); setBusy(true)
    try {
      signIn(await post('signup', { name: f.get('name').trim(), email: f.get('email'), password }))
      navigate('/welcome')
    } catch (err) {
      setError(err.message); setBusy(false)
    }
  }

  return (
    <AuthLayout headline="Join the Game. Become Part of the Action."
      blurb="Get instant access to live ball-by-ball telemetry, bilingual commentary, predictions, and live match arenas."
      title="Create Your Account" intro="Get instant access to live ball-by-ball telemetry, bilingual commentary, and match arenas.">
      <form onSubmit={submit}>
        <Field label="Full Name" name="name" minLength={2} maxLength={100} placeholder="Virat Sharma" />
        <Field label="Email Address" name="email" type="email" placeholder="you@example.com" />
        <Field label="Password" type="password" minLength={8} maxLength={128}
          value={password} onChange={(e) => setPassword(e.target.value)} />
        <meter min="0" max="4" low="2" high="3" optimum="4" value={strength(password)}
          aria-label="Password strength" />
        <Field label="Confirm Password" name="confirm" type="password" />
        <div className="row">
          <label><input type="checkbox" required /> I agree to the Terms & Conditions and Privacy Policy</label>
        </div>
        {error && <p className="error" role="alert">{error}</p>}
        <button className="btn wide" disabled={busy}>{busy ? 'Creating…' : 'Create Account'}</button>
      </form>
      <Google text="or sign up with" />
      <p className="muted">Already have an account? <Link to="/login">Log In</Link></p>
    </AuthLayout>
  )
}
