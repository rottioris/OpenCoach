import { useRef, useState, useEffect } from 'react'
import body from './lib/body-paths.js'
import { angle, ensure, uuid, between } from './lib/plan.js'
import { Select, NumberBox } from './Editor.jsx'
const regions = {
  Codo: ['biceps', 'forearm', 'triceps'],
  Hombro: ['deltoids'],
  Rodilla: ['knees'],
  Tobillo: ['ankles', 'feet'],
  Cadera: ['hip-flexors'],
  Torso: ['abs', 'chest', 'obliques'],
}
export default function Measures({ state: s, save, run }) {
  const video = useRef(),
    canvas = useRef(),
    stream = useRef()
  const [m, set] = useState({
    region: 'Codo',
    side: 'Derecho',
    method: 'Manual',
    unit: '°',
    date: new Date().toISOString().slice(0, 10),
    value: null,
    pain: null,
    conditions: '',
  })
  const [points, mark] = useState([]),
    [ready, show] = useState(false),
    [visible, confirm] = useState(false)
  const patch = (x) => set({ ...m, ...x })
  function stop() {
    stream.current?.getTracks().forEach((t) => t.stop())
  }
  useEffect(() => () => stop(), [])
  function clear() {
    stop()
    show(false)
    mark([])
    confirm(false)
    if (canvas.current) canvas.current.width = 1
    patch({ method: 'Manual', value: null })
  }
  const map = body.male.front
  const matches = s.measure
    .filter((x) => ['region', 'side', 'method', 'unit', 'conditions'].every((k) => x[k] === m[k]))
    .sort((a, b) => a.date.localeCompare(b.date))
  return (
    <>
      <h1>Evaluación voluntaria</h1>
      <article>
        <div className="grid">
          <svg
            role="img"
            aria-label={'Mapa corporal · ' + m.region}
            viewBox={map.vb}
            style={{ height: 240, margin: 'auto' }}
          >
            {Object.entries(map.p).map(([key, paths]) => (
              <path
                key={key}
                d={paths.join(' ')}
                fill={regions[m.region].includes(key) ? '#de632a' : '#579687'}
              />
            ))}
          </svg>
          <div>
            <Select
              label="Zona"
              value={m.region}
              items={Object.keys(regions)}
              set={(region) => {
                clear()
                set({ ...m, region, value: null, method: 'Manual' })
              }}
            />
            <Select
              label="Lado"
              value={m.side}
              items={['Derecho', 'Izquierdo', 'Centro']}
              set={(side) => patch({ side })}
            />
            <label>
              Fecha
              <input type="date" value={m.date} onChange={(e) => patch({ date: e.target.value })} />
            </label>
          </div>
        </div>
        <p>Omite pruebas inseguras. El mapa solo indica la región seleccionada.</p>
        {m.region === 'Codo' && (
          <details
            onToggle={(e) => {
              if (!e.currentTarget.open) clear()
            }}
          >
            <summary>Cámara experimental · Ángulo interior del codo</summary>
            <p>
              De perfil, coloca el brazo del lado indicado paralelo al plano de imagen. Incluye hombro,
              codo y muñeca sin obstáculos. El ángulo interior 2D se acerca a 180° con el brazo recto. No
              equivale a una evaluación clínica.
            </p>
            <button
              onClick={() =>
                run(async () => {
                  clear()
                  const live = await navigator.mediaDevices.getUserMedia({ video: true, audio: false })
                  if (!video.current?.closest('details')?.open) {
                    live.getTracks().forEach((t) => t.stop())
                    return
                  }
                  stream.current = live
                  video.current.srcObject = live
                  await video.current.play()
                })
              }
            >
              Activar cámara local
            </button>
            <video ref={video} muted playsInline hidden={ready} />
            <button
              onClick={() =>
                run(() => {
                  const v = video.current,
                    c = canvas.current
                  ensure(v.videoWidth && stream.current.active, 'Activa la cámara.')
                  c.width = v.videoWidth
                  c.height = v.videoHeight
                  c.getContext('2d').drawImage(v, 0, 0)
                  stop()
                  show(true)
                })
              }
            >
              Congelar y apagar cámara
            </button>
            <button onClick={clear}>Cerrar cámara</button>
            {ready && (
              <label>
                <input
                  type="checkbox"
                  checked={visible}
                  onChange={(e) => {
                    if (!e.target.checked) clear()
                    else confirm(true)
                  }}
                />{' '}
                Veo las tres referencias de perfil, sin oclusión y con buena luz.
              </label>
            )}
            {ready && <p>Toca en orden hombro, codo y muñeca. Puntos {points.length}/3.</p>}
            <canvas
              ref={canvas}
              hidden={!ready}
              onClick={(e) => {
                const c = e.target,
                  b = c.getBoundingClientRect(),
                  x = ((e.clientX - b.left) * c.width) / b.width,
                  y = ((e.clientY - b.top) * c.height) / b.height
                run(() => {
                  ensure(visible && points.length < 3, 'Confirma visibilidad o repite la toma.')
                  const next = [...points, [x, y]],
                    g = c.getContext('2d')
                  g.fillStyle = 'orange'
                  g.fillRect(x - 5, y - 5, 10, 10)
                  mark(next)
                  if (next.length === 3)
                    patch({ value: Math.round(angle(next, visible)), unit: '°', method: 'Codo 2D' })
                })
              }}
            />
          </details>
        )}
        <div className="grid">
          <NumberBox
            label={'Movilidad · ' + m.method}
            value={m.value}
            set={(value) => patch({ value, method: 'Manual' })}
          />
          <Select
            label="Unidad"
            value={m.unit}
            items={['°', 'cm']}
            set={(unit) => patch({ unit, method: 'Manual', value: null })}
          />
          <NumberBox label="Molestia (0–10)" value={m.pain} max={10} set={(pain) => patch({ pain })} />
          <label>
            Condiciones
            <input value={m.conditions} onChange={(e) => patch({ conditions: e.target.value })} />
          </label>
        </div>
        <button
          className="primary"
          onClick={() =>
            run(async () => {
              ensure(m.date && between(m.value, 0, 360) && (m.pain === null || between(m.pain, 0, 10)))
              await save({ measure: [...s.measure, { ...m, id: uuid() }] })
              clear()
            })
          }
        >
          Guardar medición
        </button>
      </article>
      <h2>Mediciones comparables</h2>
      {!matches.length && <p>Sin datos con las mismas condiciones, lado, método y unidad.</p>}
      {matches.map((x) => (
        <p key={x.id}>
          {x.date} · {x.value} {x.unit} · Molestia {x.pain ?? '—'}
        </p>
      ))}
      {matches.length > 1 && (
        <p>
          Cambio entre primera y última · {matches.at(-1).value - matches[0].value} {m.unit}
        </p>
      )}
    </>
  )
}
