import { useEffect, useRef, useState } from 'react'
import { useApp } from '../../../context/AppContext'
import { askMatch } from '../../../api'
import { batter, bowler } from '../stats'
import useSideScroll from '../../../hooks/useSideScroll'

const suggestions = ['Who is the top scorer?', 'How many wickets have fallen?', 'What is the current run rate?',
  'Who is bowling?', 'How many runs are required to win?', 'How has the innings progressed?']
const Speech = window.SpeechRecognition || window.webkitSpeechRecognition

export default function AskMatch({ matchId, balls }) {
  const { token } = useApp()
  const [chat, setChat] = useState([])
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const row = useRef(null)
  useSideScroll(row, true)
  const thread = useRef(null)
  // Follow the newest question, the loading line and the answer
  useEffect(() => {
    thread.current.scrollTo({ top: thread.current.scrollHeight, behavior: 'smooth' })
  }, [chat.length, busy])
  const last = balls.at(-1)
  const innings = balls.filter((b) => b.innings === last?.innings)
  const best = (names, stat, order) => [...new Set(names)].map((n) => stat(innings, n)).sort(order)[0]
  const top = best(innings.map((b) => b.batter), batter, (a, b) => b.runs - a.runs)
  // figures read overs-maidens-runs-wickets: most wickets first, then fewest runs
  const part = (p, i) => Number(p.figures.split('-')[i])
  const ace = best(innings.map((b) => b.bowler), bowler, (a, b) => part(b, 3) - part(a, 3) || part(a, 2) - part(b, 2))

  async function ask(question) {
    if (question.trim().length < 3 || busy) return
    setBusy(true); setText('')
    setChat((c) => [...c, { mine: true, text: question }])
    let answer
    try {
      answer = (await askMatch(matchId, token, question.trim())).answer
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
      <section className="panel ask">
        <h3>Ask the Match</h3>
        <div className="suggest" ref={row}>
        {suggestions.map((q) => <button key={q} type="button" className="btn ghost" disabled={busy} onClick={() => ask(q)}>{q}</button>)}
      </div>
        {last && (
          <p className="facts">
            <span>Top scorer <b>{top.name} {top.runs} ({top.balls})</b></span>
            <span>Top bowler <b>{ace.name} {part(ace, 3)}/{part(ace, 2)}</b></span>
          </p>
        )}
        <div className="thread" ref={thread} aria-live="polite">
          {chat.map((m, i) => (
            <div key={i} className={m.mine ? 'msg mine' : 'msg ai'}><b>{m.mine ? 'You' : 'KrikAI'}</b><p>{m.text}</p></div>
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
