import test from 'node:test'
import assert from 'node:assert/strict'
import { defaults, template, check, review, record, start, answer, endpoint } from '../src/lib/plan.js'
import { accept, restore } from '../src/lib/roles.js'
const plan = template({ ...defaults, limit: 'Sin impacto' })
test('No relajar restricciones mediante otra ruta ni cargar archivos mal tipados', () => {
  for (const goal of [[], {}, null, 12]) assert.throws(() => check({ ...plan, goal }))
  for (const url of [
    'https://user:pass@example.org',
    'https://example.org/v1?key=123',
    'https://example.org/#k',
    'data:text/plain,test',
  ])
    assert.throws(() => endpoint(url))
  assert.throws(() => answer({ ids: ['reach'], ref: 'acsm', override: true }, plan, 'solo'))
  assert.throws(() =>
    restore(
      { role: 'solo', history: [], measure: [] },
      { role: 'solo', plan: { ...plan, recipient: 'other' }, history: [], measure: [] },
    ),
  )
})
test('programa sin datos, molestia y reversión semanal sin progresión', () => {
  const h = { ...record(start(plan, 'solo'), { value: 10, rpe: 9 }, 0), ended: Date.now() }
  assert.equal(review(plan, [], 'solo').plan, undefined)
  assert.equal(review(plan, [{ ...h, follow: 5 }], 'solo').plan, undefined)
  assert.equal(review(plan, [{ ...h, ended: 0 }], 'solo').plan, undefined)
  const revised = review(plan, [h], 'solo').plan
  assert.equal(revised.ex[0].sets, plan.ex[0].sets - 1)
  assert.equal(plan.ex[0].sets, 3)
})
test('Vínculo y prescripción aprobada obligatorios al empezar', () => {
  assert.throws(() => start({ ...plan, recipient: 'a', expires: '2099-01-01' }, 'patient'))
})
test('La restricción de las piernas deja disponibles solo movimientos de brazos sin banda si faltan materiales', () => {
  const p = template({ ...defaults, equipment: 'Sin material', limit: 'Sin trabajo de piernas' })
  assert.ok(p.ex.every((x) => ['elbow', 'raise', 'reach'].includes(x.id)))
})
