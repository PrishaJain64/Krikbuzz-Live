import { Link, useNavigate } from 'react-router-dom'
import ProfileEditor from './ProfileEditor'

export default function WelcomePage() {
  const navigate = useNavigate()
  return (
    <main className="wrap profile">
      <h1>Set up your profile</h1>
      <p className="muted">This is how other fans will see you.</p>
      <div className="panel"><ProfileEditor submitLabel="Save and continue" onDone={() => navigate('/matches')} /></div>
      <p className="center"><Link to="/matches">Skip for now</Link></p>
    </main>
  )
}
