import { useEffect, useRef, useState } from 'react'
// The feed carries no written commentary, so each line is built from the delivery itself
function describe(b) {
  if (b.is_wicket) {
    const fielder = b.fielders?.[0]?.name
    return `OUT! ${b.player_out} is dismissed, ${b.dismissal_type}${fielder ? ` (${fielder})` : ''}.`
  }
  if (b.extra_type) return `${b.total_runs} run${b.total_runs === 1 ? '' : 's'} (${b.extra_type.replace('noballs', 'no ball').replace('legbyes', 'leg byes')}).`
  if (b.batter_runs === 6) return `SIX! ${b.batter} clears the rope.`
  if (b.batter_runs === 4) return `FOUR! ${b.batter} finds the boundary.`
  if (!b.total_runs) return `Dot ball to ${b.batter}.`
  return `${b.batter} takes ${b.total_runs === 1 ? 'a single' : `${b.total_runs} runs`}.`
}

const badge = (b) =>
  b.is_wicket ? 'WICKET' : `${b.total_runs} RUN${b.total_runs === 1 ? '' : 'S'}`
const kind = (b) => (b.is_wicket ? 'out' : b.batter_runs >= 4 ? 'boundary' : undefined)

const canSpeak = 'speechSynthesis' in window

export default function Commentary({ balls, lines = {} }) {
  const [on, setOn] = useState(false)
  const spoken = useRef(null)
  const latest = balls.at(-1)
  const text = latest ? lines[latest.seq] || describe(latest) : ''

  function say() {
    if (!latest || spoken.current === latest.seq) return
    spoken.current = latest.seq
    // Skip a ball rather than fall behind the live feed
    if (!speechSynthesis.speaking) speechSynthesis.speak(new SpeechSynthesisUtterance(text))
  }
  function toggle() {
    if (on) speechSynthesis.cancel()
    else { spoken.current = null; say() } // phones need the first line to start from a tap
    setOn(!on)
  }
  // Wait briefly so the backend's line can replace the built-in one
  useEffect(() => {
    if (!on) return
    const timer = setTimeout(say, 1200)
    return () => clearTimeout(timer)
  }, [on, latest?.seq, text])
  useEffect(() => () => { if (canSpeak) speechSynthesis.cancel() }, [])

  return (
    <section className="panel">
      <h3>Ball-by-Ball Commentary</h3>
      {canSpeak && <button type="button" className="btn ghost" aria-pressed={on} onClick={toggle}>{on ? '🔇 Stop voice' : '🔊 Listen'}</button>}
      {[...balls].reverse().map((b) => (
        <article className="comm" key={b.seq} data-kind={kind(b)}>
          <header>
            <span className="no">{b.over_index}.{b.ball_in_over}</span>
            <b>{b.bowler} to {b.batter}</b>
            <span className="badge">{badge(b)}</span>
          </header>
          <p>{lines[b.seq] || describe(b)}</p>
        </article>
      ))}
    </section>
  )
}
