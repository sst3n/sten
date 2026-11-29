// Renders every ad HTML file in ads/<product>/ to a PNG next to it.
// Usage: node dropship/ads/render.mjs [product-slug ...]
import { createRequire } from 'node:module';
import { readdir, readFile, stat } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

// require() finds a globally installed Playwright; a plain ESM import does not.
const { chromium } = createRequire(import.meta.url)('playwright');

const adsDir = dirname(fileURLToPath(import.meta.url));

async function productDirs(names) {
  if (names.length) return names.map((n) => join(adsDir, n));
  const entries = await readdir(adsDir, { withFileTypes: true });
  return entries
    .filter((e) => e.isDirectory() && e.name !== 'templates')
    .map((e) => join(adsDir, e.name));
}

function adSize(html, file) {
  const m = html.match(/<meta\s+name="ad-size"\s+content="(\d+)x(\d+)"/i);
  if (!m) throw new Error(`${file}: missing <meta name="ad-size" content="WxH">`);
  return { width: Number(m[1]), height: Number(m[2]) };
}

const dirs = await productDirs(process.argv.slice(2));
const browser = await chromium.launch();
let count = 0;
try {
  for (const dir of dirs) {
    if (!(await stat(dir).catch(() => null))?.isDirectory()) {
      console.error(`skip: ${dir} is not a folder`);
      continue;
    }
    for (const name of (await readdir(dir)).filter((f) => f.endsWith('.html'))) {
      const file = join(dir, name);
      const viewport = adSize(await readFile(file, 'utf8'), file);
      const page = await browser.newPage({ viewport, deviceScaleFactor: 1 });
      await page.goto(pathToFileURL(file).href, { waitUntil: 'networkidle' });
      const out = file.replace(/\.html$/, '.png');
      await page.screenshot({ path: out });
      await page.close();
      console.log(`${out} (${viewport.width}x${viewport.height})`);
      count++;
    }
  }
} finally {
  await browser.close();
}
console.log(`rendered ${count} ad(s)`);
