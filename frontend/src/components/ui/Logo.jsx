import { Link } from 'react-router-dom'
import { useApp } from '../../context/AppContext'

export function Logo() {
  const { theme } = useApp()
  return <Link to="/"><img className="logo" src={`/logo-${theme}.png`} alt="Krikbuzz Live" /></Link>
}
