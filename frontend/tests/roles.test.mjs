import test from 'node:test'
import assert from 'node:assert/strict'
import { prescribe, accept, report, restore } from '../src/lib/roles.js'
import { template, defaults, start, record } from '../src/lib/plan.js'
const a = {
  alias: 'A',
  notes: 'PRIVADO',
  peer: 'a',
  limit: 'Sin impacto',
  expires: '2099-02-01',
  instructions: 'Revisar',
  plans: [],
  reports: [],
}
const pro = { id: 'x', role: 'pro', patients: [a, { ...a, peer: 'b' }] }
const patient = { id: 'a', role: 'patient', peer: 'x', plans: [] }
const p = template({ ...defaults, limit: a.limit })
test('dos pacientes, destinatario y revisión sin fugas', async () => {
  const plan = await prescribe(pro, a, p)
  assert.ok(!JSON.stringify(plan).includes(a.notes))
  const saved = await accept(patient, plan)
  await assert.rejects(accept({ ...patient, id: 'b' }, plan))
  await assert.rejects(prescribe(patient, a, p))
  await assert.rejects(prescribe(pro, { ...a, limit: 'Por confirmar' }, p))
  const h = record(start(plan, 'patient', { ...patient, ...saved }), { value: 1, pain: 2 }, 0)
  const r = report({ ...patient, ...saved }, h, false)
  assert.ok(!('pain' in r.events[0]))
  assert.equal(r.recipient, 'x')
  const owner = { ...a, plans: [plan] }
  const b = pro.patients[1]
  await assert.rejects(accept({ ...pro, patients: [owner, b] }, r, b))
  const result = await accept({ ...pro, patients: [owner, b] }, r, owner)
  assert.equal(result.patients[0].reports.length, 1)
  assert.equal(result.patients[1].reports.length, 0)
  assert.deepEqual(result.patients[0].plans, [plan])
})
test('restauración rechaza conflicto', () => {
  const base = { role: 'solo', history: [], measure: [], plan: p }
  assert.throws(() => restore(base, { ...base, plan: { ...p, goal: 'distinto' } }))
})
test('recuperación de expedientes como archivo de consulta, sin reactivar confianza', () => {
  const state = { role: 'pro', patients: [], history: [], measure: [] }
  const incoming = {
    role: 'pro',
    history: [],
    measure: [],
    records: [{ id: 'a', alias: 'A', notes: 'Interna', plans: [], reports: [] }],
  }
  const next = restore(state, incoming)
  assert.equal(next.records[0].notes, 'Interna')
  assert.ok(!next.patients)
  assert.equal(restore({ ...state, ...next }, incoming).records.length, 1)
})
