import { useEffect, useRef, useState } from 'react'
import { useApp } from '../context'
import { getChat, sendChat } from '../api'

export default function FanChat({ live }) {
  const { user, token } = useApp()
  const [past, setPast] = useState([])
  const [text, setText] = useState('')
  const [sent, setSent] = useState([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const box = useRef(null)
  const messages = [...new Map([...past, ...live, ...sent].map((m) => [m.id, m])).values()]
    .sort((a, b) => a.id - b.id)

  useEffect(() => { getChat('demo', token).then(setPast).catch((e) => setError(e.message)) }, [token])
  useEffect(() => { box.current.scrollTop = box.current.scrollHeight }, [messages.length])

  async function submit(e) {
    e.preventDefault()
    if (!text.trim() || busy) return
    setBusy(true); setError('')
    try {
      const message = await sendChat('demo', token, text.trim())
      setSent((all) => [...all, message])
      setText('')
    } catch (err) {
      setError(err.message)
    }
    setBusy(false)
  }

  return (
    <section className="panel">
      <h3>Live Fan Chat</h3>
      <div className="thread" ref={box} aria-live="polite">
        {!messages.length && <p className="muted">No messages yet. Start the conversation.</p>}
        {messages.map((m) => (
          <div key={m.id} className={m.user_id === user.id ? 'msg mine' : 'msg'}>
            <b>{m.name}</b>
            <p>{m.text}</p>
          </div>
        ))}
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      <form className="compose" onSubmit={submit}>
        <input value={text} onChange={(e) => setText(e.target.value)} maxLength={280} aria-label="Message" placeholder="Send a message to the match room" />
        <button className="btn" disabled={busy || !text.trim()}>Send</button>
      </form>
      <small>{text.length}/280. Up to 5 messages every 10 seconds.</small>
    </section>
  )
}
