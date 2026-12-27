import { useEffect, useRef, useState } from 'react'

const teams = ['India', 'Australia']

// Turns a live feed message into an alert, if the fan has that kind switched on
function toAlert(m, prefs) {
  if (m.type === 'ball') {
    const score = `${teams[m.innings - 1]} ${m.score}/${m.wickets}`
    if (m.is_wicket) return prefs.wicket_notifications && `Wicket! ${m.player_out || m.batter} is out. ${score}`
    if (m.batter_runs === 6) return prefs.live_ticker_alerts && `Six by ${m.batter}. ${score}`
    if (m.batter_runs === 4) return prefs.live_ticker_alerts && `Four by ${m.batter}. ${score}`
  }
  if (!prefs.live_ticker_alerts) return false
  if (m.type === 'innings_summary') return `${teams[m.innings - 1]} innings is over`
  return m.type === 'match_reset' && 'A new match has started'
}

// Android only shows pop-ups sent through the service worker
async function popUp(body) {
  try {
    const worker = await navigator.serviceWorker?.getRegistration()
    if (worker) await worker.showNotification('Krikbuzz Live', { body })
    else new Notification('Krikbuzz Live', { body })
  } catch { /* this browser cannot show pop-ups */ }
}

export default function useAlerts(userId, prefs) {
  const [alerts, setAlerts] = useState([])
  const latest = useRef(prefs)
  latest.current = prefs
  const key = `alerts:${userId}`

  useEffect(() => {
    if (!userId) return setAlerts([])
    try { setAlerts(JSON.parse(localStorage.getItem(key)) || []) } catch { setAlerts([]) }

    let socket, timer, opened, closed = false
    function connect() {
      const scheme = location.protocol === 'https:' ? 'wss' : 'ws'
      socket = new WebSocket(`${scheme}://${location.host}/ws?matchId=demo&since=0`)
      socket.onopen = () => { opened = Date.now() }
      socket.onmessage = (event) => {
        // The first messages are earlier balls being caught up, not news
        if (Date.now() - opened < 1500 || !latest.current) return
        const m = JSON.parse(event.data)
        const text = toAlert(m, latest.current)
        if (!text) return
        setAlerts((all) => {
          const next = [{ id: `${Date.now()}-${m.seq ?? m.type}`, text, read: false }, ...all].slice(0, 20)
          localStorage.setItem(key, JSON.stringify(next))
          return next
        })
        if (latest.current.push_notifications && window.Notification?.permission === 'granted') {
          popUp(text)
        }
      }
      socket.onclose = () => { if (!closed) timer = setTimeout(connect, 3000) }
    }
    connect()
    return () => { closed = true; clearTimeout(timer); socket.close() }
  }, [userId])

  const markRead = () => setAlerts((all) => {
    const next = all.map((a) => ({ ...a, read: true }))
    if (userId) localStorage.setItem(key, JSON.stringify(next))
    return next
  })

  return { alerts, unread: alerts.filter((a) => !a.read).length, markRead }
}
