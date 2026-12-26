import { Link } from 'react-router-dom'
import { useApp } from '../../context/AppContext'
import { Logo } from '../ui/Logo'
import { ThemeToggle } from '../ui/ThemeToggle'
import UserAvatar from '../ui/UserAvatar'
import NotificationMenu from './NotificationMenu'

export default function Navbar() {
  const { user } = useApp()
  return (
    <header className="nav">
      <Logo />
      <div className="actions">
        <ThemeToggle />
        <NotificationMenu />
        <Link className="profile-link" to={user ? '/profile' : '/login'} aria-label={user ? 'Your profile' : 'Log in'}>
          <UserAvatar url={user?.avatar_url} />
        </Link>
      </div>
    </header>
  )
}
