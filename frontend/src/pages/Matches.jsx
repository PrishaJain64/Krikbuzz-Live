import { useEffect, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { Logo, ThemeToggle } from '../components'
import { useApp } from '../context'
import { getCurrent, getUpcoming } from '../api'
import LiveScore from '../LiveScore'

const filters = ['All', 'Live', 'Upcoming', 'Completed', 'IPL', 'T20I', 'Tests']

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
  const [current, setCurrent] = useState([])
  const [liveError, setLiveError] = useState('')
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState('All')
  const [showAll, setShowAll] = useState(false)

  useEffect(() => {
    if (!token) return
    getUpcoming(token)
      .then(setUpcoming)
      .catch((e) => (e.status === 401 ? signOut() : setError(e.message)))
  }, [token])

  useEffect(() => {
    if (!token) return
    const load = () => getCurrent(token)
      .then((data) => { setCurrent(data); setLiveError('') })
      .catch((e) => setLiveError(e.message))
    load()
    const timer = setInterval(load, 60000)
    return () => clearInterval(timer)
  }, [token])

  if (!user) return <Navigate to="/login" replace />

  const visible = (m) =>
    matchesFilter(m, filter) &&
    `${m.name} ${m.venue} ${m.teams?.join(' ') || ''}`.toLowerCase().includes(search.trim().toLowerCase())
  const show = (section) => !['Live', 'Upcoming', 'Completed'].includes(filter) || filter === section
  const fixtures = (upcoming || []).filter(visible)
  const liveNow = current.filter((m) => m.matchStarted && !m.matchEnded && visible(m))
  const results = current.filter((m) => m.matchEnded && visible(m))
  const card = (m) => (
    <article key={m.id}>
      <p className="muted">{m.name}</p>
      <div className="duel">
        <Team name={m.teams?.[0] || 'TBC'} info={m.teamInfo} />
        <small>vs</small>
        <Team name={m.teams?.[1] || 'TBC'} info={m.teamInfo} />
      </div>
      {m.score?.map((x) => <p key={x.inning}><small>{x.inning}</small><br /><b>{x.r}/{x.w}</b> ({x.o})</p>)}
      <b className="win">{m.status}</b>
    </article>
  )
  const demo = { name: 'India vs Australia T20', venue: 'Gros Islet', type: 't20i' }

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
        <div className="actions filters">
          {filters.map((f) => (
            <button key={f} className={f === filter ? 'btn' : 'btn ghost'} onClick={() => setFilter(f)}>{f}</button>
          ))}
        </div>

        {show('Live') && (
          <section>
            <h3>Live Now</h3>
            {visible(demo) && <LiveScore />}
            {liveError && <p className="error" role="alert">{liveError}</p>}
            <div className="grid">{liveNow.map(card)}</div>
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
                  <div className="duel">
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
            <h3>Recently Completed</h3>
            <div className="grid">{results.map(card)}</div>
          </section>
        )}
      </main>
    </>
  )
}
