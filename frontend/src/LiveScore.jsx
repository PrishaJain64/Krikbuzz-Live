import { Link } from 'react-router-dom'
import useMatchFeed from './useMatchFeed'
import { batter, bowler, label, overs } from './stats'

export function liveState(all) {
  const last = all.at(-1)
  if (!last) return null
  const innings = all.filter((b) => b.innings === last.innings)
  const first = all.filter((b) => b.innings === 1).at(-1)
  const chasing = last.innings === 2
  return {
    last, innings, chasing, first,
    team: chasing ? 'AUS' : 'IND', other: chasing ? 'IND' : 'AUS',
    flag: chasing ? '🇦🇺' : '🇮🇳', otherFlag: chasing ? '🇮🇳' : '🇦🇺',
    note: chasing
      ? (last.score > first.score ? 'Target reached'
        : `Target ${first.score + 1} · Need ${first.score + 1 - last.score} in ${120 - last.legal_balls} balls`)
      : 'Yet to bat',
  }
}

export default function LiveScore() {
  const { balls, status } = useMatchFeed('demo')
  const s = liveState(balls)
  if (!s) return <section className="score" id="live"><p>Live score: {status}</p></section>
  const { last, innings } = s
  const a = batter(innings, last.batter), b = batter(innings, last.non_striker)
  const bowl = bowler(innings, last.bowler)

  return (
    <section className="score" id="live">
      <p><em className="tag">● LIVE</em> <small>T20 World Cup 2024 replay · India vs Australia</small></p>
      <div className="duel">
        <div>
          <h3>{s.flag} {s.team} {last.score}/{last.wickets} <small>({overs(last.legal_balls)} ov)</small></h3>
          <p><b>CRR: {last.crr?.toFixed(2)}</b></p>
          <small>Batters: {a.name} {a.runs}{a.out ? '' : '*'} ({a.balls}), {b.name} {b.runs} ({b.balls})<br />Bowler: {bowl.name} {bowl.figures}</small>
        </div>
        <div>
          <h3>{s.other} {s.chasing && `${s.first.score}/${s.first.wickets}`} {s.otherFlag}</h3>
          <p>{s.note}</p>
        </div>
      </div>
      <div className="row recent">
        <div className="balls"><small>RECENT:</small>
          {innings.slice(-6).map((x) => <i key={x.seq} data-b={x.is_wicket ? 'W' : x.batter_runs}>{label(x)}</i>)}
        </div>
        <Link className="btn" to="/match/demo">Enter Match Centre →</Link>
      </div>
    </section>
  )
}
