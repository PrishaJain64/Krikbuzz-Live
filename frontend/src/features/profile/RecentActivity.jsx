import { useState } from 'react'

const views = ['All activity', 'Predictions', 'Matches']

export default function RecentActivity({ predictions, matches }) {
  const [view, setView] = useState(views[0])
  const showMatches = view !== 'Predictions'
  const showPicks = view !== 'Matches'
  const empty = !(showMatches && matches.length) && !(showPicks && predictions.length)

  return (
    <div className="panel activity">
      <h3>Recent predictions and matches</h3>
      <div className="actions">
        {views.map((v) => (
          <button key={v} type="button" className={v === view ? 'btn' : 'btn ghost'} aria-pressed={v === view} onClick={() => setView(v)}>{v}</button>
        ))}
      </div>
      {empty && <p className="muted">Nothing here yet. Make a prediction in a live match.</p>}
      {showMatches && matches.map((m) => (
        <div className="entry" key={m.match_id}>
          <span><b>{m.match_name}</b><small>{m.total_predictions} picks, {m.correct_predictions} exact</small></span>
          <b>+{m.total_points} pts total</b>
        </div>
      ))}
      {showPicks && predictions.map((p, i) => (
        <div className="entry" key={i}>
          <span><b>{p.match_name}, over {p.over_index + 1}</b>
            <small>Predicted {p.bucket} runs, actual {p.actual_runs ?? 'pending'}</small></span>
          <b>{p.status !== 'scored' ? 'Pending' : p.points === 10 ? '+10 ✓ Exact' : p.points ? `+${p.points} ≈ Adjacent` : '✕ Missed'}</b>
        </div>
      ))}
    </div>
  )
}
