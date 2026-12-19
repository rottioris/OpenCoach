import { readFileSync, writeFileSync, existsSync } from 'node:fs'
import { createHash } from 'node:crypto'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { lazyAssets, stampSw } from './scripts/sw-stamp.mjs'

let outDir = fileURLToPath(new URL('./dist/', import.meta.url))
let lazy = []
const swStamp = {
  name: 'opengym-sw-stamp',
  apply: 'build',
  configResolved(config) {
    outDir = resolve(config.root, config.build.outDir)
  },
  generateBundle(_, bundle) {
    lazy = lazyAssets(bundle)
  },
  closeBundle() {
    const html = join(outDir, 'index.html'),
      sw = join(outDir, 'sw.js')
    if (!existsSync(html) || !existsSync(sw)) return
    const files = [
      './',
      './index.html',
      './app.webmanifest',
      './icon.svg',
      './icon192.png',
      './icon512.png',
      ...lazy,
    ]
    const hashes = Object.fromEntries(
      files.map((file) => [
        file,
        createHash('sha256')
          .update(readFileSync(file === './' ? html : join(outDir, file)))
          .digest('hex'),
      ]),
    )
    const stamp = createHash('sha256').update(JSON.stringify(hashes)).digest('hex').slice(0, 16)
    writeFileSync(
      sw,
      stampSw(readFileSync(sw, 'utf8'), { stamp, lazy }).replace("'__HASHES__'", JSON.stringify(hashes)),
    )
  },
}

export default defineConfig({
  plugins: [react(), swStamp],
  base: './',
  server: { host: '127.0.0.1' },
  build: { target: ['safari15', 'chrome100', 'firefox100', 'edge100'] },
})
