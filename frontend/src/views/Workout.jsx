import { useState } from 'react'
import { vigente } from '../lib/exchange.js'
import Media from '../components/Media.jsx'
import RestTimer from '../components/RestTimer.jsx'
import { record, correct, catalog } from '../lib/plan.js'
import { NumberBox } from '../Editor.jsx'
export default function Workout({ session: s, save, run, finish }) {
  const expired = s.plan.recipient && !vigente(s.plan.expires)
  const entry = s.entries[s.idx],
    target = entry?.target
  const [v, set] = useState({}),
    n = s.events.length
  const [edit, amend] = useState(null)
  const last = s.events.at(-1)
  const update = (patch) => run(() => save({ session: { ...s, ...patch } }))
  const submit = (skip) =>
    run(async () => {
      const next = record(
        s,
        {
          ...v,
          value: v.value === undefined ? target.dose : v.value,
          kg: v.kg === undefined ? target.kg : v.kg,
          skip,
        },
        n,
      )
      await save({ session: next })
      set({})
    })
  return (
    <>
      <div className="row">
        <b>
          {n} {n === 1 ? 'serie registrada' : 'series registradas'}
        </b>
        <span className="badge">{s.paused ? 'Pausa' : entry ? 'En curso' : 'Completada'}</span>
      </div>
      <div className="row controls">
        <button
          disabled={!!expired}
          onClick={() =>
            update(
              s.paused
                ? { paused: false, until: Date.now() + (s.remaining || 0) }
                : { paused: true, remaining: Math.max(0, s.until - Date.now()) },
            )
          }
        >
          {s.paused ? 'Reanudar' : 'Pausar'}
        </button>
        <button className="stop" onClick={() => run(finish)}>
          Finalizar y guardar
        </button>
      </div>
      {expired && (
        <aside>Plan vencido. Finaliza para conservar los registros y solicita otra revisión.</aside>
      )}
      {s.events.some((e) => e.pain > 0) && (
        <aside>
          Molestia registrada. Puedes detenerte y guardar. Este aviso queda en tu dispositivo hasta que
          compartas el informe. No hay monitoreo en tiempo real.
        </aside>
      )}
      {last && !last.skip && !edit && <button onClick={() => amend(last)}>Editar última serie</button>}
      {edit ? (
        <article>
          <h2>Corregir registro</h2>
          <NumberBox
            label={edit.unit === 's' ? 'Segundos' : 'Repeticiones'}
            value={edit.value}
            set={(value) => amend({ ...edit, value })}
          />
          {edit.unit === 'rep' && (
            <NumberBox
              label="Carga (kg)"
              step={0.5}
              value={edit.kg}
              set={(kg) => amend({ ...edit, kg })}
            />
          )}
          <button
            onClick={() =>
              run(async () => {
                await save({ session: correct(s, edit) })
                amend(null)
              })
            }
          >
            Guardar corrección
          </button>
          <button onClick={() => amend(null)}>Cancelar</button>
        </article>
      ) : entry ? (
        <article>
          <small>
            Ejercicio {s.idx + 1} de {s.entries.length} · Serie{' '}
            {entry.sets.filter((x) => x.done).length + 1} de {entry.sets.length}
          </small>
          <h1>{catalog[entry.id][0]}</h1>
          <Media id={entry.id} />
          <b>
            Previsto · {target.dose} {target.unit} {target.band} {target.kg ? target.kg + ' kg' : ''}
          </b>
          {!s.paused && !expired && (
            <>
              <RestTimer until={s.until} save={(until) => update({ until })} />
              <h3>Lo que hiciste</h3>
              <div className="grid">
                <NumberBox
                  label={target.unit === 's' ? 'Segundos' : 'Repeticiones'}
                  min={1}
                  value={v.value === undefined ? target.dose : v.value}
                  set={(value) => set({ ...v, value })}
                />
                {target.unit === 'rep' && (
                  <NumberBox
                    label="Carga (kg)"
                    step={0.5}
                    value={v.kg === undefined ? target.kg : v.kg}
                    set={(kg) => set({ ...v, kg })}
                  />
                )}
                <NumberBox
                  label="Esfuerzo (0–10)"
                  value={v.rpe}
                  max={10}
                  set={(rpe) => set({ ...v, rpe })}
                />
                <NumberBox
                  label="Molestia (0–10)"
                  value={v.pain}
                  max={10}
                  set={(pain) => set({ ...v, pain })}
                />
              </div>
              <button className="primary" onClick={() => submit(false)}>
                Registrar serie
              </button>
              <button onClick={() => submit(true)}>Omitir serie</button>
            </>
          )}
        </article>
      ) : (
        <h2>Has registrado todas las series.</h2>
      )}
      {s.events.map((e) => (
        <p key={e.id}>
          {catalog[e.exercise][0]} · {e.skip ? 'Omitida' : e.value + ' ' + e.unit} ·{' '}
          {e.pain == null ? 'Sin valoración' : 'Molestia ' + e.pain + '/10'}
        </p>
      ))}
    </>
  )
}
