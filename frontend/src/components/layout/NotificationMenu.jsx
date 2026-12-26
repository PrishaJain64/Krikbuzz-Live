import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useApp } from '../../context/AppContext'
import { getNotifications, saveNotifications } from '../../api'
import { Icon } from '../ui/art'

const options = [['push_notifications', 'Push notifications'], ['live_ticker_alerts', 'Live ticker alerts'],
  ['wicket_notifications', 'Wicket alerts']]

export default function NotificationMenu() {
  const { token } = useApp()
  const { pathname } = useLocation()
  const [open, setOpen] = useState(false)
  const [prefs, setPrefs] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => setOpen(false), [pathname])
  useEffect(() => {
    setPrefs(null); setError('')
    if (open && token) getNotifications(token).then(setPrefs).catch((e) => setError(e.message))
  }, [open, token])

  const change = (key, value) => saveNotifications(token, { [key]: value })
    .then((p) => { setPrefs(p); setError('') })
    .catch((e) => setError(e.message))

  return (
    <div className="notify">
      <button type="button" className="round" aria-label="Notifications" aria-expanded={open} onClick={() => setOpen(!open)}>
        <Icon name="bell" />
      </button>
      {open && (
        <div className="popover">
          <b>Notification settings</b>
          {!token && <Link to="/login">Log in to manage alerts</Link>}
          {token && !prefs && !error && <span>Loading…</span>}
          {prefs && options.map(([key, name]) => (
            <label key={key}>{name}<input type="checkbox" checked={prefs[key]} onChange={(e) => change(key, e.target.checked)} /></label>
          ))}
          {error && <p className="error" role="alert">{error}</p>}
        </div>
      )}
    </div>
  )
}
