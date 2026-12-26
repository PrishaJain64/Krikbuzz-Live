import { useEffect } from 'react'

// Touch already swipes; this adds mouse wheel and drag for desktop
export default function useSideScroll(ref, ready) {
  useEffect(() => {
    const el = ref.current
    if (!el) return
    let start = null, moved = false
    const wheel = (e) => {
      if (el.scrollWidth <= el.clientWidth || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return
      e.preventDefault()
      el.scrollLeft += e.deltaY
    }
    const down = (e) => { moved = false; if (e.pointerType === 'mouse') start = e.clientX + el.scrollLeft }
    const move = (e) => {
      if (start === null) return
      if (Math.abs(start - e.clientX - el.scrollLeft) > 4) moved = true
      if (moved) el.scrollLeft = start - e.clientX
    }
    const up = () => { start = null }
    const click = (e) => { if (moved) { e.preventDefault(); e.stopPropagation() } }
    const drag = (e) => e.preventDefault()
    el.addEventListener('wheel', wheel, { passive: false })
    el.addEventListener('pointerdown', down)
    el.addEventListener('click', click, true)
    el.addEventListener('dragstart', drag)
    window.addEventListener('pointermove', move)
    window.addEventListener('pointerup', up)
    return () => {
      el.removeEventListener('wheel', wheel)
      el.removeEventListener('pointerdown', down)
      el.removeEventListener('click', click, true)
      el.removeEventListener('dragstart', drag)
      window.removeEventListener('pointermove', move)
      window.removeEventListener('pointerup', up)
    }
  }, [ref, ready])
}
