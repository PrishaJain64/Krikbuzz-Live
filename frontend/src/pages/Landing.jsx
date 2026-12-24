import { Link } from 'react-router-dom'
import { Logo, ThemeToggle } from '../components'
import { useApp } from '../context'

const features = [
  ['Ball-by-Ball Live Updates', 'Low-latency commentary for every delivery.'],
  ['Predict the Next Over', 'Call the dots, boundaries and wickets.'],
  ['Compete on Leaderboards', 'Earn XP and climb past other fans.'],
  ['Chat with Cricket Fans', 'React together in live fan rooms.'],
  ['AI-Powered Match Insights', 'Ask how the chase is likely to go.'],
]
const steps = [
  ['Watch', 'Follow the live match.'], ['Predict', 'Guess the outcome ball by ball.'],
  ['Compete', 'Climb the leaderboards.'], ['Interact', 'Join fan chat arenas.'],
]

export default function Landing() {
  const { user, signOut } = useApp()
  // Match centre is not built yet, so these lead to sign-up or the score card
  const watch = user ? '#live' : '/signup'
  const Cta = ({ children }) =>
    user ? <a className="btn" href={watch}>{children}</a> : <Link className="btn" to={watch}>{children}</Link>

  return (
    <>
      <header className="nav">
        <Logo />
        <nav><a href="#top">Home</a><Link to={user ? "/matches" : "/login"}>Matches</Link><a href="#live">Live Center</a><a href="#features">Features</a><a href="#how">How it works</a></nav>
        <div className="actions">
          <ThemeToggle />
          {user ? (
            <><span>Hi, {user.name}</span><button className="btn ghost" onClick={signOut}>Log out</button></>
          ) : (
            <><Link className="btn ghost" to="/login">Login</Link><Link className="btn" to="/signup">Sign Up</Link></>
          )}
        </div>
      </header>

      <div className="hero" id="top">
        <p className="pill">● The future of cricket broadcasting</p>
        <h1>EVERY BALL.<br />EVERY MOMENT. LIVE.</h1>
        <p>Ball-by-ball updates, over predictions, AI match insights and live fan arenas.</p>
        <div className="actions"><Cta>▶ Watch Live</Cta><a className="btn ghost" href="#features">Explore</a></div>
      </div>

      <main className="wrap">
        <section className="score" id="live">
          <p><b className="live">● LIVE</b> T20 International, Wankhede Stadium, Mumbai (sample)</p>
          <div className="row">
            <h3>🇮🇳 IND 186/4 <small>(18.2 ov)</small></h3>
            <h3>AUS 🇦🇺</h3>
          </div>
          <div className="row">
            <p>CRR 10.14<br />Kohli 68* (43), Hardik 18* (9)</p>
            <p>Target 198<br />Need 12 in 10 balls</p>
          </div>
          <div className="balls">{['1', '4', 'W', '6', '2', '1'].map((b, i) => <i key={i} data-b={b}>{b}</i>)}</div>
        </section>

        <section id="features">
          <h2>Everything You Need to Follow the Game</h2>
          <div className="grid">{features.map(([t, d]) => <article key={t}><h3>{t}</h3><p>{d}</p></article>)}</div>
        </section>

        <section id="how">
          <h2>4 Steps to Cricket Glory</h2>
          <ol className="grid">{steps.map(([t, d], i) => <li key={t}><b>0{i + 1}</b><h3>{t}</h3><p>{d}</p></li>)}</ol>
        </section>
      </main>
      <footer><Logo /><p>© 2026 Krikbuzz Live</p></footer>
    </>
  )
}
