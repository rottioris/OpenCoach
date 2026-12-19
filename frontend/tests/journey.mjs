import { launch } from './browser.mjs'
import { strict as assert } from 'node:assert'
import { mkdirSync } from 'node:fs'
import { readFile } from 'node:fs/promises'
import { createServer } from 'node:http'
import { extname, resolve, sep } from 'node:path'
const root = resolve(process.argv[2] || resolve(import.meta.dirname, '..', 'dist'))
const screenshot = resolve(import.meta.dirname, '../../.local/inicio.png')
mkdirSync(resolve(import.meta.dirname, '../../.local'), { recursive: true })
const types = {
  '.png': 'image/png',
  '.js': 'text/javascript',
  '.css': 'text/css',
  '.svg': 'image/svg+xml',
  '.webmanifest': 'application/manifest+json',
  '.html': 'text/html',
}
const server = createServer(async (req, res) => {
  try {
    const f = resolve(root, '.' + (req.url === '/' ? '/index.html' : req.url))
    assert.ok(f.startsWith(root + sep))
    const data = await readFile(f)
    res.writeHead(200, { 'Content-Type': types[extname(f)] })
    res.end(data)
  } catch {
    res.writeHead(404)
    res.end()
  }
})
await readFile(resolve(root, 'index.html'))
await new Promise((r) => server.listen(0, '127.0.0.1', r))
const url = 'http://127.0.0.1:' + server.address().port + '/'
const browser = await launch()
try {
  const ctx = await browser.newContext({ viewport: { width: 414, height: 896 } })
  ctx.setDefaultTimeout(6000)
  let page = await ctx.newPage()
  const click = (name) => page.getByRole('button', { name, exact: true }).click()
  const see = (text) => page.getByText(text, { exact: true }).first().waitFor()
  ctx.on('page', (p) => p.on('pageerror', (err) => console.error(err.message)))
  page.on('pageerror', (err) => console.error(err.message))
  await page.goto(url)
  await see('Bienvenido a OpenCoach')
  await page.screenshot({ path: screenshot })
  await click('Entreno por mi cuenta')
  await click('Probar con un ejemplo')
  await page
    .getByLabel('Tu indicación')
    .fill('Tengo 25 minutos y una banda. Quiero trabajar movilidad y fuerza sin impacto')
  await click('Crear borrador')
  await see('25 min · 5 ejercicios')
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  await click('Guardar plan')
  await click('Preparar para el gimnasio')
  await see('Listo sin conexión')
  await click('Iniciar sesión')
  await page.getByLabel('Molestia (0–10)').fill('2')
  await click('Registrar serie')
  await see('1 serie registrada')
  await page.close()
  server.close()
  await ctx.setOffline(true)
  page = await ctx.newPage()
  await page.goto(url)
  await see('1 serie registrada')
  await see('Pausa')
  await click('Finalizar y guardar')
  await see('Historial')
  await see('Molestia 2/10')
  console.log('OK · 414 px · 25 min · registro, cierre, servidor detenido, sin red, historial')
} finally {
  server.close()
  await browser.close()
}
