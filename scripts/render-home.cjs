// Keep the Chinese page usable without JavaScript. Render the same components used by the language switch.
const fs = require('node:fs')
const path = require('node:path')
const root = path.resolve(__dirname, '..')
const js = fs.readFileSync(path.join(root, 'static/identity/home.js'), 'utf8')
const marker = 'function showLanguage('
if (!js.includes(marker)) throw Error('Missing end of homepage components')
const front = require('node:vm').runInNewContext(js.split(marker)[0] + '\nfront()', {})
const before = '<div id="brief"'
if (front.split(before).length !== 2) throw Error('Missing or repeated updates insertion point')
const html = front.replace(before, '{{ partial "latest.html" . }}'+before)
const out = '<div class="eOuter"><div id="eHome" lang="zh-Hant" class="B">'+html+'</div></div>\n<script src="/identity/home.js?v=20270102b"></script>\n'
const partial = path.join(root, 'layouts/partials/e-home.html')
if (process.argv.includes('--check')) {
  if (fs.readFileSync(partial,'utf8') !== out) throw Error('Stale partial. Run node scripts/render-home.cjs')
} else fs.writeFileSync(partial, out)
