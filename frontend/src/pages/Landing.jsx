import { useLayoutEffect } from 'react'
import { Link } from 'react-router-dom'
import { Logo, ThemeToggle } from '../components'
import { useApp } from '../context'
import LiveScore from '../LiveScore'

// Alt text for the card images in public/features
const features = [
  'Ball-by-Ball Live Updates: ultra-low latency, sub-second commentary',
  'Predict the Next Over',
  'Compete on Leaderboards',
  'Chat with Cricket Fans: live fan room reactions',
  'AI-Powered Match Insights',
]
const steps = [
  ['Watch', 'Live HD multi-angle player feeds'], ['Predict', 'Guess the outcome ball-by-ball'],
  ['Compete', 'Climb global & local leaderboards'], ['Interact', 'Join live fan audio & chat arenas'],
]
const columns = {
  Platform: ['Dashboard', 'Live Streams', 'Get Stories'], Matches: ['Match Live', 'Live Over'],
  Company: ['About', 'Blog', 'Careers'], Legal: ['Legal Policy', 'Privacy Policy'],
}

// Fade sections in as they are scrolled into view
function useReveal() {
  useLayoutEffect(() => {
    if (!window.IntersectionObserver) return
    const items = document.querySelectorAll('.landing :is(.eyebrow, section h2, .features img, .steps li, footer>div)')
    const observer = new IntersectionObserver((entries) => {
      entries.filter((e) => e.isIntersecting).forEach((e, i) => {
        e.target.style.transitionDelay = `${i * 90}ms`
        e.target.classList.add('in')
        observer.unobserve(e.target)
      })
    }, { threshold: 0.15 })
    items.forEach((el) => { el.classList.add('reveal'); observer.observe(el) })
    return () => observer.disconnect()
  }, [])
}

export default function Landing() {
  useReveal()
  const { user, signOut, theme } = useApp()
  return (
    <div className="landing">
      <header className="nav">
        <Logo />
        <nav>
          <a href="#top" aria-current="page">Home</a><Link to="/matches">Matches</Link>
          <Link to="/match/demo/predictions">Predictions</Link><Link to="/match/demo/leaderboard">Leaderboard</Link>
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
            {features.map((alt, i) => <img key={alt} src={`/features/${i + 1}-${theme}.${i === 0 && theme === 'light' ? 'svg' : 'png'}`} alt={alt} />)}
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
