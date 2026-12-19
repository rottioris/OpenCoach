// Formato y límites en docs/formatos/archivo.md. Solo datos, sin transporte ni almacenamiento.
export const MAX_BYTES = 4 * 1024 * 1024
const curve = { name: 'ECDSA', namedCurve: 'P-256' }
const signing = { name: curve.name, hash: 'SHA-256' }
const utf8 = new TextEncoder()
const badFile = 'Archivo inválido o frase incorrecta.'
const types = ['plan', 'report', 'backup']

function requireValid(ok, message = badFile) {
  if (!ok) throw new Error(message)
}

function encode(bytes) {
  let binary = ''
  for (let i = 0; i < bytes.length; i += 8192) {
    binary += String.fromCharCode(...bytes.subarray(i, i + 8192))
  }
  return btoa(binary).replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '')
}

function decode(value) {
  requireValid(typeof value === 'string' && /^[A-Za-z0-9_-]+$/.test(value))
  const bytes = Uint8Array.from(atob(value.replaceAll('-', '+').replaceAll('_', '/')), c => c.charCodeAt(0))
  requireValid(encode(bytes) === value)
  return bytes
}

export async function identity() {
  const pair = await crypto.subtle.generateKey(curve, true, ['sign', 'verify'])
  return {
    publicKey: await crypto.subtle.exportKey('jwk', pair.publicKey),
    privateKey: await crypto.subtle.exportKey('jwk', pair.privateKey)
  }
}

function publicFields({ crv, kty, x, y, d }) {
  requireValid(crv === curve.namedCurve && kty === 'EC' && d === undefined)
  requireValid(decode(x).length === 32 && decode(y).length === 32)
  return { crv, kty, x, y }
}

export async function fingerprint(publicKey) {
  const jwk = utf8.encode(JSON.stringify(publicFields(publicKey)))
  return encode(new Uint8Array(await crypto.subtle.digest('SHA-256', jwk)))
}

function random(length) {
  return encode(crypto.getRandomValues(new Uint8Array(length)))
}

async function cipher(header, password) {
  requireValid(typeof password === 'string' && password.trim().length >= 12 && password.length <= 512,
    'Usa una frase robusta de 12 a 512 caracteres.')
  const [version, salt, nonce] = header
  requireValid(version === 'OC1' && salt.length === 22 && nonce.length === 16)
  const algorithm = { name: 'AES-GCM', iv: decode(nonce), additionalData: utf8.encode(header.join('.')) }
  const source = await crypto.subtle.importKey('raw', utf8.encode(password), 'PBKDF2', false, ['deriveKey'])
  const key = await crypto.subtle.deriveKey({
    name: 'PBKDF2', iterations: 600000, hash: 'SHA-256', salt: decode(salt)
  }, source, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt'])
  return { algorithm, key }
}

export function vigente(date) {
  if (typeof date !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(date)) return false
  const parsed = new Date(date)
  return Number.isFinite(parsed.getTime()) && parsed.toISOString().startsWith(date) &&
    date >= new Date().toISOString().slice(0, 10)
}

function snapshot(data, depth = 0) {
  requireValid(depth <= 32)
  if (data === null || typeof data !== 'object') return data
  requireValid(!(data.kty && ('d' in data || 'k' in data)))
  for (const [key, value] of Object.entries(data)) {
    requireValid(!/^(?:__proto__|constructor|prototype|password|privateKey|apiKey|secret|token)$/i.test(key))
    snapshot(value, depth + 1)
  }
  return Object.freeze(data)
}

function revision(payload) {
  const { id, recipient, revision, expires } = payload
  for (const value of [id, recipient]) {
    requireValid(typeof value === 'string' && /^[A-Za-z0-9_.:-]{1,128}$/.test(value))
  }
  requireValid(Number.isSafeInteger(revision) && revision > 0)
  requireValid(vigente(expires), 'Vigencia inválida o vencida. Solicita otra revisión.')
  return snapshot(payload)
}

function size(text) {
  requireValid(typeof text === 'string' && text.length <= MAX_BYTES, 'El tamaño máximo es 4 MiB.')
}

export async function seal(type, payload, password, keys) {
  requireValid(types.includes(type))
  const message = JSON.stringify({ version: 1, type, payload })
  size(message)
  revision(JSON.parse(message).payload)
  const publicKey = publicFields(keys.publicKey)
  const privateKey = await crypto.subtle.importKey('jwk', keys.privateKey, curve, false, ['sign'])
  const signature = encode(new Uint8Array(await crypto.subtle.sign(signing, privateKey, utf8.encode(message))))
  const packet = utf8.encode(JSON.stringify({ publicKey, message, signature }))
  const header = ['OC1', random(16), random(12)]
  const { algorithm, key } = await cipher(header, password)
  const ciphertext = await crypto.subtle.encrypt(algorithm, key, packet)
  const text = [...header, encode(new Uint8Array(ciphertext))].join('.')
  size(text)
  return text
}

async function decrypt(text, password) {
  try {
    const fields = text.split('.', 5)
    requireValid(fields.length === 4)
    const ciphertext = decode(fields.pop())
    const { algorithm, key } = await cipher(fields, password)
    const packet = await crypto.subtle.decrypt(algorithm, key, ciphertext)
    return JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(packet))
  } catch {
    throw new Error(badFile)
  }
}

export async function open(text, type, password, trustedFingerprint, recipientId) {
  size(text)
  requireValid(types.includes(type))
  const { publicKey, message, signature } = await decrypt(text, password)
  requireValid(await fingerprint(publicKey) === trustedFingerprint, 'Huella sin confirmar o emisor distinto.')
  const key = await crypto.subtle.importKey('jwk', publicFields(publicKey), curve, false, ['verify'])
  requireValid(await crypto.subtle.verify(signing, key, decode(signature), utf8.encode(message)), 'Firma inválida.')
  const data = JSON.parse(message)
  requireValid(JSON.stringify(data) === message && data.version === 1 && data.type === type)
  requireValid(data.payload.recipient === recipientId, 'Destinatario incorrecto.')
  return revision(data.payload)
}

export function merge(records, payload) {
  const next = revision(JSON.parse(JSON.stringify(payload)))
  const related = records.filter(record => record.id === next.id)
  for (const saved of related) {
    requireValid(saved.recipient === next.recipient, 'Conflicto de destinatario.')
    requireValid(saved.revision <= next.revision, 'Revisión anterior.')
  }
  const current = related.find(record => record.revision === next.revision)
  if (!current) return Object.freeze([...records, next])
  requireValid(JSON.stringify(current) === JSON.stringify(next), 'Conflicto de contenido.')
  return records
}
