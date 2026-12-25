import { useEffect, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { Logo, ThemeToggle } from '../components'
import { useApp } from '../context'
import { getUpcoming } from '../api'

const filters = ['All', 'Live', 'Upcoming', 'Completed', 'IPL', 'T20I', 'Tests']

// Sample data: only upcoming fixtures come from the API
const completed = [
  { id: 1, name: 'GT vs RCB, IPL 2026', venue: 'Ahmedabad', type: 't20', score: 'GT 162/8, RCB 164/4', result: 'RCB won by 6 wickets' },
  { id: 2, name: 'AUS vs PAK, T20I Series', venue: 'Sydney', type: 't20i', score: 'AUS 192/5, PAK 174/9', result: 'AUS won by 18 runs' },
  { id: 3, name: 'NZ vs IND, ODI World Cup', venue: 'Kolkata', type: 'odi', score: 'NZ 284/7, IND 288/3', result: 'IND won by 7 wickets' },
]

const when = (gmt) =>
  new Date(gmt.endsWith('Z') ? gmt : `${gmt}Z`).toLocaleString('en-IN', {
    weekday: 'short', day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit',
  })

function matchesFilter(m, filter) {
  const type = (m.matchType || m.type || '').toLowerCase()
  if (filter === 'IPL') return /ipl|indian premier league/i.test(m.name)
  // The API labels international and domestic T20 games alike
  if (filter === 'T20I') return type.startsWith('t20')
  if (filter === 'Tests') return type === 'test'
  return true
}

function Team({ name, info }) {
  const team = info?.find((t) => t.name === name)
  return (
    <div className="team">
      {team?.img && <img src={team.img} alt="" />}
      <span>{team?.shortname || name}</span>
    </div>
  )
}

export default function Matches() {
  const { user, token, signOut } = useApp()
  const [upcoming, setUpcoming] = useState(null)
  const [error, setError] = useState('')
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('All')
  const [showAll, setShowAll] = useState(false)

  useEffect(() => {
    if (!token) return
    getUpcoming(token)
      .then(setUpcoming)
      .catch((e) => (e.status === 401 ? signOut() : setError(e.message)))
  }, [token])

  if (!user) return <Navigate to="/login" replace />

  const visible = (m) =>
    matchesFilter(m, filter) &&
    `${m.name} ${m.venue} ${m.teams?.join(' ') || ''}`.toLowerCase().includes(search.trim().toLowerCase())
  const show = (section) => !['Live', 'Upcoming', 'Completed'].includes(filter) || filter === section
  const fixtures = (upcoming || []).filter(visible)
  const results = completed.filter(visible)
  const live = { name: 'IND vs AUS, T20 International', venue: 'Wankhede Stadium, Mumbai', type: 't20i' }

  return (
    <>
      <header className="nav">
        <Logo />
        <nav><Link to="/">Home</Link><Link to="/matches" aria-current="page">Matches</Link></nav>
        <div className="actions">
          <ThemeToggle />
          <span>{user.name}</span>
          <button className="btn ghost" onClick={signOut}>Log out</button>
        </div>
      </header>

      <main className="wrap matches">
        <h1>Matches</h1>
        <p className="muted">Find live, upcoming and completed cricket fixtures.</p>
        <input className="search" type="search" value={search} onChange={(e) => setSearch(e.target.value)}
          placeholder="Search teams, tournaments, or venues…" aria-label="Search matches" />
        <div className="actions">
          {filters.map((f) => (
            <button key={f} className={f === filter ? 'btn' : 'btn ghost'} onClick={() => setFilter(f)}>{f}</button>
          ))}
        </div>

        {show('Live') && visible(live) && (
          <section className="featured">
            <p><b>● LIVE</b> Demo match (sample), Wankhede Stadium, Mumbai</p>
            <h2>🇮🇳 IND 186/4 <small>vs</small> AUS 🇦🇺</h2>
            <p>18.2 overs. AUS total 197, IND need 12 runs off 10 balls.</p>
            <Link className="btn" to="/match/demo">View Match Center →</Link>
          </section>
        )}

        {show('Upcoming') && (
          <section>
            <div className="row">
              <h3>Upcoming Fixtures</h3>
              {fixtures.length > 6 && (
                <button className="link" onClick={() => setShowAll(!showAll)}>
                  {showAll ? 'Show less' : `See all (${fixtures.length})`}
                </button>
              )}
            </div>
            {error && <p className="error" role="alert">{error}</p>}
            {!error && !upcoming && <p className="muted">Loading fixtures…</p>}
            {upcoming && !fixtures.length && <p className="muted">No upcoming matches found. Try another search or filter.</p>}
            <div className="grid">
              {fixtures.slice(0, showAll ? undefined : 6).map((m) => (
                <article key={m.id}>
                  <p className="muted">{m.name}</p>
                  <div className="row">
                    <Team name={m.teams?.[0] || 'TBC'} info={m.teamInfo} />
                    <small>vs</small>
                    <Team name={m.teams?.[1] || 'TBC'} info={m.teamInfo} />
                  </div>
                  <hr />
                  <b>{when(m.dateTimeGMT)}</b>
                  <p>{m.venue}</p>
                </article>
              ))}
            </div>
          </section>
        )}

        {show('Completed') && results.length > 0 && (
          <section>
            <h3>Recently Completed (sample)</h3>
            <div className="grid">
              {results.map((m) => (
                <article key={m.id}>
                  <p>{m.name}, {m.venue}</p>
                  <h3>{m.score}</h3>
                  <b className="win">{m.result}</b>
                </article>
              ))}
            </div>
          </section>
        )}
      </main>
    </>
  )
}
