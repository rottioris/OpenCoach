import { check, ensure, between, catalog, uuid } from './plan.js'
import { merge, vigente } from './exchange.js'

export async function resources(p) {
  const text = JSON.stringify(p.ex.map((x) => [x.id, catalog[x.id]]))
  const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text))
  return Array.from(new Uint8Array(bytes), (n) => n.toString(16).padStart(2, '0')).join('')
}
export async function prescribe(s, a, p) {
  ensure(
    s.role === 'pro' &&
      s.patients.includes(a) &&
      a.peer &&
      p.limit === a.limit &&
      vigente(a.expires) &&
      a.instructions.trim(),
    'Confirma vínculo, indicación, restricciones y fecha de vigencia.',
  )
  check(p)
  const { minutes, goal, limit, days, equipment, ex } = p
  const last = a.plans.at(-1)
  return {
    version: 1,
    id: last?.id || uuid(),
    revision: (last?.revision || 0) + 1,
    expires: a.expires,
    recipient: a.peer,
    issuer: s.id,
    minutes,
    goal,
    limit,
    days,
    equipment,
    ex: ex.map(({ id, unit, sets, dose, rest, kg, band, ref }) => ({
      id,
      unit,
      sets,
      dose,
      rest,
      kg,
      band,
      ref,
    })),
    instructions: a.instructions,
    resources: await resources(p),
  }
}
export function report(s, h, includePain) {
  const p = h.plan
  ensure(
    s.role === 'patient' &&
      s.peer === p.issuer &&
      s.id === p.recipient &&
      s.plans.some((x) => x.id === p.id && x.revision === p.revision),
  )
  return {
    version: 1,
    id: h.id,
    recipient: s.peer,
    issuer: s.id,
    revision: 1,
    expires: '2099-12-31',
    planId: p.id,
    planRevision: p.revision,
    events: h.events.map(({ id, exercise, at, value, kg, unit, skip, pain }) => ({
      id,
      exercise,
      at,
      value,
      kg,
      unit,
      skip,
      ...(includePain ? { pain } : {}),
    })),
  }
}
export async function accept(s, data, a) {
  ensure(data.version === 1 && data.recipient === s.id && vigente(data.expires))
  if (s.role === 'patient') {
    ensure(
      s.peer &&
        s.peer === data.issuer &&
        typeof data.instructions === 'string' &&
        data.instructions.length <= 2000,
    )
    check(data)
    ensure(
      data.resources === (await resources(data)),
      'Catálogo distinto. Solicita una revisión compatible.',
    )
    const plans = merge(s.plans, data)
    return { plans, plan: plans === s.plans ? s.plan : data }
  }
  ensure(s.role === 'pro' && s.patients.includes(a) && a.peer === data.issuer)
  const plan = a.plans.find(
    (x) => x.id === data.planId && x.revision === data.planRevision && x.recipient === data.issuer,
  )
  ensure(plan && Array.isArray(data.events) && data.events.length <= 120 && data.revision === 1)
  const ids = new Set(
    a.reports.filter((r) => r.id !== data.id).flatMap((r) => r.events.map((x) => x.id)),
  )
  for (const e of data.events) {
    ensure(
      typeof e.id === 'string' &&
        !ids.has(e.id) &&
        plan.ex.some((x) => x.id === e.exercise && x.unit === e.unit) &&
        between(e.value, 0, 9999) &&
        Number.isFinite(e.kg) &&
        e.kg >= 0 &&
        e.kg <= 500 &&
        typeof e.skip === 'boolean' &&
        (e.pain == null || between(e.pain, 0, 10)),
    )
    ids.add(e.id)
  }
  return { patients: s.patients.map((x) => (x === a ? { ...x, reports: merge(a.reports, data) } : x)) }
}
function union(left, right) {
  const saved = new Map(left.map((x) => [x.id, x]))
  for (const item of right) {
    ensure(
      typeof item.id === 'string' &&
        (!saved.has(item.id) || JSON.stringify(saved.get(item.id)) === JSON.stringify(item)),
      'Conflicto con un registro local. Restaura en un perfil nuevo.',
    )
    saved.set(item.id, item)
  }
  return [...saved.values()]
}
export function restore(s, data) {
  ensure(data.role === s.role && Array.isArray(data.history) && Array.isArray(data.measure))
  if (s.plan && data.plan)
    ensure(JSON.stringify(s.plan) === JSON.stringify(data.plan), 'Conflicto con el plan actual.')
  if (data.plan) {
    ensure(!data.plan.recipient && s.role === 'solo')
    check(data.plan)
  }
  for (const h of data.history) {
    check(h.plan)
    ensure(
      Array.isArray(h.events) &&
        h.events.every(
          (e) =>
            Object.hasOwn(catalog, e.exercise) &&
            typeof e.value === 'number' &&
            typeof e.kg === 'number' &&
            (e.pain == null || between(e.pain, 0, 10)) &&
            (e.rpe == null || between(e.rpe, 0, 10)),
        ),
    )
  }
  for (const m of data.measure)
    ensure(
      typeof m.region === 'string' &&
        Number.isFinite(m.value) &&
        typeof m.side === 'string' &&
        typeof m.method === 'string' &&
        typeof m.date === 'string',
    )
  const records = data.records ?? []
  ensure(Array.isArray(records) && (s.role === 'pro' || records.length === 0))
  for (const r of records)
    ensure(typeof r.alias === 'string' && Array.isArray(r.plans) && Array.isArray(r.reports))
  return {
    records: union(s.records || [], records),
    history: union(s.history, data.history),
    measure: union(s.measure, data.measure),
    ...(s.role === 'solo' && data.plan ? { plan: data.plan } : {}),
  }
}
