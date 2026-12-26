import { useState } from 'react'
import { useApp } from '../context'
import { askMatch } from '../api'
import { batter, bowler } from '../stats'

const suggestions = ['Who is the top scorer?', 'How many wickets have fallen?', 'What is the current run rate?',
  'Who is bowling?', 'How many runs are required to win?', 'How has the innings progressed?']
const Speech = window.SpeechRecognition || window.webkitSpeechRecognition

export default function AskMatch({ balls }) {
  const { token } = useApp()
  const [chat, setChat] = useState([])
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const last = balls.at(-1)
  const innings = balls.filter((b) => b.innings === last?.innings)
  const top = [...new Set(innings.map((b) => b.batter))]
    .map((n) => batter(innings, n)).sort((a, b) => b.runs - a.runs)[0]

  async function ask(question) {
    if (question.trim().length < 3 || busy) return
    setBusy(true); setText('')
    setChat((c) => [...c, { mine: true, text: question }])
    let answer
    try {
      answer = (await askMatch('demo', token, question.trim())).answer
    } catch (err) {
      answer = `Could not get an answer. ${err.message}`
    }
    setChat((c) => [...c, { text: answer }])
    setBusy(false)
  }

  function listen() {
    const speech = new Speech()
    speech.lang = 'en-IN'
    speech.onresult = (e) => setText(e.results[0][0].transcript)
    speech.start()
  }

  return (
    <>
      <div className="suggest">
        {suggestions.map((q) => <button key={q} type="button" className="btn ghost" disabled={busy} onClick={() => ask(q)}>{q}</button>)}
      </div>
      <section className="panel">
        <h3>Ask the Match</h3>
        {last && (
          <p className="facts">
            <span>Score <b>{last.score}/{last.wickets}</b></span>
            <span>Top scorer <b>{top.name} {top.runs} ({top.balls})</b></span>
            <span>Bowler <b>{last.bowler} {bowler(innings, last.bowler).figures}</b></span>
          </p>
        )}
        <div className="thread" aria-live="polite">
          {chat.map((m, i) => (
            <div key={i} className={m.mine ? 'msg mine' : 'msg'}><b>{m.mine ? 'You' : 'KrikAI'}</b><p>{m.text}</p></div>
          ))}
          {busy && <p className="muted">Reading the match…</p>}
        </div>
        <form className="compose" onSubmit={(e) => { e.preventDefault(); ask(text) }}>
          {Speech && <button type="button" className="btn ghost" onClick={listen} aria-label="Speak your question">🎤</button>}
          <input value={text} onChange={(e) => setText(e.target.value)} maxLength={500} aria-label="Question" placeholder="Ask about the match or players" />
          <button className="btn" disabled={busy}>Send</button>
        </form>
      </section>
    </>
  )
}
