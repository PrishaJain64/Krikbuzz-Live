import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { useApp } from '../../context/AppContext'
import { getNotifications, saveNotifications } from '../../api'
import { Icon } from '../ui/art'
import useAlerts from './useAlerts'

const options = [['push_notifications', 'Push notifications'], ['live_ticker_alerts', 'Live ticker alerts'],
  ['wicket_notifications', 'Wicket alerts']]

export default function NotificationMenu() {
  const { token, user } = useApp()
  const { pathname } = useLocation()
  const [open, setOpen] = useState(false)
  const [prefs, setPrefs] = useState(null)
  const [error, setError] = useState('')

  const { alerts, unread, markRead } = useAlerts(user?.id, prefs)

  useEffect(() => setOpen(false), [pathname])
  useEffect(() => {
    setPrefs(null); setError('')
    if (token) getNotifications(token).then(setPrefs).catch((e) => setError(e.message))
  }, [token])

  function change(key, value) {
    // Browsers only allow asking for permission straight from a click
    if (key === 'push_notifications' && value) {
      if (!window.Notification) return setError('This browser does not support pop-up notifications.')
      Notification.requestPermission().then((p) => p !== 'granted' && setError('Pop-ups are blocked in your browser settings.'))
    }
    saveNotifications(token, { [key]: value }).then(setPrefs).catch((e) => setError(e.message))
  }

  function toggle() {
    if (open) markRead()
    // Pop-ups are on by default, but each new web address must still be allowed by the browser.
    // Ask here, as browsers only permit this straight from a click.
    else if (prefs?.push_notifications && window.Notification?.permission === 'default') {
      Notification.requestPermission().then((p) => p !== 'granted' && setError('Pop-ups are blocked in your browser settings.'))
    }
    setOpen(!open)
  }

  return (
    <div className="notify">
      <button type="button" className="round" aria-label={`Notifications, ${unread} unread`} aria-expanded={open} onClick={toggle}>
        <Icon name="bell" />
      </button>
      {unread > 0 && (
        <span aria-hidden="true" style={{ position: 'absolute', top: -4, right: -4, minWidth: 18, borderRadius: 9, background: '#e5484d', color: '#fff', fontSize: 11, textAlign: 'center', pointerEvents: 'none' }}>{unread}</span>
      )}
      {open && (
        <div className="popover" style={{ maxHeight: '70dvh', overflowY: 'auto' }}>
          <b>Notifications</b>
          {token && !alerts.length && <span>No alerts yet.</span>}
          {alerts.map((a) => <div key={a.id} style={{ fontSize: 13, fontWeight: a.read ? 400 : 700 }}>{a.text}</div>)}
          <b>Settings</b>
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
