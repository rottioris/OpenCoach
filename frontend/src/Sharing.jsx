import { useState } from 'react'
import { Editor, Cards, Select } from './Editor.jsx'
import { limits, ensure, uuid, defaults, catalog } from './lib/plan.js'
import { seal, open, merge, MAX_BYTES } from './lib/exchange.js'
import { prescribe, accept, report, restore } from './lib/roles.js'
const plugin = () => window.Capacitor?.isNativePlatform?.() && window.Capacitor.Plugins.OpenCoachFiles
async function download(name, text) {
  if (plugin()) return plugin().save({ name, data: btoa(text) })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob([text], { type: 'application/octet-stream' }))
  a.download = name
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 30000)
}
function Events({ data }) {
  return (
    <article>
      <b>Informe · Revisión {data.planRevision}</b>
      {data.events.map((e) => (
        <p key={e.id}>
          {catalog[e.exercise][0]} · {e.skip ? 'Omitida' : e.value + ' ' + e.unit + ' · ' + e.kg + ' kg'}{' '}
          {e.pain != null ? ' · Molestia ' + e.pain : ''}
        </p>
      ))}
    </article>
  )
}
export function Sharing({ state: s, run, save, backups }) {
  const pro = s.role === 'pro'
  const [idx, choose] = useState(0),
    [alias, name] = useState(''),
    [pass, type] = useState(''),
    [fp, trust] = useState(''),
    [preview, show] = useState(null),
    [edit, modify] = useState(false),
    [fields, set] = useState({}),
    [draft, stage] = useState(null),
    [pain, include] = useState(false),
    [selected, pick] = useState(0),
    [msg, say] = useState('')
  const a = s.patients[idx],
    target = pro ? a : s,
    peer = target?.peer,
    h = s.history.slice().reverse()[selected]
  const reset = () => {
    show(null)
    stage(null)
    modify(false)
    set({})
    type('')
    trust('')
    say('')
  }
  const update = (patch) =>
    save(pro ? { patients: s.patients.map((x) => (x === a ? { ...x, ...patch } : x)) } : patch)
  const send = async (kind, data) => {
    const text = await seal(kind, data, pass, s.keys)
    if (kind === 'plan') await update({ plans: merge(a.plans, data) })
    await download('open.oc' + kind, text)
    if (kind === 'backup') await save({ backup: new Date().toLocaleDateString('es') })
    reset()
    say('Archivo preparado. Compártelo tú por un canal privado.')
  }
  const read = (file) =>
    run(async () => {
      show(null)
      say('')
      ensure(file && file.size <= MAX_BYTES, 'El archivo supera 4 MiB.')
      const kind = backups ? 'backup' : pro ? 'report' : 'plan'
      const data = await open(await file.text(), kind, pass, backups ? fp : peer, backups ? fp : s.id)
      if (backups) restore(s, data)
      else await accept(s, data, a)
      show(data)
    })
  if (edit)
    return (
      <>
        <button onClick={reset}>Cancelar edición</button>
        <Editor
          state={{ ...s, prefs: { ...defaults, limit: a.limit, goal: a.goal || defaults.goal } }}
          run={run}
          save={save}
          initial={draft}
          done={async (p) => {
            stage(await prescribe(s, a, p))
            modify(false)
          }}
        />
      </>
    )
  if (draft)
    return (
      <section className="preview">
        <h1>Vista del paciente</h1>
        <p>{draft.instructions}</p>
        {a.plans.length > 0 && (
          <details>
            <summary>Comparar con revisión anterior</summary>
            <Cards plan={a.plans.at(-1)} />
          </details>
        )}
        <p>
          Hasta {draft.expires} · Revisión {draft.revision}
        </p>
        <p>Para {draft.recipient}</p>
        <Cards plan={draft} />
        <button onClick={() => (plugin() ? plugin().print() : window.print())}>Imprimir</button>
        <button
          onClick={() => {
            stage({ ...draft, recipient: undefined })
            modify(true)
          }}
        >
          Corregir
        </button>
        <label>
          Frase del archivo
          <input type="password" value={pass} onChange={(e) => type(e.target.value)} />
        </label>
        <small>12 caracteres o más. Comparte la frase por otro canal.</small>
        <button className="primary" onClick={() => run(() => send('plan', draft))}>
          Aprobar, firmar y exportar
        </button>
      </section>
    )
  return (
    <>
      <h2>{backups ? 'Copias privadas' : pro ? 'Pacientes' : 'Intercambio privado'}</h2>
      {!backups && pro && (
        <article>
          <label>
            Especialidad
            <select
              value={s.specialty || 'Fisioterapia'}
              onChange={(e) => run(() => save({ specialty: e.target.value }))}
            >
              <option>Fisioterapia</option>
              <option>Medicina del deporte</option>
            </select>
          </label>
          <div className="row">
            <label>
              Alias nuevo
              <input value={alias} maxLength={50} onChange={(e) => name(e.target.value)} />
            </label>
            <button
              onClick={() =>
                run(async () => {
                  ensure(
                    alias.trim() && !s.patients.some((x) => x.alias === alias),
                    'Usa un alias distinto.',
                  )
                  await save({
                    patients: [
                      ...s.patients,
                      { id: uuid(), alias, plans: [], reports: [], limit: limits[0] },
                    ],
                  })
                  choose(s.patients.length)
                  reset()
                  name('')
                })
              }
            >
              Crear expediente
            </button>
          </div>
          <div className="row">
            {s.patients.map((x, i) => (
              <button
                key={x.id}
                aria-pressed={idx === i}
                onClick={() => {
                  reset()
                  choose(i)
                }}
              >
                {x.alias}
              </button>
            ))}
          </div>
          {a && (
            <>
              <h3>Ficha · {a.alias}</h3>
              {Object.entries({
                goal: 'Objetivo',
                side: 'Lado',
                evaluation: 'Evaluación',
                notes: 'Notas privadas',
                control: 'Próximo control',
                instructions: 'Instrucciones al paciente',
                expires: 'Válido hasta',
              }).map(([k, label]) => (
                <label key={k}>
                  {label}
                  <input
                    type={['expires', 'control'].includes(k) ? 'date' : 'text'}
                    maxLength={k === 'goal' ? 160 : 2000}
                    value={fields[k] ?? a[k] ?? ''}
                    onChange={(e) => set({ ...fields, [k]: e.target.value })}
                  />
                </label>
              ))}
              <Select
                label="Restricciones"
                value={fields.limit || a.limit}
                set={(limit) => set({ ...fields, limit })}
                items={limits}
              />
              <button
                onClick={() =>
                  run(async () => {
                    await update(fields)
                    set({})
                    say('Ficha guardada.')
                  })
                }
              >
                Guardar ficha
              </button>
              <h3>Planes y revisiones</h3>
              {a.plans.map((p) => (
                <details key={p.revision}>
                  <summary>
                    Revisión {p.revision} · {p.expires}
                  </summary>
                  <Cards plan={p} />
                  <button
                    onClick={() =>
                      run(() =>
                        save({
                          pattern: {
                            ...defaults,
                            ex: p.ex,
                            version: 1,
                            id: uuid(),
                            minutes: p.minutes,
                            equipment: p.equipment,
                          },
                        }),
                      )
                    }
                  >
                    Guardar solo ejercicios como plantilla
                  </button>
                </details>
              ))}
              <button
                className="primary"
                onClick={() =>
                  run(() => {
                    ensure(
                      peer && !Object.keys(fields).length,
                      'Guarda la ficha y confirma la huella antes de continuar.',
                    )
                    const prev = a.plans.at(-1)
                    stage(prev ? { ...prev, limit: a.limit, goal: a.goal || prev.goal } : null)
                    modify(true)
                  })
                }
              >
                Editar programa
              </button>
              {s.pattern && peer && !Object.keys(fields).length && (
                <button
                  onClick={() => {
                    stage({ ...s.pattern, id: uuid(), limit: a.limit, goal: a.goal || defaults.goal })
                    modify(true)
                  }}
                >
                  Usar plantilla
                </button>
              )}
              {a.reports.map((r) => (
                <Events key={r.id} data={r} />
              ))}
            </>
          )}
        </article>
      )}
      <article>
        <h3>Mi huella pública</h3>
        <code>{s.id}</code>
        <p>Confirma la huella en persona. La firma acredita control de una clave, no la titulación.</p>
        <button
          onClick={() =>
            run(() => download('open.oclink', JSON.stringify({ version: 1, fingerprint: s.id })))
          }
        >
          Descargar ficha pública
        </button>
        {backups ? (
          <p>
            La copia incluye historial, evaluaciones y plan independiente.{' '}
            {pro
              ? 'Incluye todos los expedientes y notas privadas como archivo de consulta. Nunca lo envíes a un paciente. '
              : ''}
            Excluye claves privadas y sesión activa. Los vínculos no se reactivan. Conserva la huella
            original por separado.
          </p>
        ) : (
          target && (
            <>
              <h3>{pro ? 'Huella del paciente' : 'Huella del profesional'}</h3>
              {peer ? (
                <>
                  <code>{peer}</code>
                  <button
                    onClick={() =>
                      run(async () => {
                        if (
                          confirm(
                            '¿Desvincular? Se conserva el historial. Para cambiar de emisor crea un perfil nuevo.',
                          )
                        ) {
                          await update(
                            pro
                              ? { peer: null, oldPeer: peer }
                              : { peer: null, oldPeer: peer, plan: null },
                          )
                          reset()
                        }
                      })
                    }
                  >
                    Desvincular
                  </button>
                </>
              ) : (
                <>
                  <label>
                    Abrir ficha pública
                    <input
                      type="file"
                      onChange={(e) => {
                        const file = e.target.files[0]
                        run(async () => {
                          ensure(file?.size <= 500)
                          const link = JSON.parse(await file.text())
                          ensure(link.version === 1 && typeof link.fingerprint === 'string')
                          trust(link.fingerprint)
                        })
                      }}
                    />
                  </label>
                  <label>
                    Huella a verificar
                    <input value={fp} onChange={(e) => trust(e.target.value)} />
                  </label>
                  <code>{fp}</code>
                  <button
                    onClick={() =>
                      run(async () => {
                        ensure(
                          /^[\w-]{43}$/.test(fp) &&
                            fp !== s.id &&
                            (!target.oldPeer || target.oldPeer === fp) &&
                            (!pro ||
                              !s.patients.some((x) => x !== a && (x.peer === fp || x.oldPeer === fp))),
                          'Huella incorrecta o ya vinculada. Usa otro expediente para una nueva clave.',
                        )
                        await update({ peer: fp })
                        reset()
                      })
                    }
                  >
                    Confirmé por otro canal
                  </button>
                </>
              )}
            </>
          )
        )}
      </article>
      {(backups || peer) && (
        <article>
          <label>
            Frase del archivo
            <input
              autoComplete="off"
              type="password"
              value={pass}
              onChange={(e) => type(e.target.value)}
            />
          </label>
          <small>Usa 12 caracteres o más y otro canal para la frase.</small>
          {backups && (
            <>
              <button
                onClick={() =>
                  run(() =>
                    send('backup', {
                      version: 1,
                      id: uuid(),
                      recipient: s.id,
                      revision: 1,
                      expires: '2099-12-31',
                      records: pro
                        ? [
                            ...(s.records || []),
                            ...s.patients.filter((a) => !s.records?.some((r) => r.id === a.id)),
                          ]
                        : [],
                      history: s.history,
                      measure: s.measure,
                      role: s.role,
                      plan: s.role === 'solo' ? s.plan : null,
                    }),
                  )
                }
              >
                Crear copia cifrada
              </button>
              <label>
                Huella original para restaurar
                <input
                  value={fp}
                  onChange={(e) => {
                    show(null)
                    trust(e.target.value)
                  }}
                />
              </label>
            </>
          )}
          <label>
            {backups ? 'Restaurar archivo' : pro ? 'Importar informe' : 'Importar plan'}
            <input
              type="file"
              onChange={(e) => {
                read(e.target.files[0])
                e.target.value = ''
              }}
            />
          </label>
          {preview && (
            <>
              <h3>Firma comprobada</h3>
              {backups ? (
                <p>
                  {preview.history.length} sesiones · {preview.measure.length} mediciones ·{' '}
                  {preview.records?.length || 0} expedientes
                </p>
              ) : pro ? (
                <Events data={preview} />
              ) : (
                <>
                  <p>
                    {preview.instructions} · Hasta {preview.expires} · Revisión {preview.revision}
                  </p>
                  <Cards plan={preview} />
                </>
              )}
              <button
                onClick={() =>
                  run(async () => {
                    await save(backups ? restore(s, preview) : await accept(s, preview, a))
                    reset()
                    say('Archivo incorporado sin duplicar registros.')
                    window.scrollTo(0, 0)
                  })
                }
              >
                Aceptar archivo
              </button>
              <button onClick={reset}>Rechazar</button>
            </>
          )}
          {!backups && !pro && h && h.plan.issuer === peer && (
            <>
              <h3>Compartir informe</h3>
              <label>
                Sesión
                <select value={selected} onChange={(e) => pick(+e.target.value)}>
                  {s.history
                    .slice()
                    .reverse()
                    .map((x, i) => (
                      <option key={x.id} value={i}>
                        {new Date(x.ended).toLocaleString('es')}
                      </option>
                    ))}
                </select>
              </label>
              <label>
                <input type="checkbox" checked={pain} onChange={(e) => include(e.target.checked)} />{' '}
                Incluir molestias
              </label>
              <Events data={report(s, h, pain)} />
              <p>
                Incluye identificadores de sesión y eventos, fecha, hora y valores mostrados. El informe
                sigue en tu dispositivo hasta que lo compartas.
              </p>
              <button onClick={() => run(() => send('report', report(s, h, pain)))}>
                Exportar informe
              </button>
            </>
          )}
        </article>
      )}
      {backups &&
        pro &&
        s.records?.map((r) => (
          <details key={r.id}>
            <summary>Archivo privado · {r.alias}</summary>
            <p>Solo consulta. Crea un nuevo vínculo para volver a entregar.</p>
            <pre style={{ whiteSpace: 'pre-wrap' }}>{JSON.stringify(r, null, 2)}</pre>
          </details>
        ))}
      <p role="status">{msg}</p>
    </>
  )
}
