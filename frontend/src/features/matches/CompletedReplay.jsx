import { useEffect, useState } from 'react'
import { useApp } from '../../context/AppContext'
import { getCompletedSummaries } from '../../api'

const teams = ['India', 'Australia']

export default function CompletedReplay() {
  const { token } = useApp()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  // Checks again so the next finished replay replaces this one
  useEffect(() => {
    const load = () => getCompletedSummaries('demo', token)
      .then((d) => { setData(d); setError('') })
      .catch((e) => setError(e.message))
    load()
    const timer = setInterval(load, 15000)
    return () => clearInterval(timer)
  }, [token])

  if (error && !data) return <p className="error" role="alert">{error}</p>
  if (!data) return <p className="muted">Loading the last replay…</p>
  if (!data.innings.length) return <p className="panel muted">Summaries appear here when the first replay finishes.</p>

  return (
    <div className="panel">
      <b>India vs Australia T20, replay {data.game_no}</b>
      {data.innings.map((s) => (
        <div key={s.innings}>
          <h4>{teams[s.innings - 1]} innings</h4>
          <p>{s.text}</p>
          <ul>{s.highlights.map((h) => <li className="highlight" key={h.seq}>{h.text}</li>)}</ul>
        </div>
      ))}
    </div>
  )
}
