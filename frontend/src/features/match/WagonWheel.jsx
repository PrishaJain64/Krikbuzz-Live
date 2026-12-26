// The feed has no shot direction, so the angle is made up from the ball number
const zones = ['Fine Leg', 'Square Leg', 'Mid-Wicket', 'Long On', 'Long Off', 'Cover', 'Point', 'Third Man']

const point = (degrees, radius) => [
  160 + radius * Math.sin((degrees * Math.PI) / 180),
  160 - radius * Math.cos((degrees * Math.PI) / 180),
]

export default function WagonWheel({ balls, name }) {
  const shots = balls.filter((b) => b.batter === name && b.batter_runs > 0).slice(-12)

  return (
    <section className="panel">
      <h3>Wagon Wheel {name && `· ${name}`}</h3>
      <svg viewBox="0 0 320 320" role="img" aria-label="Wagon wheel">
        <circle cx="160" cy="160" r="152" fill="#1f6b43" stroke="#2bd99b" strokeWidth="3" />
        <circle cx="160" cy="160" r="90" fill="none" stroke="#ffffff55" />
        <rect x="149" y="122" width="22" height="76" fill="#c9a66b" />
        {zones.map((zone, i) => {
          const [x, y] = point(i * 45 + 22.5, 122)
          return <text key={zone} x={x} y={y} fill="#fff" fontSize="11" textAnchor="middle">{zone}</text>
        })}
        {shots.map((b, i) => {
          const runs = b.batter_runs
          const [x, y] = point((b.seq * 137) % 360, runs >= 4 ? 150 : 50 + runs * 18)
          const color = runs === 6 ? '#ffc233' : runs === 4 ? '#ff6b7f' : '#fff'
          return (
            <g key={b.seq} opacity={i === shots.length - 1 ? 1 : 0.45}>
              <line x1="160" y1="132" x2={x} y2={y} stroke={color} strokeWidth="2.5" />
              <circle cx={x} cy={y} r="4" fill={color} />
            </g>
          )
        })}
        {shots.length > 0 && (() => {
          const b = shots.at(-1)
          return (
            <g>
              <rect x="70" y="232" width="180" height="24" rx="5" fill="#0b1620dd" />
              <text x="160" y="248" fill="#fff" fontSize="11" textAnchor="middle">
                {b.batter} · {b.over_index}.{b.ball_in_over} · {b.batter_runs} run{b.batter_runs > 1 ? 's' : ''}
              </text>
            </g>
          )
        })()}
      </svg>
      <small>Shot directions are illustrative.</small>
    </section>
  )
}
