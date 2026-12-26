import { NavLink } from 'react-router-dom'
import { Icon } from '../ui/art'

const items = [['/', 'Home', 'home'], ['/matches', 'Matches', 'calendar'], ['/profile', 'Profile', 'user']]

export default function BottomNav() {
  return (
    <nav className="bottom-nav" aria-label="Main">
      {items.map(([to, name, icon]) => (
        // A live match belongs to the Matches tab
        <NavLink key={to} to={to} end={to === '/'}><Icon name={icon} />{name}</NavLink>
      ))}
    </nav>
  )
}
