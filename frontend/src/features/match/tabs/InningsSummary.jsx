import { useEffect, useState } from 'react'
import { useApp } from '../../../context/AppContext'
import { getSummaries } from '../../../api'

export default function InningsSummary({ matchId, live, game, innings }) {
  const { token } = useApp()
  const [past, setPast] = useState({ game: 0, list: [] })

  // Covers fans who join or reload after an innings has ended
  useEffect(() => {
    getSummaries(matchId, token).then((list) => setPast({ game, list })).catch(() => {})
  }, [token, game, innings])

  const all = new Map([...(past.game === game ? past.list : []), ...live].map((s) => [s.innings, s]))
  return [...all.values()].sort((a, b) => b.innings - a.innings).map((s) => (
    <section className="panel" key={s.innings}>
      <h3>{s.innings === 1 ? '1st' : '2nd'} innings summary</h3>
      <p>{s.text}</p>
      <ul>{s.highlights.map((h) => <li key={h.seq}>{h.text}</li>)}</ul>
    </section>
  ))
}
