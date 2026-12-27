import { useEffect, useState } from 'react'

export default function useMatchFeed(matchId) {
  const [balls, setBalls] = useState([])
  const [status, setStatus] = useState('Connecting…')
  const [chats, setChats] = useState([])
  const [lines, setLines] = useState({})
  const [summaries, setSummaries] = useState([])

  useEffect(() => {
    let socket, timer, closed = false, lastSeq = 0
    // Show the last saved scorecard until the server sends fresh balls
    const key = `balls:${matchId}`
    let saved = []
    try { saved = JSON.parse(localStorage.getItem(key)) || [] } catch { /* nothing saved */ }
    let stale = saved.length > 0
    setBalls(saved)
    setChats([])
    setLines({})
    setSummaries([])

    async function fillGap(since) {
      try {
        const res = await fetch(`/api/matches/${matchId}/balls?since=${since}`)
        const { balls: missed = [] } = await res.json()
        if (!closed) setBalls((all) => {
          const bySeq = new Map(all.map((b) => [b.seq, b]))
          missed.filter((b) => b.game_no === all[0]?.game_no).forEach((b) => bySeq.set(b.seq, b))
          return [...bySeq.values()].sort((a, b) => a.seq - b.seq)
        })
      } catch { /* the next reconnect catches up */ }
    }

    function connect() {
      const scheme = location.protocol === 'https:' ? 'wss' : 'ws'
      socket = new WebSocket(`${scheme}://${location.host}/ws?matchId=${matchId}&since=${lastSeq}`)
      socket.onopen = () => setStatus('Connected')
      socket.onmessage = (event) => {
        const message = JSON.parse(event.data)
        if (message.type === 'match_reset') {
          lastSeq = 0
          setBalls([])
          setSummaries([])
        } else if (message.type === 'innings_summary') {
          setSummaries((all) => [...all.filter((s) => s.innings !== message.innings), message])
        } else if (message.type === 'commentary') {
          setLines((all) => ({ ...all, [message.seq]: message.text }))
        } else if (message.type === 'chat') {
          setChats((all) => [...all, message].slice(-100))
        } else if (message.type === 'ball' && message.seq > lastSeq) {
          // A jump in seq means a live message was lost: fetch what is missing
          if (lastSeq && message.seq > lastSeq + 1) fillGap(lastSeq)
          lastSeq = message.seq
          // A ball from a new replay replaces the old one, even if the reset was missed
          const replace = stale
          stale = false
          setBalls((all) => {
            const next = replace || (all[0] && all[0].game_no !== message.game_no) ? [message] : [...all, message]
            try { localStorage.setItem(key, JSON.stringify(next)) } catch { /* storage full */ }
            return next
          })
        }
      }
      socket.onclose = (event) => {
        if (closed) return
        // 1008: the server does not know this match
        if (event.code === 1008) return setStatus('Match not available')
        setStatus('Reconnecting…')
        timer = setTimeout(connect, 2000)
      }
    }

    connect()
    return () => { closed = true; clearTimeout(timer); socket.close() }
  }, [matchId])

  return { balls, status, chats, summaries, lines }
}
