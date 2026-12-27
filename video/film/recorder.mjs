// Films a page one frame at a time, so nothing can lag. Waiting is never filmed.
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { chromium } from 'playwright-core';
import { FPS, layout, plain } from './timing.mjs';

const HERE = import.meta.dirname.replaceAll('\\', '/');
const smooth = (t) => t * t * (3 - 2 * t);

export async function record(id, { width = 1600, height = 900, sharp = 1, pointer = null, prepare = null }, act) {
  const browser = await chromium.launch({ channel: 'chrome', args: ['--use-angle=d3d11', '--enable-gpu', '--hide-scrollbars'] });
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: (1920 * sharp) / width, locale: 'en-GB' });
  await context.addInitScript({ path: `${HERE}/clock.js` });
  if (prepare) await context.addInitScript(prepare);
  const page = await context.newPage(); page.setDefaultTimeout(60_000);
  const bad = []; page.on('pageerror', (e) => bad.push(e.message));
  const { cues, starts, captions, total } = layout(id);
  mkdirSync(`${HERE}/clips`, { recursive: true });
  const ffmpeg = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-vf', `scale=${1920 * sharp}:${1080 * sharp}`, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '13', '-pix_fmt', 'yuv420p', `${HERE}/clips/${id}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] });
  const finished = new Promise((ok, no) => ffmpeg.on('close', (code) => (code === 0 ? ok() : no(new Error(`ffmpeg ended with ${code}`)))));
  const cursor = { x: width * 0.6, y: height * 0.62, press: 0, shown: !!pointer, ...(pointer ?? {}) }, sounds = [], each = [];
  let frames = 0;
  const now = () => frames / FPS;
  const step = async () => { if (cursor.press > 0) cursor.press = Math.min(1, cursor.press + 1 / 14); const said = rec.dark || rec.quiet ? '' : captions.find(({ from, to }) => now() >= from && now() < to)?.text ?? ''; await page.evaluate(([ms, c, text]) => window.__film.step(ms, c, text), [1000 / FPS, rec.scene ? 'scene' : cursor.shown ? { ...cursor } : null, said]); for (const f of each) await f(); };
  const frame = async () => { await step(); if (rec.dark) return; const jpg = await page.screenshot({ type: 'jpeg', quality: 95, animations: 'allow', caret: 'initial' }); if (!ffmpeg.stdin.write(jpg)) await new Promise((r) => ffmpeg.stdin.once('drain', r)); frames += 1; };
  const rec = {
    dark: false, quiet: false, scene: false, zoom: null, page, cues, now, total, cursor, each, frame,
    at(word, nth = 1, line = Object.keys(cues)[0]) { const hit = cues[line].filter(({ w }) => plain(w) === word)[nth - 1]; if (!hit) throw new Error(`${id}: no "${word}" number ${nth}`); return hit.s; },
    async label(n, text) { await page.evaluate((s) => window.__film.label(s), text ? [n, text] : null); },
    async until(time) { while (now() < time - 0.001) await frame(); },
    async skip(seconds) { for (let i = 0; i < seconds * FPS; i += 1) await step(); },
    async spot(target, dx = 0.5, dy = 0.5) { const b = await target.boundingBox(); if (!b) throw new Error(`${id}: nothing to point at`); return { x: b.x + b.width * dx, y: b.y + b.height * dy }; },
    async glide(to, seconds = 0.5) { const from = { x: cursor.x, y: cursor.y }, n = Math.max(1, Math.round(seconds * FPS)); for (let i = 1; i <= n; i += 1) { const k = smooth(i / n); cursor.x = from.x + (to.x - from.x) * k; cursor.y = from.y + (to.y - from.y) * k; await page.mouse.move(cursor.x, cursor.y); await frame(); } },
    async point(target, { dx = 0.5, dy = 0.5, seconds = 0.5 } = {}) { await rec.glide(await rec.spot(target, dx, dy), seconds); },
    async press() { cursor.press = 0.01; rec.sound('click'); await page.mouse.down(); await page.mouse.up(); },
    async click(target, options) { await rec.point(target, options); await rec.press(); },
    sound(name, at = now()) { if (!rec.dark) sounds.push({ at, sound: name }); },
  };
  try { await act(rec); if (now() > total + 0.05) console.log(`${id}: ran ${(now() - total).toFixed(2)} s over`); await rec.until(total); }
  finally { ffmpeg.stdin.end(); await finished.catch(() => undefined); await browser.close(); }
  await finished;
  writeFileSync(`${HERE}/clips/${id}.json`, JSON.stringify({ seconds: now(), starts, sounds, zoom: rec.zoom }, null, 1));
  console.log(`${id}: ${now().toFixed(1)} s${bad.length ? ` PAGE ERRORS ${bad.join(' | ')}` : ''}`);
}
