import { useEffect, useRef } from 'react'
import { Link, Navigate, useParams } from 'react-router-dom'
import { Logo, ThemeToggle, UserMenu } from '../components'
import { Flag } from '../art'
import Commentary from '../Commentary'
import Scorecard from './Scorecard'
import { useApp } from '../context'
import useMatchFeed from '../useMatchFeed'
import WagonWheel from '../WagonWheel'
import { batter, bowler, label, overs, partnership } from '../stats'
import Predictions from './Predictions'
import Leaderboard from './Leaderboard'
import FanChat from './FanChat'
import AskMatch from './AskMatch'

// Batting order of the demo replay (the feed does not send team names)
const teams = ['India', 'Australia']
const tabs = [['', 'Overview'], ['scorecard', 'Scorecard'], ['commentary', 'Commentary'], ['predictions', 'Predictions'], ['leaderboard', 'Leaderboard'], ['chat', 'Fan Chat'], ['ask', 'Ask the Match']]

export default function MatchCentre() {
  const { user } = useApp()
  const { tab = '' } = useParams()
  const { balls: all, status, chats } = useMatchFeed('demo')
  const bar = useRef(null)
  // Keep the selected tab in view on narrow screens
  useEffect(() => {
    const active = bar.current?.querySelector('[aria-current]')
    if (active) bar.current.scrollLeft = active.offsetLeft - (bar.current.clientWidth - active.clientWidth) / 2
  }, [tab, user])
  if (!user) return <Navigate to="/login" replace />
  if (!tabs.some(([path]) => path === tab)) return <Navigate to="/match/demo" replace />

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
      <header className="nav match-nav">
        <Logo />
        <nav><Link to="/">Home</Link><Link to="/matches" aria-current="page">Matches</Link></nav>
        <div className="actions">
          <span className="status" role="status" data-ok={status === 'Connected'}>● {status === 'Connected' ? 'Live stream connected' : status}</span>
          <ThemeToggle />
          <UserMenu />
        </div>
      </header>

      <main className="wrap centre">
        <nav className="tabs" ref={bar} aria-label="Match sections">
          {tabs.map(([path, name]) => (
            <Link key={name} to={path ? `/match/demo/${path}` : '/match/demo'} replace
              aria-current={path === tab ? 'page' : undefined}>{name}</Link>
          ))}
        </nav>

        {tab === 'predictions' ? <Predictions balls={all} />
          : tab === 'leaderboard' ? <Leaderboard balls={all} />
          : tab === 'scorecard' ? <Scorecard balls={all} teams={teams} />
          : tab === 'commentary' ? <Commentary balls={all} />
          : tab === 'chat' ? <FanChat live={chats} />
          : tab === 'ask' ? <AskMatch balls={all} />
          : !last ? (
          <p className="panel">Waiting for the next ball…</p>
        ) : (
          <>
            <section className="panel scoreboard">
              <div className="bar">
                <span>T20 World Cup 2024 · Gros Islet · {last.innings === 1 ? '1st' : '2nd'} innings</span>
                <b className="live">● LIVE</b>
              </div>
              <div className="teams">
                <div>
                  <Flag team={teams[last.innings - 1]} />
                  <p><b>{teams[last.innings - 1]}</b><strong>{last.score}/{last.wickets}</strong><small>({overs(last.legal_balls)} overs)</small></p>
                </div>
                <div>
                  <p><b>{teams[2 - last.innings]}</b><strong>{target ? `${first.score}/${first.wickets}` : '–'}</strong>
                    <small>{target ? `(${overs(first.legal_balls)} overs)` : 'Yet to bat'}</small></p>
                  <Flag team={teams[2 - last.innings]} />
                </div>
              </div>
              {target && (
                <p>{last.score >= target ? 'Target reached' : `${teams[1]} need ${target - last.score} runs in ${120 - last.legal_balls} balls`} · Target: {target}</p>
              )}
              <p className="rates">
                <span className="chip">CRR: {last.crr?.toFixed(2)}</span>
                {target && <span className="chip">RRR: {last.rrr?.toFixed(2) ?? '–'}</span>}
                <span>Partnership: <b>{stand.runs}</b> ({stand.balls} balls)</span>
              </p>
              <p className="recent-balls">Last 10 balls: <b>{innings.slice(-10).map(label).join(', ')}</b></p>
            </section>

            <div className="columns">
              <div>
                <section className="panel">
                  <h3>Current Players</h3>
                  <dl className="players">
                    {[['Faced last ball', striker], ['Non-striker', other]].map(([role, p], i) => (
                      <div key={role} className={i ? undefined : 'on'}>
                        <dt>{role}:</dt>
                        <dd><b>{p.name}{p.out ? ' (out)' : '*'}</b> — {p.runs} runs ({p.balls} balls) · {p.fours}x4, {p.sixes}x6 · SR {p.sr}</dd>
                      </div>
                    ))}
                    <div>
                      <dt>Current bowler:</dt>
                      <dd><b>{bowling.name}</b> — {bowling.figures} · Econ {bowling.economy} · This over: {over.map(label).join(', ')}</dd>
                    </div>
                  </dl>
                </section>
                <section className="panel">
                  <h3>Current Over ({last.over_index + 1}) · Recent Balls</h3>
                  <div className="balls">
                    {over.map((b) => <i key={b.seq} data-b={b.is_wicket ? 'W' : b.extra_type?.match(/wides|noballs/) ? 'X' : b.batter_runs}>{label(b)}</i>)}
                  </div>
                </section>
              </div>
              <WagonWheel balls={innings} name={last.batter} />
            </div>
          </>
        )}

        {!tab && last && <Commentary balls={innings.slice(-8)} />}
      </main>
    </>
  )
}
