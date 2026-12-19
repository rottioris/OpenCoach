import { chromium } from 'playwright'
import { strict as assert } from 'node:assert'
import axe from 'axe-core'
const browser = await chromium.launch({
  channel: 'msedge',
  args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'],
})
try {
  const ctx = await browser.newContext({
    viewport: { width: 320, height: 700 },
    reducedMotion: 'reduce',
  })
  const page = await ctx.newPage()
  const remote = []
  page.on('request', (r) => {
    if (!r.url().startsWith('http://127.0.0.1:47835')) remote.push(r.resourceType())
  })
  page.setDefaultTimeout(4500)
  const click = (name) => page.getByRole('button', { name, exact: true }).click()
  const see = (text) => page.getByText(text, { exact: true }).first().waitFor()
  const audit = async (name) => {
    const issues = await page.evaluate(async () => {
      const res = await window.axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa'] })
      return res.violations.map((v) => [v.id, v.nodes.map((n) => n.target)])
    })
    console.log(name, JSON.stringify(issues).slice(0, 400))
    assert.equal(issues.length, 0)
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true)
  }
  await page.addInitScript(axe.source)
  await page.goto('http://127.0.0.1:47835/')
  await see('Entreno por mi cuenta')
  await audit('Inicio')
  await page.keyboard.press('Tab')
  await page.keyboard.press('Enter')
  await click('Probar con un ejemplo')
  await see('Crear borrador')
  await audit('Edición')
  await click('Evaluación')
  await page.getByText('Cámara experimental', { exact: false }).click()
  await click('Activar cámara local')
  await page.waitForFunction(() => document.querySelector('video').videoWidth)
  await click('Congelar y apagar cámara')
  assert.equal(await page.evaluate(() => document.querySelector('video').srcObject.active), false)
  await page.getByRole('checkbox').check()
  const canvas = page.locator('canvas')
  for (const [x, y] of [
    [30, 30],
    [30, 90],
    [95, 90],
  ])
    await canvas.click({ position: { x, y } })
  assert.equal(await page.getByLabel('Movilidad · Codo 2D').inputValue(), '90')
  await click('Guardar medición')
  await click('Plan')
  await page.getByLabel('Tu indicación').fill('25 minutos sin impacto')
  await click('Crear borrador')
  await click('Guardar plan')
  await click('Iniciar sesión')
  await see('Registrar serie')
  await audit('Entrenamiento')
  await page.evaluate(() => {
    const put = IDBObjectStore.prototype.put
    IDBObjectStore.prototype.put = function (...args) {
      if (args[0].rev) {
        IDBObjectStore.prototype.put = put
        throw new DOMException('quota', 'QuotaExceededError')
      }
      return put.apply(this, args)
    }
  })
  await click('Registrar serie')
  await page.getByRole('alert').waitFor()
  await see('0 series registradas')
  await click('Registrar serie')
  await see('1 serie registrada')
  await page.reload()
  await see('1 serie registrada')
  await click('Editar última serie')
  await page.getByLabel('Segundos', { exact: true }).fill('15')
  await click('Guardar corrección')
  await see('1 serie registrada')
  assert.deepEqual(remote, [])
  console.log('OK · ángulo 2D sintético, cierre de cámara, teclado, cuota y corrección')
} finally {
  await browser.close()
}
