import test from 'node:test'
import assert from 'node:assert/strict'
import {
  createCipheriv,
  createDecipheriv,
  createHash,
  createPublicKey,
  pbkdf2Sync,
  randomBytes,
  verify,
} from 'node:crypto'
import { identity, fingerprint, open, seal, merge, MAX_BYTES, vigente } from '../src/lib/exchange.js'

const emisor = await identity()
const otro = await identity()
const huella = await fingerprint(emisor.publicKey)
const frase = 'Ejemplo sintético de prueba 123'
const plan = {
  id: 'plan-1',
  recipient: 'persona-B',
  revision: 1,
  expires: '2099-01-01',
  dosis: { kg: 5 },
}
const recibir = (text) => open(text, 'plan', frase, huella, plan.recipient)

test('clave pública del RFC 7515 A.3 con huella RFC 7638 calculada en Python', async () => {
  const jwk = {
    kty: 'EC',
    crv: 'P-256',
    x: 'f83OJ3D2xF1Bg8vub9tLe1gHMzV76e8Tus9uPHvRVEU',
    y: 'x_FEzRu9m36HLN_tue659LNpXW6pCyStikYjKIWI5a0',
  }
  assert.equal(await fingerprint(jwk), 'oKIywvGUpTVTyxMQ3bwIIeQUudfr_CkLMjCE19ECD-U')
})

test('identidad independiente y huella JWK reproducible sin metadatos locales', async () => {
  const { crv, kty, x, y } = emisor.publicKey
  const digest = createHash('sha256').update(JSON.stringify({ crv, kty, x, y })).digest('base64url')
  assert.equal(huella, digest)
  assert.notEqual(huella, await fingerprint(otro.publicKey))
  await assert.rejects(fingerprint(emisor.privateKey))
})

test('plan, informe y copia privada se abren, sin duplicar ni revelar el contenido en claro', async () => {
  for (const type of ['plan', 'report', 'backup']) {
    const file = await seal(type, plan, frase, emisor)
    assert.ok(!file.includes(plan.recipient) && !file.includes(emisor.privateKey.d))
    assert.notEqual(file, await seal(type, plan, frase, emisor))
    const accepted = await open(file, type, frase, huella, plan.recipient)
    assert.deepEqual(accepted, plan)
    assert.throws(() => {
      accepted.dosis.kg = 17
    }, TypeError)
    const history = merge([], accepted)
    assert.equal(merge(history, plan), history)
    assert.deepEqual(history, [plan])
  }
})

test('frase, huella, tipo y destinatario se verifican por separado', async () => {
  const file = await seal('plan', plan, frase, emisor)
  await assert.rejects(open(file, 'plan', frase + 'x', huella, plan.recipient))
  await assert.rejects(open(file, 'plan', frase, '', plan.recipient))
  await assert.rejects(open(file, 'report', frase, huella, plan.recipient))
  await assert.rejects(open(file, 'plan', frase, huella, 'persona-A'))
  await assert.rejects(recibir(await seal('plan', plan, frase, otro)))
  await assert.rejects(recibir(file.slice(0, -5)))
  await assert.rejects(recibir('x'.repeat(MAX_BYTES + 1)), /tamaño/i)
})

test('Node clásico comprueba la firma y Web Crypto rechaza una dosis editada después de firmar', async () => {
  const file = await seal('plan', plan, frase, emisor)
  const [prefix, salt, nonce, body] = file.split('.')
  const decoded = (s) => Buffer.from(s, 'base64url')
  const key = pbkdf2Sync(frase, decoded(salt), 600000, 32, 'sha256')
  const aad = Buffer.from([prefix, salt, nonce].join('.'))
  const encrypted = decoded(body)
  const reader = createDecipheriv('aes-256-gcm', key, decoded(nonce)).setAAD(aad)
  reader.setAuthTag(encrypted.subarray(-16))
  const packet = JSON.parse(Buffer.concat([reader.update(encrypted.subarray(0, -16)), reader.final()]))
  assert.ok(!Object.hasOwn(packet.publicKey, 'd'))
  const publicKey = createPublicKey({ key: packet.publicKey, format: 'jwk' })
  assert.ok(
    verify(
      'sha256',
      Buffer.from(packet.message),
      { key: publicKey, dsaEncoding: 'ieee-p1363' },
      decoded(packet.signature),
    ),
  )
  packet.message = packet.message.replace('"kg":5', '"kg":8')
  const iv = randomBytes(12)
  const header = Buffer.from([prefix, salt, iv.toString('base64url')].join('.'))
  const writer = createCipheriv('aes-256-gcm', key, iv).setAAD(header)
  const changed = Buffer.concat([
    writer.update(JSON.stringify(packet)),
    writer.final(),
    writer.getAuthTag(),
  ])
  await assert.rejects(recibir(header + '.' + changed.toString('base64url')), /firma/i)
})

test('vigencia, campos prohibidos y límites de formato antes de firmar', async () => {
  assert.equal(vigente('2000-01-01'), false)
  assert.equal(vigente('2099-02-30'), false)
  assert.equal(vigente('2099-01-01'), true)
  for (const bad of [
    { expires: '2000-01-01' },
    { revision: 0 },
    { id: '' },
    { recipient: 1 },
    { data: emisor },
    { leaked: emisor.privateKey },
    { password: frase },
  ]) {
    await assert.rejects(seal('plan', { ...plan, ...bad }, frase, emisor))
  }
  await assert.rejects(seal('plan', plan, 'corta', emisor))
  await assert.rejects(seal('otro', plan, frase, emisor))
})

test('historial inmutable ante correcciones, conflicto de contenido, destinatario y revisión anterior', () => {
  const pending = structuredClone(plan)
  const initial = merge([], pending)
  pending.dosis.kg = 9
  assert.deepEqual(initial, [plan])
  assert.throws(() => merge(initial, pending), /conflicto/i)
  const next = { ...pending, revision: 2 }
  assert.throws(() => merge(initial, { ...next, recipient: 'persona-A' }), /destinatario/i)
  const revised = merge(initial, next)
  assert.throws(() => merge(revised, plan), /anterior/i)
  assert.deepEqual(revised, [plan, next])
  assert.deepEqual(initial, [plan])
})
