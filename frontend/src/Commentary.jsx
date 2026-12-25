// The feed carries no written commentary, so each line is built from the delivery itself
function describe(b) {
  if (b.is_wicket) {
    const fielder = b.fielders?.[0]?.name
    return `OUT! ${b.player_out} is dismissed, ${b.dismissal_type}${fielder ? ` (${fielder})` : ''}.`
  }
  if (b.extra_type) return `${b.total_runs} run${b.total_runs === 1 ? '' : 's'} (${b.extra_type.replace('noballs', 'no ball').replace('legbyes', 'leg byes')}).`
  if (b.batter_runs === 6) return `SIX! ${b.batter} clears the rope.`
  if (b.batter_runs === 4) return `FOUR! ${b.batter} finds the boundary.`
  if (!b.total_runs) return `Dot ball to ${b.batter}.`
  return `${b.batter} takes ${b.total_runs === 1 ? 'a single' : `${b.total_runs} runs`}.`
}

const badge = (b) =>
  b.is_wicket ? 'WICKET' : `${b.total_runs} RUN${b.total_runs === 1 ? '' : 'S'}`
const kind = (b) => (b.is_wicket ? 'out' : b.batter_runs >= 4 ? 'boundary' : undefined)

export default function Commentary({ balls }) {
  return (
    <section className="panel">
      <h3>Ball-by-Ball Commentary</h3>
      {[...balls].reverse().map((b) => (
        <article className="comm" key={b.seq} data-kind={kind(b)}>
          <header>
            <span className="no">{b.over_index}.{b.ball_in_over}</span>
            <b>{b.bowler} to {b.batter}</b>
            <span className="badge">{badge(b)}</span>
          </header>
          <p>{describe(b)}</p>
        </article>
      ))}
    </section>
  )
}
