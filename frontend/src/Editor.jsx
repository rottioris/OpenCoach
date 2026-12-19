import { useState } from 'react'
import {
  catalog,
  defaults,
  limits,
  choices,
  template,
  move,
  check,
  seconds,
  total,
  ensure,
  connect,
  answer,
  prompt,
  endpoint,
} from './lib/plan.js'
import { evidence } from './lib/evidence.js'
import Media from './components/Media.jsx'
export function NumberBox({ label, value, set, min = 0, max = 300, step = 1 }) {
  return (
    <label>
      {label}
      <input
        type="number"
        min={min}
        max={max}
        step={step}
        value={value ?? ''}
        onChange={(e) => set(e.target.value === '' ? null : +e.target.value)}
      />
    </label>
  )
}
export function Select({ label, value, set, items }) {
  return (
    <label>
      {label}
      <select value={value} onChange={(e) => set(e.target.value)}>
        {items.map((x) => (
          <option key={x}>{x}</option>
        ))}
      </select>
    </label>
  )
}
export function Citation({ row }) {
  const [pmid, author, title, summary] = row
  return (
    <details>
      <summary>{title}</summary>
      <p>{summary}</p>
      <p>{author}</p>
      <a target="_blank" rel="noreferrer" href={'https://pubmed.ncbi.nlm.nih.gov/' + pmid + '/'}>
        PubMed · PMID {pmid}
      </a>
      <p>Resumen vía Europe PMC · 19 dic 2026 · Correcciones sin confirmar.</p>
    </details>
  )
}
export const duration = (p) =>
  Math.floor(total(p) / 60) + ' min' + (total(p) % 60 ? ' ' + (total(p) % 60) + ' s' : '')
export function Cards({ plan: p, change }) {
  return (
    <>
      <h2>
        {duration(p)} · {p.ex.length} ejercicios
      </h2>
      <p>
        {p.goal} · {p.days} días/semana · {p.limit}
      </p>
      <small>
        Estimación con 4 s por repetición y un descanso tras cada serie, incluida la transición final.
      </small>
      <div className="cards">
        {p.ex.map((x, i) => {
          const { id } = x
          const edit = (patch) =>
            change({ ...p, ex: p.ex.map((a, k) => (i === k ? { ...a, ...patch } : a)) })
          return (
            <article key={i}>
              <div className="row">
                <span className="badge">
                  {i + 1} · {catalog[id][2]}
                </span>
                <small>{seconds(x)} s</small>
              </div>
              <h3>{catalog[id][0]}</h3>
              <Media id={id} />
              <b>
                {x.sets} × {x.dose} {x.unit} {x.band} {x.kg ? x.kg + ' kg' : ''} · Descanso {x.rest} s
              </b>
              {change && (
                <details>
                  <summary>Modificar o sustituir</summary>
                  <label>
                    Alternativa permitida
                    <select value={id} onChange={(e) => edit(move(e.target.value, x.sets, x.rest))}>
                      {choices(p).map((k) => (
                        <option key={k} value={k}>
                          {catalog[k][0]}
                        </option>
                      ))}
                    </select>
                  </label>
                  <div className="row">
                    <NumberBox
                      label="Series"
                      value={x.sets}
                      set={(sets) => edit({ sets })}
                      min={1}
                      max={8}
                    />
                    <NumberBox
                      label={x.unit === 's' ? 'Segundos' : 'Repeticiones'}
                      value={x.dose}
                      set={(dose) => edit({ dose })}
                      min={1}
                    />
                    <NumberBox label="Descanso (s)" value={x.rest} set={(rest) => edit({ rest })} />
                  </div>
                  {catalog[id][4] ? (
                    <Select
                      label="Resistencia de banda"
                      value={x.band}
                      items={['', 'Suave', 'Media', 'Fuerte']}
                      set={(band) => edit({ band })}
                    />
                  ) : (
                    x.unit === 'rep' && (
                      <NumberBox label="Carga (kg)" step={0.5} value={x.kg} set={(kg) => edit({ kg })} />
                    )
                  )}
                  {p.ex.length > 1 && (
                    <button onClick={() => change({ ...p, ex: p.ex.filter((_, k) => k !== i) })}>
                      Quitar ejercicio
                    </button>
                  )}
                </details>
              )}
              <Citation row={evidence[0]} />
            </article>
          )
        })}
      </div>
      {change && p.ex.length < 15 && (
        <button onClick={() => change({ ...p, ex: [...p.ex, move(choices(p)[0], 1, 20)] })}>
          Añadir ejercicio
        </button>
      )}
    </>
  )
}
export function Coach({ cfg = {}, save, run, apply, role }) {
  const [c, set] = useState(cfg),
    [key, secret] = useState(''),
    [models, list] = useState([]),
    [status, say] = useState('')
  const mode = c.mode || 'Continuar sin IA'
  const config = (patch) => {
    set({ ...c, ...patch })
    say('')
    list([])
    secret('')
  }
  return (
    <details>
      <summary>Ajustes · Coach</summary>
      <Select
        label="Conexión"
        items={['Continuar sin IA', 'En este equipo', 'Mi proveedor', 'Servidor de modelos propio']}
        value={mode}
        set={(mode) =>
          config({ mode, url: mode === 'En este equipo' ? 'http://127.0.0.1:11434/v1' : '', model: '' })
        }
      />
      {mode !== 'Continuar sin IA' ? (
        <>
          {mode === 'En este equipo' && (
            <button onClick={() => config({ url: 'http://127.0.0.1:47902/v1', model: 'qwen-local' })}>
              Usar Qwen del iniciador de Windows
            </button>
          )}
          <p>
            Ollama local o API compatible. En el teléfono, localhost es el teléfono. Un router puede
            reenviar la solicitud. Comprueba destino y coste antes de usarlo.
          </p>
          <label>
            URL base
            <input value={c.url || ''} onChange={(e) => config({ url: e.target.value })} />
          </label>
          <label>
            ID de modelo
            <input
              list="models"
              value={c.model || ''}
              onChange={(e) => set({ ...c, model: e.target.value })}
            />
          </label>
          <datalist id="models">
            {models.map((id) => (
              <option key={id}>{id}</option>
            ))}
          </datalist>
          <label>
            Clave temporal opcional
            <input
              autoComplete="off"
              type="password"
              value={key}
              onChange={(e) => secret(e.target.value)}
            />
          </label>
          <p>
            Solo al pulsar se enviará el modelo y esta consulta pública o se pedirá el catálogo. La clave
            viaja en la cabecera al destino elegido.
          </p>
          <blockquote>{prompt}</blockquote>
          <div className="row">
            <button
              onClick={() =>
                run(async () => {
                  const m = await connect(c, key, 'models')
                  list(m)
                  say(m.length + (m.length === 1 ? ' modelo.' : ' modelos.') + ' Selecciona el ID.')
                })
              }
            >
              Consultar modelos
            </button>
            <button
              onClick={() =>
                run(async () => {
                  const r = await connect(c, key, 'chat')
                  answer(r, template({ ...defaults, limit: 'Sin impacto' }), 'solo')
                  say('Inferencia y JSON válidos. ' + c.model)
                })
              }
            >
              Probar conexión
            </button>
            {role !== 'patient' && apply && (
              <button onClick={() => run(async () => apply(await connect(c, key, 'chat')))}>
                Proponer con IA
              </button>
            )}
          </div>
        </>
      ) : (
        <p>Coach desconectado. Plantillas y fuentes locales disponibles.</p>
      )}
      <p role="status">{status}</p>
      <button
        onClick={() =>
          run(async () => {
            if (mode !== 'Continuar sin IA') endpoint(c.url)
            ensure(!key || !JSON.stringify(c).includes(key))
            await save(mode === 'Continuar sin IA' ? {} : c)
            say('Ajustes guardados sin clave.')
          })
        }
      >
        Guardar conexión
      </button>
    </details>
  )
}
export function Editor({ state, save, run, initial, done }) {
  const [f, set] = useState(
      initial
        ? { ...state.prefs, ...Object.fromEntries(Object.keys(defaults).map((k) => [k, initial[k]])) }
        : state.prefs || defaults,
    ),
    [text, write] = useState(''),
    [p, change] = useState(initial),
    [source, origin] = useState('Plantilla local')
  const patch = (a) => {
    set({ ...f, ...a })
    change(null)
  }
  const draft = () => {
    const time = text.match(/(\d+)\s*min/i)
    ensure(
      !/salto|impacto alto|dolor|lesión|prohib|evitar|no puedo/i.test(text),
      'Revisa las limitaciones manualmente antes de generar. No se interpretan datos clínicos.',
    )
    const data = {
      ...f,
      ...(time && { minutes: +time[1] }),
      ...(/banda/i.test(text) && { equipment: 'Banda' }),
      ...(/sin impacto/i.test(text) && { limit: 'Sin impacto' }),
    }
    ensure(
      !(/sin impacto/i.test(text) && ![limits[0], limits[1], limits[4]].includes(f.limit)),
      'Restricciones contradictorias. Revisa antes de crear.',
    )
    set(data)
    return template(data)
  }
  return (
    <>
      <h1>{state.role === 'pro' ? 'Preparar programa' : 'Diseña tu sesión'}</h1>
      <article>
        <label>
          Tu indicación
          <textarea
            placeholder="Tengo 25 minutos y una banda…"
            value={text}
            onChange={(e) => {
              write(e.target.value)
              change(null)
            }}
          />
        </label>
        <small>
          La plantilla reconoce minutos, banda y «sin impacto». Revisa los demás datos a mano. El texto
          queda aquí.
        </small>
        <div className="grid">
          <label>
            Objetivo
            <input value={f.goal} maxLength={160} onChange={(e) => patch({ goal: e.target.value })} />
          </label>
          <NumberBox
            label="Minutos disponibles"
            min={5}
            max={120}
            value={f.minutes}
            set={(minutes) => patch({ minutes })}
          />
          <Select
            label="Material"
            items={['Banda', 'Sin material']}
            value={f.equipment}
            set={(equipment) => patch({ equipment })}
          />
          <Select
            label="Restricciones"
            items={limits}
            value={f.limit}
            set={(limit) => patch({ limit })}
          />
          <NumberBox
            label="Días por semana"
            min={1}
            max={7}
            value={f.days}
            set={(days) => patch({ days })}
          />
        </div>
        <details>
          <summary>Experiencia y contexto personal</summary>
          {['Experiencia', 'Preferencias', 'Antecedentes', 'Movimientos limitados'].map((k) => (
            <label key={k}>
              {k}
              <input value={f[k] || ''} onChange={(e) => patch({ [k]: e.target.value })} />
            </label>
          ))}
          <p>Solo para tu registro. Si hay otras limitaciones, marca «Otras o contradictorias».</p>
        </details>
        <button
          className="primary"
          onClick={() =>
            run(() => {
              change(draft())
              origin('Plantilla local')
            })
          }
        >
          Crear borrador
        </button>
        <Coach
          cfg={state.cfg}
          role={state.role}
          run={run}
          save={(cfg) => save({ cfg })}
          apply={(r) => {
            change(answer(r, draft(), state.role))
            origin('Propuesta de IA · pendiente de aprobación')
          }}
        />
      </article>
      {p && (
        <>
          <h3>{source}</h3>
          <p>
            Ejemplo educativo sin revisión clínica. Comprueba dosis, material y limitaciones antes de
            guardar.
          </p>
          <Cards plan={p} change={change} />
          <button className="primary" onClick={() => run(() => done(check(p), f))}>
            Guardar plan
          </button>
        </>
      )}
    </>
  )
}
