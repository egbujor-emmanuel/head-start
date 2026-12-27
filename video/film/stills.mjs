// node stills.mjs opening 1 4.5 9 ...: draws moments of a film scene and tiles them.
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { chromium } from 'playwright-core';
const [name, ...times] = process.argv.slice(2);
import { cuesFor } from './timing.mjs';
const b = await chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--hide-scrollbars'] });
const p = await b.newPage({ viewport: { width: 1600, height: 900 } });
p.on('pageerror', (e) => console.log('PAGE', e.message)); p.on('console', (m) => m.type() === 'error' && console.log(m.text()));
await p.goto('http://localhost:5411/film/index.html'); await p.waitForFunction(() => window.film);
await p.evaluate(([n, c]) => window.film.load(n, c), [name, cuesFor(name)]);
const files = [];
for (const t of times) { await p.evaluate((x) => { window.film.at(x); return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))); }, +t); const f = `out/still-${files.length}.jpg`; await p.evaluate((x) => window.film.at(x), +t); await p.screenshot({ path: f, type: 'jpeg', quality: 85 }); files.push(f); }
await b.close();
const cols = files.length > 4 ? 3 : 2, w = cols === 3 ? 660 : 960;
execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', 'out/still-%d.jpg', '-frames:v', '1', '-vf', `trim=end_frame=${files.length},scale=${w}:-1,tile=${cols}x${Math.ceil(files.length / cols)}:padding=6`, `out/sheet-${name}.jpg`]);
