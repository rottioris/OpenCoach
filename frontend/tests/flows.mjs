import { chromium } from 'playwright'
import { strict as assert } from 'node:assert'
import { randomUUID } from 'node:crypto'
import { readFile } from 'node:fs/promises'
const browser = await chromium.launch({ channel: 'msedge' })
const url = process.argv[2] || 'http://127.0.0.1:47835/'
const pass = randomUUID()
async function profile(width, role, alias) {
  const ctx = await browser.newContext({ viewport: { width, height: 850 } })
  const page = await ctx.newPage()
  page.setDefaultTimeout(5000)
  page.on('pageerror', (e) => console.error(e.message))
  await page.goto(url)
  const click = (name) => page.getByRole('button', { name, exact: true }).click()
  const field = (label) => page.getByLabel(label, { exact: true })
  const fill = (label, val) => field(label).fill(val)
  const see = (text) => page.getByText(text, { exact: true }).first().waitFor()
  const send = async (label) => {
    const [d] = await Promise.all([page.waitForEvent('download'), click(label)])
    return {
      name: d.suggestedFilename(),
      mimeType: 'application/octet-stream',
      buffer: await readFile(await d.path()),
    }
  }
  const upload = async (label, file) => field(label).setInputFiles(file)
  await click(role)
  await fill('Alias local', alias)
  await fill('Frase de bloqueo', pass)
  await click('Crear perfil')
  await see('Mi huella pública')
  const id = await page.locator('code').first().textContent()
  const link = await send('Descargar ficha pública')
  const pair = async (other) => {
    await upload('Abrir ficha pública', other.link)
    await see(other.id)
    await click('Confirmé por otro canal')
    await field('Frase del archivo').waitFor()
  }
  return { page, click, field, fill, see, send, upload, id, link, pair, ctx }
}
try {
  const a = await profile(390, 'Recibí un plan', 'Prueba A')
  const p = await profile(1200, 'Trabajo con pacientes', 'Profesional')
  await p.fill('Alias nuevo', 'Persona A')
  await p.click('Crear expediente')
  await p.fill('Objetivo', 'Movilidad')
  await p.fill('Notas privadas', 'NOTA PRIVADA')
  await p.fill('Válido hasta', '2099-01-01')
  await p.fill('Instrucciones al paciente', 'Instrucción pública')
  await p.page.getByRole('combobox', { name: 'Restricciones' }).selectOption({ label: 'Sin impacto' })
  await p.click('Guardar ficha')
  await p.see('Ficha guardada.')
  await p.pair(a)
  await a.pair(p)
  await p.click('Editar programa')
  await p.click('Crear borrador')
  await p.click('Guardar plan')
  await p.see('Vista del paciente')
  assert.ok(!(await p.page.locator('body').innerText()).includes('NOTA PRIVADA'))
  await p.fill('Frase del archivo', pass)
  const plan = await p.send('Aprobar, firmar y exportar')
  await p.see('Revisión 1 · 2099-01-01')
  await p.fill('Alias nuevo', 'Persona B')
  await p.click('Crear expediente')
  await p.see('Ficha · Persona B')
  assert.equal(await p.field('Notas privadas').inputValue(), '')
  await p.click('Persona A')
  await a.fill('Frase del archivo', pass)
  await a.upload('Importar plan', plan)
  await a.click('Aceptar archivo')
  await a.click('Preparar para el gimnasio')
  await a.see('Listo sin conexión')
  await a.ctx.setOffline(true)
  await a.click('Iniciar sesión')
  await a.click('Pausar')
  await a.click('Reanudar')
  await a.click('Omitir serie')
  await a.see('1 serie registrada')
  await a.fill('Molestia (0–10)', '3')
  await a.click('Registrar serie')
  await a.see('Pausa')
  await a.click('Finalizar y guardar')
  await a.click('Hoy')
  await a.field('Incluir molestias').check()
  await a.fill('Frase del archivo', pass)
  const report = await a.send('Exportar informe')
  for (const i of [1, 2]) {
    await p.fill('Frase del archivo', pass)
    await p.upload('Importar informe', report)
    await p.click('Aceptar archivo')
    await p.page.getByRole('button', { name: 'Aceptar archivo' }).waitFor({ state: 'hidden' })
    await p.see('Archivo incorporado sin duplicar registros.')
    assert.equal(await p.page.getByText('Informe · Revisión 1', { exact: true }).count(), 1)
  }
  await p.click('Persona B')
  assert.equal(await p.page.getByText('Informe · Revisión 1', { exact: true }).count(), 0)
  await a.click('Archivos')
  await a.fill('Frase del archivo', pass)
  const backup = await a.send('Crear copia cifrada')
  await a.see('Archivo preparado. Compártelo tú por un canal privado.')
  await a.fill('Frase del archivo', pass)
  await a.fill('Huella original para restaurar', a.id)
  await a.upload('Restaurar archivo', backup)
  await a.click('Aceptar archivo')
  await a.see('Archivo incorporado sin duplicar registros.')
  await a.click('Bloquear')
  await a.page.reload()
  await a.click('Prueba A · Recibí un plan')
  await a.fill('Frase de bloqueo', pass)
  await a.click('Desbloquear')
  await a.click('Historial')
  await a.see('Molestia 3/10')
  console.log(
    'OK · dos contextos aislados, dos expedientes, plan, pausa, omisión, informe repetido, copia, bloqueo y reapertura',
  )
} finally {
  await browser.close()
}
