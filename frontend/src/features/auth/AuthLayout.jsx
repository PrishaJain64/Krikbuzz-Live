import LivePill from '../match/LivePill'

export default function AuthLayout({ headline, blurb, title, intro, children }) {
  return (
    <main className="auth">
      <div className="card">
        <aside>
          <LivePill />
          <div><h2>{headline}</h2><p>{blurb}</p></div>
        </aside>
        <section>
          <h1>{title}</h1>
          <p className="muted">{intro}</p>
          {children}
        </section>
      </div>
    </main>
  )
}
