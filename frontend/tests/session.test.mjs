import test from 'node:test'
import assert from 'node:assert/strict'
import {
  correct,
  template,
  check,
  start,
  record,
  total,
  review,
  angle,
  answer,
  connect,
} from '../src/lib/plan.js'
const prefs = { minutes: 25, equipment: 'Banda', limit: 'Sin impacto', goal: 'Movilidad y fuerza' }
test('25 minutos, sesión sin progresión y recuperación exacta', () => {
  const plan = template(prefs)
  assert.equal(total(plan), 1500)
  const s = start(plan, 'solo')
  const next = record(s, { value: 6, kg: 0, rpe: 5, pain: 2 }, 0)
  assert.equal(next.events.length, 1)
  const amended = correct(next, { value: 5, kg: 0 })
  assert.equal(amended.events[0].value, 5)
  assert.equal(amended.entries[0].sets[0].sec, 5)
  assert.equal(amended.plan.ex[0].dose, 40)
  assert.equal(amended.corrections[0].value, 6)
  assert.throws(() => correct(next, { value: -4, kg: 0 }))
  assert.equal(next.entries[0].sets[0].done, true)
  assert.equal(s.events.length, 0)
  assert.throws(() => record(next, { value: 6 }, 0))
  assert.deepEqual(JSON.parse(JSON.stringify(next)), next)
  assert.throws(() => review(plan, [next], 'patient'))
})
test('filtros, dosis, permisos y fuentes', () => {
  const p = template(prefs)
  for (const patch of [
    { id: 'jump' },
    { id: 'fake' },
    { unit: 'kg' },
    { dose: 0 },
    { sets: 100 },
    { ref: 'inventada' },
  ]) {
    const bad = { ...p, ex: [{ ...p.ex[0], ...patch }] }
    assert.throws(() => check(bad))
    assert.throws(() => start(bad, 'solo'))
  }
  assert.throws(() => template({ ...prefs, limit: 'Por confirmar' }))
  assert.throws(() => start({ ...p, recipient: 'someone' }, 'solo'))
  assert.throws(() => start({ ...p, recipient: 'someone', expires: '2020-01-01' }, 'patient'))
  assert.throws(() => review({ ...p, recipient: 'someone' }, [], 'solo'))
  assert.throws(() => answer({ ids: ['jump'], ref: 'acsm' }, p, 'solo'))
  assert.throws(() => answer({ ids: ['curl'], ref: 'acsm' }, p, 'patient'))
  assert.throws(() => answer({ ids: ['curl'], ref: 'fake' }, p, 'solo'))
  assert.equal(total(answer({ ids: ['curl'], ref: 'acsm' }, p, 'solo')), 1500)
})
test('ángulo interior y visibilidad', () => {
  for (const a of [0, 45, 90, 180]) {
    const r = (a * Math.PI) / 180
    assert.ok(
      Math.abs(
        angle([
          [100, 0],
          [0, 0],
          [100 * Math.cos(r), 100 * Math.sin(r)],
        ]) - a,
      ) < 0.001,
    )
  }
  assert.throws(() =>
    angle([
      [0, 0],
      [0, 0],
      [20, 0],
    ]),
  )
  assert.throws(() =>
    angle(
      [
        [100, 0],
        [0, 0],
        [20, 0],
      ],
      false,
    ),
  )
})
test('chat compatible solo envía catálogo público, sin secretos persistentes', async () => {
  const cfg = { url: 'https://example.org/v1/', model: 'demo', alias: 'PRIVADO' }
  const result = await connect(cfg, '', 'chat', async (url, o) => {
    assert.equal(url, 'https://example.org/v1/chat/completions')
    assert.ok(!o.body.includes('PRIVADO'))
    return Response.json({ choices: [{ message: { content: '{"ids":["curl"],"ref":"acsm"}' } }] })
  })
  assert.equal(result.ids[0], 'curl')
  for (const status of [401, 429, 503])
    await assert.rejects(
      connect(cfg, '', 'chat', async () => new Response(null, { status })),
      new RegExp(String(status)),
    )
  await assert.rejects(connect(cfg, '', 'chat', async () => Response.json({})))
  await assert.rejects(connect({ ...cfg, url: 'http://example.org' }, '', 'chat'))
})
test('carga observada, repeticiones y corrección conservan objetivo y descanso', () => {
  const p = template(prefs)
  p.ex = [{ ...p.ex.find(x=>x.id==='heel'),kg:5 }]
  const s = start(p,'solo')
  const next = record(s,{value:6,kg:3,rpe:4},0)
  assert.equal(next.events[0].kg,3)
  assert.equal(next.entries[0].sets[0].r,6)
  const amended=correct(next,{value:7,kg:2.5})
  assert.equal(amended.entries[0].sets[0].w,2.5)
  assert.equal(amended.plan.ex[0].kg,5)
  assert.equal(amended.plan.ex[0].dose,10)
  assert.equal(amended.until,next.until)
})
