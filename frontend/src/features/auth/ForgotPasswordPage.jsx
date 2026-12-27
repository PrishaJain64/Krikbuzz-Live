import { useState } from 'react'
import { Link } from 'react-router-dom'
import AuthLayout from './AuthLayout'
import { Field } from '../../components/ui/Field'
import { post } from '../../api'

export default function ForgotPasswordPage() {
  const [step, setStep] = useState('email') // email, code, password, done
  const [email, setEmail] = useState('')
  const [otp, setOtp] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function run(path, body, next) {
    setError(''); setBusy(true)
    try {
      await post(path, body)
      setStep(next)
    } catch (err) {
      setError(err.message)
    }
    setBusy(false)
  }

  function submit(e) {
    e.preventDefault()
    if (step === 'email') return run('forgot-password', { email }, 'code')
    if (step === 'code') return run('verify-otp', { email, otp }, 'password')
    if (password !== confirm) return setError('The passwords do not match.')
    run('reset-password', { email, otp, password }, 'done')
  }

  const intro = {
    email: 'Enter your registered email and we will send a 6-digit code.',
    code: `Enter the code sent to ${email}. It expires in 10 minutes.`,
    password: 'Code verified. Choose a new password.',
    done: 'Your password has been updated.',
  }[step]

  return (
    <AuthLayout headline="Back in the game." blurb="Reset your password with a code sent to your email."
      title="Reset password" intro={intro}>
      {step !== 'done' && (
        <form onSubmit={submit}>
          {step === 'email' && <Field key="email" label="Email Address" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />}
          {step === 'code' && <Field key="code" label="6-digit code" inputMode="numeric" autoComplete="one-time-code" pattern="[0-9]{6}" maxLength={6} value={otp} onChange={(e) => setOtp(e.target.value)} />}
          {step === 'password' && (
            <>
              <Field key="new" label="New password" type="password" minLength={8} maxLength={128} value={password} onChange={(e) => setPassword(e.target.value)} />
              <Field key="confirm" label="Confirm password" type="password" value={confirm} onChange={(e) => setConfirm(e.target.value)} />
            </>
          )}
          {error && <p className="error" role="alert">{error}</p>}
          <button className="btn wide" disabled={busy}>
            {busy ? 'Please wait…' : { email: 'Send code', code: 'Verify code', password: 'Update password' }[step]}
          </button>
          {step !== 'email' && (
            <button type="button" className="link" onClick={() => { setStep('email'); setOtp(''); setError('') }}>Request a new code</button>
          )}
        </form>
      )}
      <p className="muted"><Link to="/login">Back to log in</Link></p>
    </AuthLayout>
  )
}
