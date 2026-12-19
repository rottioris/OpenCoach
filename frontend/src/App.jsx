import { useEffect, useRef, useState } from 'react'
import { roles, ensure, review, start, catalog, between } from './lib/plan.js'
import { create, list, unlock, store, prepare } from './lib/vault.js'
import { Cards, Editor, Coach, Citation, duration } from './Editor.jsx'
import { findReferences } from './lib/evidence.js'
import Workout from './views/Workout.jsx'
import { Sharing } from './Sharing.jsx'
import Measures from './Measures.jsx'

const descriptions = [
  'Crea una rutina y registra tu progreso.',
  'Prepara, revisa y entrega programas.',
  'Abre tu archivo y registra cada serie.',
]
function Welcome({ profiles, enter, run }) {
  const [role, choose] = useState(''),
    [alias, name] = useState(''),
    [pass, type] = useState(''),
    [profile, pick] = useState(null)
  if (role)
    return (
      <article>
        <button
          onClick={() => {
            choose('')
            pick(null)
            type('')
          }}
        >
          ← Volver
        </button>
        <h1>{roles[role]}</h1>
        {profile ? (
          <h3>{profile.alias}</h3>
        ) : (
          <label>
            Alias local
            <input value={alias} maxLength={40} onChange={(e) => name(e.target.value)} />
          </label>
        )}
        <label>
          Frase de bloqueo
          <input
            type="password"
            autoComplete="off"
            value={pass}
            onChange={(e) => type(e.target.value)}
          />
        </label>
        <small>
          Usa al menos 12 caracteres. No se puede recuperar. Guarda copias privadas y evita identificar a
          las personas por su nombre real.
        </small>
        <button
          className="primary"
          onClick={() =>
            run(async () => enter(await (profile ? unlock(profile, pass) : create(role, alias, pass))))
          }
        >
          {profile ? 'Desbloquear' : 'Crear perfil'}
        </button>
        {!profile && role === 'solo' && (
          <>
            <button onClick={() => run(async () => enter(await create(role, 'Ejemplo', '', true)))}>
              Probar con un ejemplo
            </button>
            <p>El ejemplo se reabre sin bloqueo. Usa solo datos ficticios.</p>
          </>
        )}
      </article>
    )
  return (
    <>
      <section className="intro">
        <span className="eyebrow">FUERZA & MOVILIDAD</span>
        <h1>Bienvenido a OpenCoach</h1>
        <p>Entrena a tu manera. Tus datos se quedan en este dispositivo.</p>
        <div className="orbit" aria-hidden="true"></div>
      </section>
      {profiles.length > 0 && (
        <>
          <h2>Mis perfiles</h2>
          {profiles.map((p) => (
            <button
              key={p.hash}
              onClick={() =>
                run(async () => {
                  if (p.example) enter(await unlock(p, ''))
                  else {
                    choose(p.role)
                    pick(p)
                  }
                })
              }
            >
              {p.alias} · {roles[p.role]}
            </button>
          ))}
        </>
      )}
      <h2>¿Cómo quieres empezar?</h2>
      <div className="cards">
        {Object.entries(roles).map(([id, label], i) => (
          <button key={id} className="choice" aria-label={label} onClick={() => choose(id)}>
            <span className="glyph" aria-hidden="true">
              {['↗', '✚', '↓'][i]}
            </span>
            <strong>{label}</strong>
            <span>{descriptions[i]}</span>
          </button>
        ))}
      </div>
      <p>Sin cuentas · Sin envío automático · IA opcional</p>
    </>
  )
}
function Library() {
  const [query, search] = useState('')
  const results = findReferences(query)
  return (
    <>
      <h1>Biblioteca pública</h1>
      <label>
        Consultar al Coach local
        <input
          type="search"
          value={query}
          placeholder="Fuerza, codo, LCA, PMID…"
          onChange={(e) => search(e.target.value)}
        />
      </label>
      <small>
        Búsqueda por palabras sin IA. Fichas educativas pendientes de revisión profesional. No sustituyen
        una indicación individual.
      </small>
      {query && (
        <aside>
          {results.length
            ? results[0][3] + ' · PMID ' + results[0][0]
            : 'No hay evidencia local para esos términos. Revisa la pregunta o consulta la bandeja científica del PC.'}
        </aside>
      )}
      {results.map((row) => (
        <Citation row={row} key={row[0]} />
      ))}
    </>
  )
}
function Journal({ state: s, save, run }) {
  const weekly =
    s.role === 'solo' &&
    s.plan &&
    review(
      s.plan,
      s.history.filter((h) => h.ended > (s.dismissed || 0)),
      s.role,
    )
  return (
    <>
      <h1>Historial</h1>
      {weekly && (
        <article>
          <h3>Últimos 7 días</h3>
          <p>{weekly.reason}</p>
          {weekly.plan && (
            <>
              <button
                onClick={() =>
                  run(() => save({ previous: s.plan, plan: weekly.plan, dismissed: Date.now() }))
                }
              >
                Aceptar ajuste
              </button>
              <button onClick={() => run(() => save({ dismissed: Date.now() }))}>Descartar</button>
            </>
          )}
          {s.previous && (
            <button
              onClick={() => run(() => save({ plan: s.previous, previous: null, dismissed: null }))}
            >
              Revertir ajuste
            </button>
          )}
        </article>
      )}
      {!s.history.length && <p>Aún no hay sesiones guardadas.</p>}
      {s.history
        .slice()
        .reverse()
        .map((h) => (
          <article key={h.id}>
            <h3>{h.plan.goal}</h3>
            <small>
              {new Date(h.ended).toLocaleString('es')} · {h.events.length} registros
            </small>
            {h.events.map((e) => (
              <p key={e.id}>
                {catalog[e.exercise][0]} ·{' '}
                {e.skip ? 'Omitida' : e.value + ' ' + e.unit + ' · ' + e.kg + ' kg'} · Esfuerzo{' '}
                {e.rpe ?? '—'} ·{' '}
                <b>{e.pain === null ? 'Sin valoración' : 'Molestia ' + e.pain + '/10'}</b>
              </p>
            ))}
            <label>
              Molestia al día siguiente (0–10)
              <input
                type="number"
                defaultValue={h.follow ?? ''}
                onBlur={(e) => {
                  const follow = +e.target.value
                  if (e.target.value)
                    run(() => {
                      ensure(between(follow, 0, 10))
                      return save({ history: s.history.map((x) => (x === h ? { ...x, follow } : x)) })
                    })
                }}
              />
            </label>
          </article>
        ))}
    </>
  )
}
export default function App() {
  const [profiles, show] = useState([]),
    [v, set] = useState(null),
    [page, go] = useState('Hoy'),
    [error, warn] = useState(''),
    [ready, mark] = useState(false),
    [space, quota] = useState('')
  const busy = useRef(false)
  const run = async (action) => {
    if (busy.current) return
    busy.current = true
    warn('')
    try {
      await action()
    } catch (e) {
      warn(
        e.name === 'QuotaExceededError'
          ? 'Sin espacio. No se guardó el cambio. Libera espacio y reintenta.'
          : e.name === 'Error'
            ? e.message
            : 'No se completó. Revisa la frase, la conexión o el archivo e inténtalo de nuevo.',
      )
    } finally {
      busy.current = false
    }
  }
  const nav = (name) => {
    go(name)
    warn('')
    window.scrollTo(0, 0)
  }
  function enter(vault) {
    set({ ...vault })
    nav(vault.state.role === 'solo' && !vault.state.plan ? 'Plan' : 'Hoy')
    if (vault.meta.example) localStorage.setItem('oc-demo', vault.meta.hash)
  }
  useEffect(() => {
    run(async () => {
      const rows = await list()
      show(rows)
      const last = rows.find((x) => x.example && x.hash === localStorage.getItem('oc-demo'))
      if (last) enter(await unlock(last, ''))
      const estimate = await navigator.storage?.estimate?.()
      if (estimate)
        quota(Math.floor((estimate.quota - estimate.usage) / 1048576) + ' MB disponibles (estimación)')
    })
  }, [])
  const state = v?.state,
    role = state?.role,
    p = state?.plan
  const save = async (patch) => {
    await store(v, { ...state, ...patch })
    set({ ...v })
  }
  const lock = () =>
    run(async () => {
      localStorage.removeItem('oc-demo')
      show(await list())
      set(null)
      mark(false)
      nav('Hoy')
    })
  const shared = { state, run, save, nav }
  return (
    <main>
      <header>
        <div className="brand">
          <img width="36" height="36" src="./icon.svg" alt="" />
          OpenCoach
        </div>
        {v && <button onClick={lock}>{v.meta.example ? 'Salir del ejemplo' : 'Bloquear'}</button>}
      </header>
      {error && <div role="alert">{error}</div>}
      {!v ? (
        <Welcome profiles={profiles} enter={enter} run={run} />
      ) : (
        <>
          <small>
            {v.meta.alias} · {roles[role]}
          </small>
          {state.session ? (
            <Workout
              {...shared}
              session={state.session}
              finish={async () => {
                await save({
                  history: [...state.history, { ...state.session, ended: Date.now() }],
                  session: null,
                })
                nav('Historial')
              }}
            />
          ) : (
            <>
              <nav>
                {[
                  'Hoy',
                  ...(role === 'solo' ? ['Plan'] : []),
                  'Historial',
                  'Evaluación',
                  'Fuentes',
                  'Archivos',
                ].map((name) => (
                  <button
                    key={name}
                    aria-current={page === name ? 'page' : undefined}
                    onClick={() => nav(name)}
                  >
                    {name}
                  </button>
                ))}
              </nav>
              {page === 'Plan' && (
                <Editor
                  {...shared}
                  initial={p}
                  done={async (plan, prefs) => {
                    await save({ plan, prefs, previous: null })
                    nav('Hoy')
                  }}
                />
              )}
              {page === 'Hoy' && role !== 'pro' && p && (
                <>
                  <section className="intro">
                    <span className="eyebrow">PRÓXIMA SESIÓN</span>
                    <h1>{p.goal}</h1>
                    <p>
                      {duration(p)} · {p.ex.length} ejercicios · {p.equipment}
                    </p>
                    {p.expires && (
                      <p>
                        Revisión {p.revision} · Hasta {p.expires} · {p.instructions}
                      </p>
                    )}
                    <button
                      className="bright"
                      onClick={() => run(() => save({ session: start(p, role, state) }))}
                    >
                      Iniciar sesión
                    </button>
                  </section>
                  <article>
                    <button
                      onClick={() =>
                        run(async () => {
                          mark(false)
                          await prepare()
                          mark(true)
                        })
                      }
                    >
                      Preparar para el gimnasio
                    </button>
                    <p role="status">{ready ? 'Listo sin conexión' : 'Recursos por comprobar'}</p>
                    <small>
                      {space} · Última copia {state.backup || 'pendiente'}
                    </small>
                  </article>
                  <Cards plan={p} />
                </>
              )}
              {page === 'Hoy' && role === 'solo' && !p && (
                <button className="primary" onClick={() => nav('Plan')}>
                  Crear mi plan
                </button>
              )}
              {(page === 'Archivos' || (page === 'Hoy' && role !== 'solo')) && (
                <Sharing {...shared} backups={page === 'Archivos'} />
              )}
              {page === 'Historial' && <Journal {...shared} />}
              {page === 'Evaluación' && <Measures {...shared} />}
              {page === 'Fuentes' && <Library />}
              {page !== 'Plan' && (
                <Coach cfg={state.cfg} role={role} run={run} save={(cfg) => save({ cfg })} />
              )}
            </>
          )}
        </>
      )}
      <footer>
        Uso educativo y de registro. Sin diagnóstico, alta deportiva ni monitoreo en tiempo real.
        <br />
        OpenCoach 0.1 · Derivado independiente de openGym · AGPL v3
        <br />
        {!window.Capacitor?.isNativePlatform?.() && (
          <a download href="./fuentes.zip">
            Código fuente correspondiente
          </a>
        )}
      </footer>
    </main>
  )
}
