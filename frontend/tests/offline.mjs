import { launch } from './browser.mjs'
import { strict as assert } from 'node:assert'
import { readFile } from 'node:fs/promises'
import { spawnSync } from 'node:child_process'
const browser = await launch()
try {
  const ctx = await browser.newContext()
  const p = await ctx.newPage()
  await p.goto('http://127.0.0.1:47835/')
  p.setDefaultTimeout(4000)
  await p.getByRole('button', { name: 'Entreno por mi cuenta' }).click()
  await p.getByRole('button', { name: 'Probar con un ejemplo' }).click()
  await p.getByLabel('Tu indicación').fill('25 minutos sin impacto')
  await p.getByRole('button', { name: 'Crear borrador' }).click()
  await p.getByRole('button', { name: 'Guardar plan' }).click()
  const prepare = () => p.getByRole('button', { name: 'Preparar para el gimnasio' }).click()
  await prepare()
  await p.getByText('Listo sin conexión').waitFor()
  await p.evaluate(async () => {
    const c = await caches.open((await caches.keys()).find((x) => x.startsWith('opencoach-')))
    await c.put('./icon.svg', new Response('truncated'))
  })
  await ctx.setOffline(true)
  await prepare()
  await p.getByRole('alert').filter({ hasText: 'icon.svg' }).waitFor()
  assert.equal(await p.getByText('Listo sin conexión').count(), 0)
  await ctx.setOffline(false)
  await prepare()
  await p.getByText('Listo sin conexión').waitFor()
  const encoders = spawnSync('ffmpeg', ['-hide_banner', '-encoders'], { encoding: 'utf8', windowsHide: true }).stdout || ''
  const video = encoders.includes('libx264')
    ? ['-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '10']
    : encoders.includes('libopenh264')
      ? ['-c:v', 'libopenh264', '-b:v', '20M']
      : null
  assert.ok(video, 'FFmpeg no tiene un codificador H.264 disponible')
  const clip = spawnSync(
    'ffmpeg',
    [
      '-v',
      'error',
      '-f',
      'lavfi',
      '-i',
      encoders.includes('libx264') ? 'testsrc2=size=640x480:rate=25' : 'testsrc2=size=800x600:rate=25',
      '-t',
      '5',
      ...video,
      '-movflags',
      'frag_keyframe+empty_moov',
      '-f',
      'mp4',
      'pipe:1',
    ],
    { maxBuffer: 16000000, windowsHide: true },
  )
  assert.equal(clip.status, 0, clip.stderr?.toString())
  assert.ok(clip.stdout.length > 2097152)
  await p.evaluate(async (encoded) => {
    const bytes = Uint8Array.from(atob(encoded), (c) => c.charCodeAt(0))
    const c = await caches.open((await caches.keys()).find((x) => x.startsWith('opencoach-')))
    await c.put('./synthetic.mp4', new Response(bytes, { headers: { 'content-type': 'video/mp4' } }))
  }, clip.stdout.toString('base64'))
  await ctx.setOffline(true)
  const res = await p.evaluate(async () => {
    const r = await fetch('./synthetic.mp4', { headers: { range: 'bytes=12-42' } })
    const v = document.createElement('video')
    v.muted = true
    v.src = './synthetic.mp4'
    document.body.append(v)
    await v.play()
    v.currentTime = 2.5
    await new Promise((resolve, reject) => {
      v.onseeked = resolve
      setTimeout(() => reject(Error('seek')), 4000)
    })
    return [r.status, (await r.arrayBuffer()).byteLength, v.currentTime]
  })
  assert.equal(res[0], 206)
  assert.equal(res[1], 31)
  assert.ok(res[2] >= 2.5)
  console.log('OK · detección y reparación de caché, clip sin red, bytes', clip.stdout.length, res)
} finally {
  await browser.close()
}
