import { useEffect, useState } from 'react'
import { useApp } from '../../../context/AppContext'
import { getLeaderboard, getPredictions, predict } from '../../../api'
import { overs } from '../stats'

// Must match PREDICTION_BUCKETS in the backend
const buckets = [
  ['0-5', 'Tight / Maiden', 'Good bowling and dot balls'],
  ['6-10', 'Steady Over', 'Singles, doubles and a boundary'],
  ['11+', 'Big Over', 'Multiple boundaries'],
]
const range = (bucket) => `${bucket.replace('-', '–')} Runs`
const result = (p) =>
  p.status !== 'scored' ? ['wait', 'Pending']
    : p.points === 10 ? ['hit', '✓ Correct']
      : p.points ? ['near', '≈ Adjacent'] : ['miss', '✕ Missed']

export default function Predictions({ matchId, balls }) {
  const { token, signOut } = useApp()
  const [data, setData] = useState(null)
  const [pick, setPick] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const last = balls.at(-1)
  const [rank, setRank] = useState(null)
  const { user } = useApp()
  const first = balls.filter((b) => b.innings === 1).at(-1)
  const chase = last?.innings === 2
    ? { target: first.score + 1, need: first.score + 1 - last.score, balls: 120 - last.legal_balls }
    : null

  const fail = (e) => (e.status === 401 ? signOut() : setError(e.message))
  const load = () => getPredictions(matchId, token).then(setData)

  // Windows open, lock and score as deliveries arrive, so refresh on each one
  useEffect(() => {
    let active = true
    getPredictions(matchId, token)
      .then((d) => { if (active) { setData(d); setError('') } })
      .catch((e) => active && fail(e))
    return () => { active = false }
  }, [token, last?.seq])

  useEffect(() => {
    getLeaderboard(matchId, token)
      .then((d) => setRank(d.leaderboard.find((p) => p.user_id === user.id)?.rank))
      .catch(() => {})
  }, [token, last?.over_index])

  const open = data?.window
  const key = open && `${open.innings}-${open.over}`
  // A choice belongs to one over and must not carry into the next
  const chosen = open?.my_bucket || (pick && pick.key === key ? pick.bucket : null)

  async function lockIn() {
    setBusy(true); setError('')
    try {
      await predict(matchId, token, { innings: open.innings, over: open.over, bucket: chosen })
      await load()
    } catch (e) {
      fail(e)
      load().catch(() => {})
    } finally {
      setBusy(false)
    }
  }

  const scored = data?.history.filter((p) => p.status === 'scored') || []
  const correct = scored.filter((p) => p.points === 10).length
  const bowled = balls.filter((b) => b.innings === last?.innings && b.over_index === last?.over_index && b.is_legal).length
  const left = 6 - bowled

  return (
    <>
      <div className="heading">
        <h1>Predict the Next Over</h1>
        <p className="muted">Live Over Prediction Arena</p>
        <p className="matchline">
          {last
            ? <><b className="live">● LIVE</b> · <b>{chase ? 'AUS' : 'IND'} {last.score}/{last.wickets} ({overs(last.legal_balls)} ov) vs {chase ? 'IND' : 'AUS'}</b>
              {chase && <> · Target {chase.target}</>} · Gros Islet</>
            : 'Waiting for the first ball…'}
        </p>
      </div>

      <section className="panel arena">
        {!open ? (
          <p className="muted center">{data ? 'Predictions are closed. The next over opens shortly.' : 'Loading…'}</p>
        ) : (
          <>
            <div className="row arena-head">
              <small>{open.innings === 1 ? '1st' : '2nd'} innings · Upcoming over: <b>Over {open.over + 1}</b></small>
              <span className="timer">
                {last && open.innings === last.innings && left > 0
                  ? `⏳ Locks in about ${left} ball${left > 1 ? 's' : ''}` : '⏳ Locks at the first ball'}
              </span>
            </div>
            <h2>How many runs will be scored in the next over?</h2>
            {chase && chase.need > 0 && open.innings === 2 && (
              <p className="muted center">Current situation: Australia need {chase.need} runs in {chase.balls} balls.</p>
            )}
            <p className="scoring"><b>+10 PTS</b> exact · <b>+3 PTS</b> adjacent</p>
            <div className="buckets" role="group" aria-label="Runs in the next over">
              {buckets.map(([value, name, hint]) => (
                <button key={value} type="button" className="bucket" aria-pressed={chosen === value}
                  disabled={busy || !!open.my_bucket} onClick={() => setPick({ key, bucket: value })}>
                  <span><b>{range(value)}</b>{chosen === value && <em>✓ Selected</em>}</span>
                  <small>{name} · {hint}</small>
                </button>
              ))}
            </div>
            <button className="btn wide lock" disabled={!chosen || busy || !!open.my_bucket} onClick={lockIn}>
              {open.my_bucket ? `✓ Locked in: ${range(open.my_bucket)} (Over ${open.over + 1})`
                : busy ? 'Locking in…'
                  : chosen ? `Lock In Prediction: ${range(chosen)} (Over ${open.over + 1}) →` : 'Choose a range'}
            </button>
            <p className="muted center">
              <small>{open.entries} {open.entries === 1 ? 'fan has' : 'fans have'} locked in for Over {open.over + 1}.</small>
            </p>
          </>
        )}
        {error && <p className="error center" role="alert">{error}</p>}
      </section>

      <section>
        <h3>Your Prediction History</h3>
        {scored.length > 0 && (
          <p className="muted">Accuracy: {Math.round((correct * 100) / scored.length)}% ({correct}/{scored.length} correct, last {data.history.length} picks){rank && ` · Rank #${rank}`}</p>
        )}
        {data && !data.history.length && <p className="panel muted">No predictions yet. Make your first pick above.</p>}
        <ul className="history">
          {data?.history.map((p) => {
            const [kind, text] = result(p)
            return (
              <li key={p.id}>
                <span>Over {p.over + 1} <small>Inn {p.innings}</small></span>
                <span><small>Bowler</small> {p.bowler || '–'}</span>
                <span><small>Predicted</small> <b>{range(p.bucket)}</b></span>
                <span><small>Actual</small> <b>{p.actual_runs == null ? '–' : `${p.actual_runs} Run${p.actual_runs === 1 ? '' : 's'}`}</b></span>
                <span className="pts">{p.status === 'scored' ? `+${p.points} PTS` : ''}</span>
                <span className={`result ${kind}`}>{text}</span>
              </li>
            )
          })}
        </ul>
      </section>
    </>
  )
}
