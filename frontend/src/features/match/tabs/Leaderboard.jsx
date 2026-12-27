import { useEffect, useState } from 'react'
import { useApp } from '../../../context/AppContext'
import { getLeaderboard } from '../../../api'
import { Avatar, Icon } from '../../../components/ui/art'

import UserAvatar from '../../../components/ui/UserAvatar'

const SHOWN = 50
const accuracy = (p) => (p.played ? `${((p.correct * 100) / p.played).toFixed(1)}%` : '–')

export default function Leaderboard({ matchId, balls }) {
  const { token, user, signOut } = useApp()
  const [players, setPlayers] = useState(null)
  const [error, setError] = useState('')
  const last = balls.at(-1)
  // Points only change when an over is scored
  const over = last && `${last.game_no}-${last.innings}-${last.over_index}`

  useEffect(() => {
    let active = true
    const load = () => getLeaderboard(matchId, token)
      .then((d) => { if (active) { setPlayers(d.leaderboard); setError('') } })
      .catch((e) => active && (e.status === 401 ? signOut() : setError(e.message)))
    load()
    const timer = setInterval(load, 10000)
    return () => { active = false; clearInterval(timer) }
  }, [token, over])

  // Your own picture comes from the session, so a change shows at once
  const face = (p) => {
    const url = p.user_id === user.id ? user.avatar_url : p.avatar_url
    return url ? <UserAvatar url={url} /> : <Avatar id={p.user_id} />
  }
  const me = players?.find((p) => p.user_id === user.id)
  const rest = players?.slice(3, SHOWN) || []
  const row = (p, mine = p.user_id === user.id) => (
    <tr key={p.user_id} className={mine ? 'me' : undefined}>
      <td>#{p.rank}</td>
      <td>{face(p)}<span>{p.name}</span>{mine && <em className="you">YOU</em>}</td>
      <td>{p.correct} / {p.played}</td>
      <td>{accuracy(p)}</td>
      <td><b>{p.points} PTS</b></td>
    </tr>
  )

  return (
    <>
      <div className="row heading">
        <div>
          <h1>Match Leaderboard</h1>
          <p className="muted"><b className="live">● LIVE</b> IND vs AUS · T20 World Cup 2024 · Gros Islet</p>
        </div>
        <div className="stats">
          <div className="panel"><Icon name="users" />
            <p><small>Total users</small><b>{players ? `${players.length} ${players.length === 1 ? 'user' : 'users'}` : '–'}</b></p></div>
          <div className="panel mine"><Icon name="trophy" />
            <p><small>Your position</small><b>{me ? `#${me.rank} · ${me.points} PTS` : '–'}</b>
              {me?.last_points != null && <em>+{me.last_points} pts last over</em>}</p></div>
        </div>
      </div>

      {error && <p className="error" role="alert">{error}</p>}
      {!players && !error && <p className="panel muted">Loading leaderboard…</p>}
      {players?.length > 0 && (
        <>
          <ol className="podium">
            {players.slice(0, 3).map((p) => (
              <li key={p.user_id} data-rank={p.rank}>
                {p.rank === 1 && <span className="crown" aria-hidden="true">👑</span>}
                {face(p)}
                <em>#{p.rank}</em>
                <strong>{p.name}{p.user_id === user.id && ' (You)'}</strong>
                <b>{p.points} PTS</b>
                <small>{p.correct} correct · Accuracy {accuracy(p)}</small>
              </li>
            ))}
          </ol>

          {(rest.length > 0 || me) && (
            <section className="panel">
              <h3>Live Leaderboard Rankings</h3>
              <table className="ranks">
                <thead><tr><th>Rank</th><th>Player</th><th>Predictions</th><th>Accuracy</th><th>Total</th></tr></thead>
                <tbody>
                  {rest.map((p) => row(p))}
                  {/* Keep your own row visible when you are below the list */}
                  {me && me.rank > SHOWN && row(me)}
                </tbody>
              </table>
              {!rest.length && <p className="muted">More players will appear here from rank 4.</p>}
            </section>
          )}

          {/* Phones: pin your row to the bottom once it is further down than the first screen */}
          {me && me.rank > 8 && (
            <div className="pinned">
              <b>#{me.rank}</b>{face(me)}
              <span>You</span><em className="you">YOU</em>
              <span>{me.correct}/{me.played}</span><b>{me.points} PTS</b>
              {me.movement !== 0 && (
                <small className={me.movement > 0 ? 'up' : 'down'}>{me.movement > 0 ? '▲ +' : '▼ '}{me.movement}</small>
              )}
            </div>
          )}
        </>
      )}
    </>
  )
}
