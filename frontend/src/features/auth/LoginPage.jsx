import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import AuthLayout from './AuthLayout'
import Google from './GoogleButton'
import { Field } from '../../components/ui/Field'
import { useApp } from '../../context/AppContext'
import { post } from '../../api'

export default function Login() {
  const { signIn } = useApp()
  const navigate = useNavigate()
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(e) {
    e.preventDefault()
    const f = new FormData(e.target)
    setError(''); setBusy(true)
    try {
      const data = await post('login', { email: f.get('email'), password: f.get('password') })
      signIn(data, f.has('remember'))
      navigate('/matches')
    } catch (err) {
      setError(err.message); setBusy(false)
    }
  }

  return (
    <AuthLayout headline="Your Match. Your Moments. Your Community."
      blurb="Join millions of fans. Stream ball-by-ball telemetry, live predictions, and bilingual fan arenas."
      title="Welcome Back" intro="Sign in to access live match telemetry, bilingual commentary, and fan arenas.">
      <form onSubmit={submit}>
        <Field label="Email Address" name="email" type="email" placeholder="you@example.com" />
        <Field label="Password" name="password" type="password" />
        <div className="row">
          <label><input type="checkbox" name="remember" defaultChecked /> Remember me</label>
          <button type="button" className="link"
            onClick={() => setError('Password reset is not available yet.')}>Forgot password?</button>
        </div>
        {error && <p className="error" role="alert">{error}</p>}
        <button className="btn wide" disabled={busy}>{busy ? 'Logging in…' : 'Log In'}</button>
      </form>
      <Google text="or continue with" />
      <p className="muted">Don’t have an account? <Link to="/signup">Create an account</Link></p>
    </AuthLayout>
  )
}
