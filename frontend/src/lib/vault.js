import { idbBackend } from './media-store-idb.js'
import { ensure, uuid } from './plan.js'
import { identity, fingerprint } from './exchange.js'

const db = idbBackend()
const text = new TextEncoder()
const read = (bytes) => JSON.parse(new TextDecoder().decode(bytes))
const random = () => crypto.getRandomValues(new Uint8Array(16))
export const list = async () => {
  ensure(await db.open(), 'Almacenamiento local no disponible. Revisa el espacio libre.')
  return db.all()
}
async function keyFor(pass, salt) {
  ensure(pass.trim().length >= 12, 'Usa una frase local de al menos 12 caracteres.')
  const key = await crypto.subtle.importKey('raw', text.encode(pass), 'PBKDF2', false, ['deriveKey'])
  return crypto.subtle.deriveKey(
    { name: 'PBKDF2', hash: 'SHA-256', salt, iterations: 600000 },
    key,
    { name: 'AES-GCM', length: 256 },
    false,
    ['encrypt', 'decrypt'],
  )
}
export async function create(role, alias, pass, example = false) {
  ensure(alias.trim(), 'Escribe un alias.')
  const keys = await identity(),
    id = await fingerprint(keys.publicKey)
  const meta = { hash: uuid(), alias, role, salt: random(), example }
  const state = {
    schema: 1,
    role,
    id,
    keys,
    history: [],
    measure: [],
    patients: [],
    plans: [],
    reports: [],
    prefs: null,
    plan: null,
  }
  const vault = { meta, state, key: example ? null : await keyFor(pass, meta.salt) }
  await store(vault, state)
  return vault
}
const params = ({ hash, role, iv }) => ({
  name: 'AES-GCM',
  iv,
  additionalData: text.encode(hash + role),
})
export async function store(v, state) {
  const meta = { ...v.meta, iv: random() }
  const bytes = text.encode(JSON.stringify(state))
  const data = v.key ? await crypto.subtle.encrypt(params(meta), v.key, bytes) : bytes
  const save = async () => {
    const current = (await db.all()).find((x) => x.hash === meta.hash)
    ensure(current?.rev === v.meta.rev, 'Otro cambio guardado. Vuelve a abrir el perfil.')
    meta.rev = uuid()
    await db.put(meta, new Blob([data]))
    v.meta = meta
    v.state = state
  }
  if (navigator.locks) await navigator.locks.request(meta.hash, save)
  else await save()
}
export async function unlock(meta, pass) {
  const key = meta.example ? null : await keyFor(pass, meta.salt)
  const data = await (await db.getBlob(meta.hash)).arrayBuffer()
  const state = read(key ? await crypto.subtle.decrypt(params(meta), key, data) : data)
  ensure(
    state.schema === 1 &&
      state.role === meta.role &&
      state.id === (await fingerprint(state.keys.publicKey)),
  )
  return { state, key, meta }
}
export async function prepare() {
  if (window.Capacitor?.isNativePlatform?.()) {
    for (const src of [
      './index.html',
      './icon.svg',
      ...[...document.scripts].map((s) => s.src).filter(Boolean),
    ]) {
      const r = await fetch(src)
      ensure(r.ok && (await r.arrayBuffer()).byteLength, 'Falta ' + src)
    }
    return
  }
  ensure(navigator.serviceWorker, 'Se necesita HTTPS o el iniciador local.')
  const missing = await Promise.race([
    new Promise((resolve, reject) => {
      navigator.serviceWorker.ready
        .then((reg) => {
          const ch = new MessageChannel()
          ch.port1.onmessage = (e) => resolve(e.data)
          reg.active.postMessage('verify', [ch.port2])
        })
        .catch(reject)
    }),
    new Promise((_, reject) =>
      setTimeout(() => reject(Error('No se pudo verificar. Reintenta con red.')), 6000),
    ),
  ])
  ensure(!missing.length, 'Faltan archivos: ' + missing.join(', ') + '. Recarga con red y reintenta.')
  await navigator.storage?.persist?.()
}
