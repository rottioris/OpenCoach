import { buildCombinedEntries } from './session-merge.js'
import { modeForEntry } from './workout-model.js'
import { nextUnfinishedUnit } from './supersetFlow.js'
import { chatCompletionsSpec } from './openai.js'
import { vigente } from './exchange.js'

export const catalog = {
  reach: [
    'Alcance frontal',
    'De pie, eleva los brazos al frente a una altura cómoda. Baja con control.',
    'Hombros',
    's',
  ],
  curl: [
    'Flexión con banda',
    'Pisa el centro de una banda en buen estado. Con los codos cerca del cuerpo, flexiona y vuelve despacio.',
    'Brazos',
    'rep',
    'Banda',
  ],
  open: [
    'Apertura con banda',
    'Sujeta la banda delante del pecho y separa las manos suavemente. Regresa sin soltarla.',
    'Hombros',
    'rep',
    'Banda',
  ],
  heel: [
    'Elevación de talones',
    'Con apoyo estable y pies paralelos, eleva los talones. Desciende despacio.',
    'Tobillos',
    'rep',
  ],
  elbow: [
    'Flexión de codo',
    'Con los brazos junto al tronco, acerca las manos a los hombros y vuelve a extender sin forzar.',
    'Brazos',
    's',
  ],
  raise: [
    'Apertura lateral',
    'Desde los costados, abre los brazos hasta una altura cómoda y vuelve al inicio.',
    'Hombros',
    'rep',
  ],
  march: [
    'Marcha en el sitio',
    'Alterna una rodilla y otra con apoyo estable, sin saltar.',
    'Cadera',
    's',
  ],
}
export const roles = {
  solo: 'Entreno por mi cuenta',
  pro: 'Trabajo con pacientes',
  patient: 'Recibí un plan',
}
export const defaults = {
  minutes: 25,
  equipment: 'Banda',
  limit: 'Por confirmar',
  goal: 'Movilidad y fuerza',
  days: 3,
}
export const limits = [
  'Por confirmar',
  'Sin impacto',
  'Sin trabajo de brazos',
  'Sin trabajo de piernas',
  'Ninguna conocida',
  'Otras o contradictorias',
]
export const uuid = () => crypto.randomUUID()
export const ensure = (ok, message = 'Datos incompatibles. Revisa el plan.') => {
  if (!ok) throw Error(message)
}
export const between = (n, min, max) => Number.isInteger(n) && n >= min && n <= max
export const choices = (p) =>
  Object.keys(catalog).filter((id) => {
    const [, , region, , gear] = catalog[id]
    if (gear && p.equipment !== gear) return false
    const arms = ['Brazos', 'Hombros'].includes(region)
    return (
      limits.slice(1, 5).includes(p.limit) &&
      !(p.limit === limits[2] && arms) &&
      !(p.limit === limits[3] && !arms)
    )
  })
export const seconds = (x) => x.sets * ((x.unit === 's' ? x.dose : x.dose * 4) + x.rest)
export const total = (p) => p.ex.reduce((sum, x) => sum + seconds(x), 0)
export function check(p) {
  ensure(
    p.version === 1 &&
      typeof p.id === 'string' &&
      p.id.length > 0 &&
      typeof p.goal === 'string' &&
      p.goal.trim() &&
      p.goal.length <= 160,
  )
  ensure(
    between(p.minutes, 5, 120) &&
      between(p.days, 1, 7) &&
      ['Banda', 'Sin material'].includes(p.equipment),
  )
  ensure(Array.isArray(p.ex) && between(p.ex.length, 1, 15))
  for (const x of p.ex) {
    ensure(
      choices(p).includes(x.id) && x.unit === catalog[x.id][3] && x.ref === 'acsm',
      'Movimiento, material, unidad o fuente no permitidos.',
    )
    ensure(
      between(x.sets, 1, 8) &&
        between(x.dose, 1, x.unit === 's' ? 180 : 30) &&
        between(x.rest, 0, 300) &&
        Number.isFinite(x.kg) &&
        x.kg >= 0 &&
        x.kg <= 300 &&
        ['', 'Suave', 'Media', 'Fuerte'].includes(x.band) &&
        (!x.band || catalog[x.id][4]) &&
        (!x.kg || (!catalog[x.id][4] && x.unit === 'rep')),
      'Revisa series, carga, resistencia y tiempos.',
    )
  }
  ensure(total(p) <= p.minutes * 60, 'La suma excede el tiempo disponible.')
  return p
}
export function move(id, sets = 3, rest = 60) {
  ensure(Object.hasOwn(catalog, id), 'Ejercicio desconocido')
  const unit = catalog[id][3]
  return { id, sets, dose: unit === 's' ? 40 : 10, unit, rest, kg: 0, band: '', ref: 'acsm' }
}
export function template(p) {
  const ids = choices(p)
  ensure(ids.length, 'Confirma restricciones. Si hay dudas, solicita revisión profesional.')
  const count = Math.min(5, ids.length, Math.floor(p.minutes / 2))
  ensure(count > 0)
  const sets = Math.min(4, Math.max(1, Math.floor((p.minutes * 60) / count / 100)))
  const rest = Math.min(180, Math.floor((p.minutes * 60) / count / sets) - 40)
  const ex = ids.slice(0, count).map((id) => move(id, sets, rest))
  return check({
    id: uuid(),
    version: 1,
    minutes: p.minutes,
    goal: p.goal,
    equipment: p.equipment,
    limit: p.limit,
    days: p.days ?? 3,
    ex,
  })
}
export function start(p, role, state) {
  check(p)
  ensure(
    (role === 'solo' && !p.recipient) ||
      (role === 'patient' &&
        state?.role === 'patient' &&
        p.recipient === state.id &&
        p.issuer === state.peer &&
        !!state.peer &&
        vigente(p.expires) &&
        JSON.stringify(state.plans.at(-1)) === JSON.stringify(p)),
    'Revisa el rol y la vigencia.',
  )
  const { entries } = buildCombinedEntries({ routines: [p] }, p.id)
  return {
    id: uuid(),
    plan: p,
    entries,
    events: [],
    idx: 0,
    paused: false,
    until: 0,
    started: Date.now(),
  }
}
export function record(s, values, index) {
  ensure(!s.plan.recipient || vigente(s.plan.expires), 'Revisión vencida.')
  ensure(!s.paused && s.idx >= 0 && index === s.events.length, 'Acción repetida o sesión en pausa.')
  const next = structuredClone(s)
  const entry = next.entries[s.idx],
    row = entry.sets.find((set) => !set.done)
  const { value, kg = 0, rpe = null, pain = null, skip = false } = values
  const timed = modeForEntry(entry) === 'time'
  ensure(skip || (between(value, 1, 9999) && Number.isFinite(kg) && kg >= 0 && kg <= 500))
  ensure([pain, rpe].every((n) => n === null || between(n, 0, 10)))
  Object.assign(row, { done: true, skip }, skip ? {} : timed ? { sec: value } : { r: value, w: kg })
  next.events.push({
    id: uuid(),
    at: Date.now(),
    exercise: entry.id,
    unit: entry.target.unit,
    value: skip ? 0 : value,
    kg: skip || timed ? 0 : kg,
    rpe,
    pain,
    skip,
  })
  if (!entry.sets.some((x) => !x.done))
    next.idx =
      nextUnfinishedUnit(
        next.entries,
        next.entries.map((_, i) => [i]),
        s.idx,
      )?.[0] ?? -1
  next.until = Date.now() + (skip ? 0 : entry.target.rest * 1000)
  if (pain > 0) next.paused = true
  return next
}
export function correct(s, { value, kg }) {
  const next = structuredClone(s),
    last = next.events.at(-1)
  ensure(
    last && !last.skip && between(value, 1, 9999) && Number.isFinite(kg) && kg >= 0 && kg <= 500,
    'Revisa el registro.',
  )
  const rows = next.entries.flatMap((entry) => entry.sets.filter((x) => x.done))
  const row = rows.at(-1)
  next.corrections = [...(next.corrections || []), { ...last, correctedAt: Date.now() }]
  last.value = value
  if (last.unit === 's') row.sec = value
  else {
    row.w = kg
    row.r = value
    last.kg = kg
  }
  return next
}
export function review(p, history, role) {
  ensure(role === 'solo' && !p.recipient)
  const recent = history.filter((x) => x.plan.id === p.id && x.ended > Date.now() - 604800000)
  const events = recent.flatMap((s) => s.events)
  if (!events.length) return { reason: 'Sin registros esta semana. No se infiere mejoría.' }
  if (events.some((e) => e.pain > 0) || recent.some((s) => s.follow > 0))
    return { reason: 'Molestia registrada. Sin progresión. Solicita revisión profesional.' }
  if (!events.some((e) => e.skip || e.rpe >= 8))
    return { reason: 'No hay omisiones ni esfuerzo alto declarado. Se conserva el plan.' }
  const ex = p.ex.map((x) => ({ ...x, sets: Math.max(1, x.sets - 1) }))
  return {
    reason:
      'Omisión o esfuerzo alto registrado. Puedes reducir una serie por movimiento, con mínimo de una.',
    plan: check({ ...p, ex }),
  }
}
export function angle(points, visible = true) {
  ensure(visible && points.length === 3, 'Repite la toma con los tres puntos visibles.')
  const [a, b, c] = points
  const v = ([x, y]) => [x - b[0], y - b[1]]
  const [x, y] = v(a),
    [u, w] = v(c)
  ensure(Math.min(Math.hypot(x, y), Math.hypot(u, w)) >= 10, 'Separa los puntos y repite.')
  return (Math.atan2(Math.abs(x * w - y * u), x * u + y * w) * 180) / Math.PI
}
export function answer(result, p, role) {
  ensure(
    ['solo', 'pro'].includes(role) &&
      !p.recipient &&
      result &&
      Object.keys(result).length === 2 &&
      result.ref === 'acsm' &&
      Array.isArray(result.ids) &&
      result.ids.length > 0 &&
      result.ids.length <= p.ex.length,
    'Propuesta o fuente no válida para este rol.',
  )
  return check({
    ...p,
    ex: p.ex.map((x, i) => (result.ids[i] === undefined ? x : move(result.ids[i], x.sets, x.rest))),
  })
}
const spec = chatCompletionsSpec('compatible', { maxTokensField: 'max_tokens' })
export const prompt =
  'Devuelve JSON {"ids":["curl"],"ref":"acsm"} con 1 a 3 movimientos para una plantilla general de movilidad y fuerza. Identificadores permitidos: ' +
  Object.keys(catalog).join(', ') +
  '. Fuente ACSM PMID 21694556. Sin dosis.'
export function endpoint(base) {
  const u = new URL(base)
  ensure(
    !u.username &&
      !u.password &&
      !u.search &&
      !u.hash &&
      (u.protocol === 'https:' ||
        (u.protocol === 'http:' && ['localhost', '127.0.0.1', '[::1]'].includes(u.hostname))),
    'Usa HTTPS o el servicio local de este equipo.',
  )
  return u.href.replace(/\/+$/, '').replace(/(?:\/v1)+$/, '')
}
export async function connect(cfg, key, task, request = fetch) {
  const models = task === 'models'
  ensure(
    !key || (!cfg.url.includes(key) && !cfg.model?.includes(key)),
    'No incluyas la clave en URL o modelo.',
  )
  ensure(models || cfg.model?.trim(), 'Elige un modelo.')
  const body = models
    ? undefined
    : JSON.stringify(
        spec.body({
          prompt,
          model: cfg.model,
          maxTokens: 200,
          schema:
            cfg.mode === 'En este equipo'
              ? {
                  type: 'object',
                  additionalProperties: false,
                  properties: {
                    ids: {
                      type: 'array',
                      items: { type: 'string', enum: Object.keys(catalog) },
                      minItems: 1,
                      maxItems: 3,
                    },
                    ref: { type: 'string', enum: ['acsm'] },
                  },
                  required: ['ids', 'ref'],
                }
              : null,
        }),
      )
  const response = await request(endpoint(cfg.url) + (models ? spec.modelsPath : spec.path()), {
    method: models ? 'GET' : 'POST',
    body,
    headers: { ...spec.headers(key), ...(!models && { 'Content-Type': 'application/json' }) },
    credentials: 'omit',
    redirect: 'error',
    cache: 'no-store',
    referrerPolicy: 'no-referrer',
    signal: AbortSignal.timeout(25000),
  })
  ensure(
    response.ok,
    'HTTP ' +
      response.status +
      (response.status === 429
        ? ' · Cuota agotada. Espera antes de reintentar.'
        : response.status === 401
          ? ' · Revisa la autorización.'
          : ' · Servicio no disponible.'),
  )
  const result = await response.json().catch(() => null)
  ensure(result, 'JSON no válido.')
  if (models)
    return spec
      .readModels(result)
      .filter((id) => typeof id === 'string' && id.length < 160 && (!key || !id.includes(key)))
      .slice(0, 300)
  const { text, truncated } = spec.readText(result)
  ensure(!truncated && text, 'Respuesta truncada o vacía.')
  try {
    return JSON.parse(text)
  } catch {
    throw Error('Hay respuesta, pero falta JSON estructurado.')
  }
}
