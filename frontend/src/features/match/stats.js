const sum = (list, fn) => list.reduce((total, item) => total + fn(item), 0)
const extra = (b, key) => b.extras_detail?.[key] || 0
export const overs = (legal) => `${Math.floor(legal / 6)}.${legal % 6}`

export function batter(balls, name) {
  const faced = balls.filter((b) => b.batter === name && !extra(b, 'wides'))
  const runs = sum(faced, (b) => b.batter_runs)
  return {
    name, runs, balls: faced.length,
    fours: faced.filter((b) => b.batter_runs === 4).length,
    sixes: faced.filter((b) => b.batter_runs === 6).length,
    sr: faced.length ? ((runs * 100) / faced.length).toFixed(1) : '0.0',
    out: balls.some((b) => b.player_out === name),
  }
}

export function bowler(balls, name) {
  const bowled = balls.filter((b) => b.bowler === name)
  const legal = bowled.filter((b) => b.is_legal).length
  const runs = sum(bowled, (b) => b.total_runs - extra(b, 'byes') - extra(b, 'legbyes') - extra(b, 'penalty'))
  const wickets = bowled.filter((b) => b.is_wicket &&
    !['run out', 'retired hurt', 'retired out', 'obstructing the field'].includes(b.dismissal_type)).length
  const byOver = Object.groupBy ? Object.values(Object.groupBy(bowled, (b) => b.over_index)) : []
  const maidens = byOver.filter((o) => o.filter((b) => b.is_legal).length === 6 &&
    o.every((b) => !b.batter_runs && !extra(b, 'wides') && !extra(b, 'noballs'))).length
  return {
    name, figures: `${overs(legal)}-${maidens}-${runs}-${wickets}`,
    economy: legal ? ((runs * 6) / legal).toFixed(1) : '0.0',
  }
}

export function label(b) {
  if (b.is_wicket) return 'W'
  if (b.extra_type?.includes('wides')) return `${b.total_runs}wd`
  if (b.extra_type?.includes('noballs')) return `${b.total_runs}nb`
  return String(b.total_runs)
}

export function partnership(balls) {
  const since = balls.slice(balls.findLastIndex((b) => b.is_wicket) + 1)
  return { runs: sum(since, (b) => b.total_runs), balls: since.filter((b) => !extra(b, 'wides')).length }
}
