import { Link } from 'react-router-dom'
import { Logo, ThemeToggle } from '../components'
import { useApp } from '../context'
import LiveScore from '../LiveScore'

const chips = (list) => <div className="balls">{list.map((x) => <i key={x} data-b={x}>{x}</i>)}</div>
const features = [
  ['((•))', 'Ball-by-Ball Live Updates', 'Ultra-low latency sub-second commentary', <div className="radar">🏏</div>],
  ['↗', 'Predict the Next Over', '', <div className="mini"><small>Over Predictor</small>{chips(['1', '2', '4', '6', 'W', 'Dot'])}</div>],
  ['🏅', 'Compete on Leaderboards', '', <div className="mini">1 Fan — 198 XP<br />2 Junior — 39 XP<br />3 Bavior — 30 XP 🏆</div>],
  ['💬', 'Chat with Cricket Fans', 'Live fan room reactions', <div className="mini">Who wins from here? 😄😂<br />👍 57 👎 23</div>],
  ['✨', 'AI-Powered Match Insights', 'Ask anything about the match', <div className="mini">What is India’s win probability if Bumrah bowls the 19th? <b>AI: 79.4%</b></div>],
]
const steps = [
  ['Watch', 'Live HD multi-angle player feeds'], ['Predict', 'Guess the outcome ball-by-ball'],
  ['Compete', 'Climb global & local leaderboards'], ['Interact', 'Join live fan audio & chat arenas'],
]
const columns = {
  Platform: ['Dashboard', 'Live Streams', 'Get Stories'], Matches: ['Match Live', 'Live Over'],
  Company: ['About', 'Blog', 'Careers'], Legal: ['Legal Policy', 'Privacy Policy'],
}

export default function Landing() {
  const { user, signOut } = useApp()
  return (
    <div className="landing">
      <header className="nav">
        <Logo />
        <nav>
          <a href="#top" aria-current="page">Home</a><Link to="/matches">Matches</Link>
          <a href="#features">Predictions</a><a href="#features">Leaderboard</a>
          <a href="#live">Live Center</a><a href="#how">News</a>
        </nav>
        <div className="actions">
          <ThemeToggle />
          {user ? <button className="btn ghost" onClick={signOut}>Log out</button>
            : <><Link className="btn ghost" to="/login">Login</Link><Link className="btn" to="/signup">Sign Up</Link></>}
        </div>
      </header>

      <div className="hero" id="top">
        <p className="pill"><b>●</b> THE FUTURE OF CRICKET BROADCASTING</p>
        <h1>EVERY BALL.<br />EVERY MOMENT. LIVE.</h1>
        <p>Experience ultra-low-latency ball-by-ball telemetry, real-time over predictions, AI match insights, and live fan arenas.</p>
        <div className="actions"><Link className="btn" to="/matches">▶ Watch Live</Link><Link className="btn ghost" to="/matches">Explore Matches</Link></div>
      </div>

      <main className="wrap">
        <LiveScore />
        <section id="features">
          <p className="eyebrow">ENGINEERED FOR THE ULTIMATE FAN EXPERIENCE</p>
          <h2>Everything You Need to Follow the Game</h2>
          <div className="features">
            {features.map(([icon, title, text, art]) => (
              <article key={title}><span className="icon">{icon}</span><h3>{title}</h3><p>{text}</p>{art}</article>
            ))}
          </div>
        </section>
        <section id="how">
          <p className="eyebrow">HOW IT WORKS</p>
          <h2>4 Steps to Cricket Glory</h2>
          <ol className="steps">{steps.map(([t, d], i) => <li key={t}><span className="icon">0{i + 1}.</span><h3>{t}</h3><p>{d}</p></li>)}</ol>
        </section>
      </main>

      <footer>
        <div><Logo /><small>Copyright © 2026 Krikbuzz Live</small></div>
        {Object.entries(columns).map(([h, items]) => <div key={h}><b>{h}</b>{items.map((x) => <small key={x}>{x}</small>)}</div>)}
        <div><b>Stay Updated</b><input className="search" placeholder="Email newsletter" aria-label="Email newsletter" /><span>𝕏 ◎ ▶ 👾</span></div>
      </footer>
    </div>
  )
}
