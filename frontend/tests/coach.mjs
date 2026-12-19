import { chromium } from 'playwright'
import { strict as assert } from 'node:assert'
const browser = await chromium.launch({ channel: 'msedge' })
const real = process.argv.includes('--real')
try {
  const page = await browser.newPage()
  page.setDefaultTimeout(real ? 35000 : 5000)
  const click = (name) => page.getByRole('button', { name, exact: true }).click()
  const fill = (name, val) => page.getByLabel(name, { exact: true }).fill(val)
  const see = (text) => page.getByText(text, { exact: true }).first().waitFor()
  const config = () => page.getByText('Ajustes · Coach', { exact: true }).click()
  const requests = []
  if (!real)
    await page.route('https://example.org/v1/**', async (route) => {
      const req = route.request()
      requests.push(req.postData() || '')
      await route.fulfill({
        json: req.url().endsWith('/models')
          ? { data: [{ id: 'qwen-local' }] }
          : { choices: [{ message: { content: '{"ids":["curl"],"ref":"acsm"}' } }] },
        headers: { 'Access-Control-Allow-Origin': '*' },
      })
    })
  await page.goto('http://127.0.0.1:47835/')
  await click('Entreno por mi cuenta')
  await click('Probar con un ejemplo')
  await config()
  await page
    .getByRole('combobox', { name: 'Conexión' })
    .selectOption({ label: real ? 'En este equipo' : 'Mi proveedor' })
  await fill('URL base', real ? 'http://127.0.0.1:47902/v1' : 'https://example.org/v1')
  await fill('ID de modelo', 'qwen-local')
  await click('Consultar modelos')
  await see('1 modelo. Selecciona el ID.')
  await click('Probar conexión')
  await see('Inferencia y JSON válidos. qwen-local')
  await click('Guardar conexión')
  await see('Ajustes guardados sin clave.')
  await page.reload()
  await config()
  assert.equal(await page.getByLabel('ID de modelo', { exact: true }).inputValue(), 'qwen-local')
  await fill('Tu indicación', '25 minutos sin impacto SINTETICO')
  await click('Proponer con IA')
  await see('Propuesta de IA · pendiente de aprobación')
  await click('Guardar plan')
  await config()
  await page.getByRole('combobox', { name: 'Conexión' }).selectOption({ label: 'Continuar sin IA' })
  await click('Guardar conexión')
  await see('Ajustes guardados sin clave.')
  await click('Iniciar sesión')
  await see('Registrar serie')
  assert.ok(requests.every((x) => !x.includes('SINTETICO')))
  console.log(
    real ? 'Inferencia local real' : 'Doble controlado',
    'OK · catálogo, JSON, reinicio, tarjetas, desconexión, sesión',
  )
} finally {
  await browser.close()
}
