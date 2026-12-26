import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useApp } from '../../context/AppContext'
import { post } from '../../api'

export default function Google({ text }) {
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
        const data = await post('google', { credential })
        signIn(data)
        navigate(data.is_new ? '/welcome' : '/matches')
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
