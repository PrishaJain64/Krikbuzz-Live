import { Link, Navigate } from 'react-router-dom'
import { Logo, ThemeToggle } from '../components'
import { useApp } from '../context'
import useMatchFeed from '../useMatchFeed'
import WagonWheel from '../WagonWheel'
import { batter, bowler, label, overs, partnership } from '../stats'

// Batting order of the demo replay (the feed does not send team names)
const teams = ['India', 'Australia']

export default function MatchCentre() {
  const { user } = useApp()
  const { balls: all, status } = useMatchFeed('demo')
  if (!user) return <Navigate to="/login" replace />

  const last = all[all.length - 1]
  const innings = last ? all.filter((b) => b.innings === last.innings) : []
  const over = innings.filter((b) => b.over_index === last?.over_index)
  const stand = partnership(innings)
  const first = all.filter((b) => b.innings === 1).at(-1)
  const target = last?.innings === 2 ? first.score + 1 : null
  const striker = last && batter(innings, last.batter)
  const other = last && batter(innings, last.non_striker)
  const bowling = last && bowler(innings, last.bowler)

  return (
    <>
      <header className="nav">
        <Logo />
        <nav><Link to="/">Home</Link><Link to="/matches" aria-current="page">Matches</Link></nav>
        <div className="actions"><span className="status" role="status">● {status}</span><ThemeToggle /></div>
      </header>

      <main className="wrap centre">
        {!last ? (
          <p className="panel">Waiting for the next ball…</p>
        ) : (
          <>
            <section className="panel scoreboard">
              <p><b className="live">● LIVE</b> India vs Australia · Demo replay</p>
              <h1>{teams[last.innings - 1]} {last.score}/{last.wickets} <small>({overs(last.legal_balls)} overs)</small></h1>
              <p>
                CRR {last.crr?.toFixed(2)}
                {target && <> · RRR {last.rrr?.toFixed(2) ?? '–'} · Target {target}</>}
                {' '}· Partnership {stand.runs} ({stand.balls})
              </p>
              {target && (
                <p>{last.score >= target ? 'Target reached' : `Need ${target - last.score} from ${120 - last.legal_balls} balls`}
                  {' '}· India {first.score}/{first.wickets}</p>
              )}
              <p>Last 10 balls: {innings.slice(-10).map(label).join(', ')}</p>
            </section>

            <div className="columns">
              <div>
                <section className="panel">
                  <h3>Current Players</h3>
                  {[['Faced last ball', striker], ['Non-striker', other]].map(([role, p]) => (
                    <p key={role}>
                      <small>{role}: </small><b>{p.name}{p.out ? ' (out)' : '*'}</b> {p.runs} ({p.balls}) · {p.fours}x4, {p.sixes}x6 · SR {p.sr}
                    </p>
                  ))}
                  <p><small>Bowler: </small><b>{bowling.name}</b> {bowling.figures} · Econ {bowling.economy}</p>
                </section>
                <section className="panel">
                  <h3>Current Over ({last.over_index + 1})</h3>
                  <div className="balls">
                    {over.map((b) => <i key={b.seq} data-b={b.is_wicket ? 'W' : b.batter_runs}>{label(b)}</i>)}
                  </div>
                </section>
              </div>
              <WagonWheel balls={innings} name={last.batter} />
            </div>
          </>
        )}

        {last && (
          <section className="panel">
            <h3>Ball-by-Ball</h3>
            {innings.slice(-8).reverse().map((b) => (
              <p key={b.seq}><b>{b.over_index}.{b.ball_in_over} · {b.bowler} to {b.batter}</b><br />
                {b.is_wicket ? `WICKET! ${b.player_out} (${b.dismissal_type})` : `${b.total_runs} run(s)${b.extra_type ? `, ${b.extra_type}` : ''}`}</p>
            ))}
          </section>
        )}
      </main>
    </>
  )
}
