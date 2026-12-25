import { Link, Navigate } from 'react-router-dom'
import { Logo, ThemeToggle } from '../components'
import { useApp } from '../context'
import useMatchFeed from '../useMatchFeed'
import WagonWheel from '../WagonWheel'
import { batter, bowler, label, overs, partnership } from '../stats'

// Batting order of the demo replay (the feed does not send team names)
const teams = ['India', 'Australia']

const commentary = [
  ['18.2', 'Cummins to Kohli', 'FOUR! Full outside off, driven through deep extra cover.'],
  ['18.1', 'Cummins to Pandya', 'Short of a length, tucked to deep mid-wicket for a single.'],
  ['17.6', 'Hazlewood to Kohli', 'SIX! Pitched in the slot and launched over long-on.'],
]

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

        <p className="muted">The sections below are static sample content.</p>
        <section className="panel">
          <h3>Ball-by-Ball Commentary</h3>
          {commentary.map(([ball, title, text]) => <p key={ball}><b>{ball} · {title}</b><br />{text}</p>)}
        </section>
        <div className="columns">
          <section className="panel">
            <h3>Win Probability</h3>
            <meter min="0" max="100" value="64" />
            <p>India 64% · Australia 36%</p>
          </section>
          <section className="panel">
            <h3>Fan Poll</h3>
            <p>Will India chase this down in the 19th over?<br />Yes 78% · No 22%</p>
          </section>
        </div>
      </main>
    </>
  )
}
