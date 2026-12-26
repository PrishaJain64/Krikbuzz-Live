import { batter, bowler, overs } from '../stats'

const names = (balls, ...keys) => [...new Set(balls.flatMap((b) => keys.map((k) => b[k])))]

function dismissal(balls, name) {
  const b = balls.find((x) => x.player_out === name)
  if (!b) return 'not out'
  const fielder = b.fielders?.[0]?.name
  if (b.dismissal_type === 'caught') return `c ${fielder || '?'} b ${b.bowler}`
  if (b.dismissal_type === 'bowled') return `b ${b.bowler}`
  if (b.dismissal_type === 'lbw') return `lbw b ${b.bowler}`
  return `${b.dismissal_type}${fielder ? ` (${fielder})` : ''}`
}

export default function Scorecard({ balls, teams }) {
  if (!balls.length) return <p className="panel">Waiting for the next ball…</p>
  return [...new Set(balls.map((b) => b.innings))].reverse().map((n) => {
    const innings = balls.filter((b) => b.innings === n)
    const last = innings.at(-1)
    return (
      <section className="panel" key={n}>
        <h3>{teams[n - 1]} {last.score}/{last.wickets} <small>({overs(last.legal_balls)} ov)</small></h3>
        <table className="card-table">
          <thead><tr><th>Batter</th><th>R</th><th>B</th><th>4s</th><th>6s</th><th>SR</th></tr></thead>
          <tbody>
            {names(innings, 'batter', 'non_striker').map((name) => {
              const p = batter(innings, name)
              return (
                <tr key={name}>
                  <td>{name}<small>{dismissal(innings, name)}</small></td>
                  <td><b>{p.runs}</b></td><td>{p.balls}</td><td>{p.fours}</td><td>{p.sixes}</td><td>{p.sr}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
        <p className="muted">Extras {innings.reduce((t, b) => t + b.extras, 0)}</p>
        <table className="card-table">
          <thead><tr><th>Bowler</th><th>O-M-R-W</th><th>Econ</th></tr></thead>
          <tbody>
            {names(innings, 'bowler').map((name) => {
              const p = bowler(innings, name)
              return <tr key={name}><td>{name}</td><td>{p.figures}</td><td>{p.economy}</td></tr>
            })}
          </tbody>
        </table>
      </section>
    )
  })
}
