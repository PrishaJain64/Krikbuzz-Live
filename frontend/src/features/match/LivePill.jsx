import useMatchFeed from './useMatchFeed'
import { liveState } from './LiveScore'
import { overs } from './stats'

export default function LivePill() {
  const s = liveState(useMatchFeed('demo').balls)
  return (
    <p className="pill"><b>● LIVE</b> {s ? `${s.team} ${s.last.score}/${s.last.wickets} (${overs(s.last.legal_balls)}) vs ${s.other}` : 'IND vs AUS'}</p>
  )
}
