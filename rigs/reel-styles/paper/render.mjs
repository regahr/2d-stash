// node render.mjs --t 2.3 --out still.png      one picture
// node render.mjs --steps                     step-1.png ... step-4.png (the 2.3 s moment)
// node render.mjs --all [--from 0 --to 120]    frames/0000.png ... (30 a second)
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT || 'playwright');
const here = path.dirname(fileURLToPath(import.meta.url));
const a = process.argv.slice(2), opt = (k, d) => (a.includes(k) ? a[a.indexOf(k) + 1] : d);
const browser = await chromium.launch({ headless: true });
try {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('pageerror', (e) => { console.error(e.message); process.exitCode = 1; });
  await page.goto(pathToFileURL(path.join(here, 'scene.html')).href);
  await page.evaluate(() => document.fonts.ready);
  const shot = async (t, out, mode = 0) => { await page.evaluate(([t, m]) => window.draw(t, m), [t, mode]); await page.screenshot({ path: out }); };
  if (a.includes('--all')) {
    fs.mkdirSync(path.join(here, 'frames'), { recursive: true });
    for (let i = +opt('--from', 0); i < +opt('--to', 120); i++) await shot(i / 30, path.join(here, 'frames', String(i).padStart(4, '0') + '.png'));
  } else if (a.includes('--steps')) { for (const n of [1, 2, 3, 4]) await shot(2.3, path.join(here, `step-${n}.png`), n === 4 ? 0 : n); }
  else await shot(+opt('--t', 2.3), path.resolve(opt('--out', path.join(here, 'still.png'))));
} finally { await browser.close(); }
