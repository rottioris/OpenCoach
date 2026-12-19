import { chromium } from 'playwright'
import { existsSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
import { join } from 'node:path'

function cachedChromium() {
  const cache = process.env.PLAYWRIGHT_BROWSERS_PATH || join(homedir(), '.cache', 'ms-playwright')
  if (!existsSync(cache)) return null
  const dirs = readdirSync(cache).filter((name) => /^chromium-\d+$/.test(name)).sort().reverse()
  for (const dir of dirs) {
    for (const relative of ['chrome-linux64/chrome', 'chrome-linux/chrome']) {
      const path = join(cache, dir, relative)
      if (existsSync(path)) return path
    }
  }
  return null
}

export async function launch(extra = {}) {
  const options = { ...extra }
  if (process.env.OC_PLAYWRIGHT_CHANNEL) options.channel = process.env.OC_PLAYWRIGHT_CHANNEL
  else if (process.env.OC_PLAYWRIGHT_EXECUTABLE) options.executablePath = process.env.OC_PLAYWRIGHT_EXECUTABLE
  else if (process.platform === 'win32') options.channel = 'msedge'
  if (process.getuid?.() === 0) options.args = [...(options.args || []), '--no-sandbox']
  if (options.channel || options.executablePath) return chromium.launch(options)
  try {
    return await chromium.launch(options)
  } catch (error) {
    const executablePath = cachedChromium()
    if (!executablePath) throw error
    return chromium.launch({ ...options, executablePath })
  }
}
