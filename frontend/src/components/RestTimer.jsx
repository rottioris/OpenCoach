// Adaptado de openGym RestTimer. Tiempo absoluto para poder cerrar entre series.
import { useEffect, useState } from 'react'
const clock = (sec) => Math.floor(sec / 60) + ':' + String(sec % 60).padStart(2, '0')
export default function RestTimer({ until, save }) {
  const [now, tick] = useState(Date.now)
  useEffect(() => {
    const id = setInterval(() => tick(Date.now()), 500)
    return () => clearInterval(id)
  }, [])
  const left = Math.max(0, Math.ceil((until - now) / 1000))
  if (!left) return null
  const pct = Math.max(0, Math.min(100, (left / 300) * 100))
  return (
    <section id="timer">
      <div className="bar" aria-hidden="true">
        <i style={{ transform: 'scaleX(' + pct / 100 + ')' }} />
      </div>
      <div className="row">
        <strong aria-live="off">Descanso · {clock(left)}</strong>
        <button onClick={() => save(until + 15000)}>+15 s</button>
        <button onClick={() => save(0)}>Saltar</button>
      </div>
    </section>
  )
}
