import { useEffect, useState } from 'react'
import { useApp } from '../../context/AppContext'
import { getRecentMatches, getRecentPredictions, getStats } from '../../api'
import UserAvatar from '../../components/ui/UserAvatar'
import ProfileEditor from './ProfileEditor'
import RecentActivity from './RecentActivity'

export default function ProfilePage() {
  const { user, token, signOut } = useApp()
  const [data, setData] = useState(null)
  const [error, setError] = useState('')
  const [editing, setEditing] = useState(false)

  useEffect(() => {
    Promise.all([getStats(token), getRecentPredictions(token), getRecentMatches(token)])
      .then(([stats, predictions, matches]) => setData({ stats, predictions, matches }))
      .catch((e) => setError(e.message))
  }, [token])

  const s = data?.stats
  const last = data?.predictions.find((p) => p.status === 'scored')
  const since = user.created_at && new Date(user.created_at).toLocaleDateString('en-IN', { month: 'short', year: 'numeric' })
  const cards = s && [
    ['Total prediction points', `${s.total_points.toLocaleString('en-IN')} pts`, last && `+${last.points} pts last scored over`],
    ['Total predictions', `${s.total_predictions} overs`, `across ${s.matches_participated} matches`],
    ['Correct predictions', `${s.correct_predictions} exact`, `of ${s.scored_predictions} scored`],
    ['Prediction accuracy', `${s.accuracy.toFixed(1)}%`, <meter min="0" max="100" value={s.accuracy} aria-label="Accuracy" />],
    ['Global leaderboard rank', s.global_rank ? `#${s.global_rank}` : '–', '🏆'],
  ]

  return (
    <main className="wrap profile">
      <div className="banner" style={{ '--backdrop': `url("${user.backdrop_url || '/stadium.jpg'}")` }}>
        <UserAvatar url={user.avatar_url} />
        <div>
          <h1>{user.name}</h1>
          <p>{user.email}</p>
          {since && <small>Member since {since}</small>}
        </div>
        <button type="button" className="btn ghost" onClick={() => setEditing(!editing)}>{editing ? 'Cancel' : '✎ Edit profile'}</button>
      </div>
      {editing && <div className="panel"><ProfileEditor submitLabel="Save changes" onDone={() => setEditing(false)} /></div>}
      {error && <p className="error" role="alert">{error}</p>}
      {!data && !error && <p className="panel muted">Loading your stats…</p>}
      {data && (
        <>
          <div className="stat-grid">
            {cards.map(([label, value, note]) => (
              <div className="panel" key={label}><small>{label}</small><b>{value}</b><small>{note}</small></div>
            ))}
          </div>
          <RecentActivity predictions={data.predictions} matches={data.matches} />
        </>
      )}
      <button type="button" className="btn ghost wide logout" onClick={signOut}>Log out</button>
    </main>
  )
}
