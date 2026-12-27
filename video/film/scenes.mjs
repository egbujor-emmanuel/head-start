// Every clip of the film. `node scenes.mjs game scout` films only those.
import { record } from './recorder.mjs';
const SITE = process.env.SITE ?? 'https://head-start-snap.pages.dev/', FILM = 'http://localhost:5411/film/index.html';

const drawn = (id, extra = {}, act = null) => () => record(id, extra, async (rec) => {
  await rec.page.goto(FILM); await rec.page.waitForFunction(() => window.film);
  await rec.page.evaluate(([n, c]) => window.film.load(n, c), [id, rec.cues]);
  await rec.page.evaluate(() => { window.__film.stop(); window.film.play(); });
  if (act) await act(rec);
});
/** Opens the live site, waits for the field, and stops the clock on the part we want. */
async function open({ page, skip }, part, share = 0) {
  await page.goto(SITE, { waitUntil: 'load' }); await page.waitForTimeout(3500);
  await page.evaluate(([id, s]) => { const e = document.getElementById(id); scrollTo({ top: e.getBoundingClientRect().top + scrollY + s * innerHeight, behavior: 'instant' }); }, [part, share]);
  await page.waitForTimeout(1500); await page.evaluate(() => window.__film.stop()); await skip(0.4);
}
const DESK = { width: 1280, height: 720 };

const scenes = {
  opening: drawn('opening', {}, async (rec) => { rec.sound('pop', rec.at('three')); rec.sound('pop', rec.at('four', 1, 's1b')); }),
  lanes: drawn('lanes', {}, async (rec) => { rec.sound('pop', rec.at('twenty-four')); }),
  price: drawn('price', { pointer: { x: 1180, y: 860, shown: false } }, async (rec) => {
    const { page, cursor } = rec; rec.sound('pop', rec.at('third'));
    await rec.until(rec.at('answer') + 0.3); cursor.shown = true;
    await rec.point(page.locator('#ours'), { seconds: 0.6, dx: 0.6, dy: 0.7 });
    await rec.until(rec.at('nothing') - 0.45); await rec.point(page.locator('#low'), { seconds: 0.5, dx: 0.6, dy: 0.7 });
    await rec.until(rec.at('almost') - 0.3); await rec.point(page.locator('#high'), { seconds: 0.5, dx: 0.6, dy: 0.7 });
  }),
  ending: drawn('ending', {}, async (rec) => { rec.sound('stamp', rec.at('head')); }),

  race: () => record('race', DESK, async (rec) => {
    await open(rec, 'race');
    const { page } = rec, top = await page.evaluate(() => scrollY), far = await page.evaluate(() => document.getElementById('race').offsetHeight - innerHeight);
    const from = rec.at('raced') - 0.1, to = rec.at('second') + 0.2;
    // The page is scrolled by hand speed: slow away, steady, slow to stop.
    const share = (t) => { const v = Math.min(1, Math.max(0, (t - from) / (to - from))); return v * v * (3 - 2 * v) * 0.35 + v * 0.65; };
    while (rec.now() < rec.total - 0.001) { await page.evaluate((y) => scrollTo({ top: y, behavior: 'instant' }), top + (far * 0.93) * share(rec.now())); await rec.frame(); }
  }),

  opponent: () => record('opponent', { width: 1440, height: 810, sharp: 1.5, pointer: { x: 760, y: 700 } }, async (rec) => {
    const { page } = rec;
    await page.goto(SITE, { waitUntil: 'load' }); await page.waitForTimeout(3500);
    await page.evaluate(() => { const e = document.querySelector('#opponent .words'); scrollTo({ top: e.getBoundingClientRect().top + scrollY - 40, behavior: 'instant' }); });
    await page.waitForTimeout(700); await page.getByRole('button', { name: 'Detroit', exact: true }).click(); await page.waitForTimeout(1500);
    await page.evaluate(() => window.__film.stop()); await rec.skip(0.4);
    const tag = (text) => page.locator('#opponent .tag').filter({ hasText: text });
    await rec.until(rec.at('line') - 0.5);
    await rec.point(page.getByRole('button', { name: 'Dallas', exact: true }), { seconds: 0.9 });
    await rec.until(rec.at('carolina') - 0.45); await rec.click(page.getByRole('button', { name: 'Carolina', exact: true }), { seconds: 0.45, dx: 0.6, dy: 0.65 });
    await rec.until(rec.at('first')); await rec.point(page.locator('#opponent li').first(), { dx: 0.4, dy: 0.7, seconds: 0.7 });
    await rec.until(rec.at('other') - 0.2); await rec.point(tag('Others'), { dx: 0.8, dy: 1.1, seconds: 0.7 });
    await rec.until(rec.at('carolina', 2) - 0.35); await rec.point(tag('Carolina'), { dx: 0.8, dy: 1.1, seconds: 0.6 });
    await rec.until(rec.at('see', 1, 's5b') - 0.55); await rec.click(page.locator('#opponent .main-button'), { dx: 0.7, dy: 0.7, seconds: 0.6 });
    const t = rec.now(); [0.32, 0.46, 0.6].forEach((d) => rec.sound('pop', t + d));
    // The picture closes in on the answer, top left, while Lily says how often it holds.
    rec.zoom = { from: rec.at('over', 1, 's5b') - 0.7, to: rec.at('three', 1, 's5b') + 0.5, by: 1.5 };
    const said = page.locator('#opponent .words p').nth(1);
    await rec.until(rec.at('really', 1, 's5b') + 0.2); await rec.point(said, { dx: 0.2, dy: 1.04, seconds: 0.6 });
    await rec.until(rec.at('page', 1, 's5b') - 0.3); await rec.point(said, { dx: 0.47, dy: 1.04, seconds: 0.7 });
    await rec.until(rec.at('situation', 1, 's5b') - 0.5); await rec.point(tag('Others'), { dx: 0.3, dy: 1.2, seconds: 0.8 });
    await rec.until(rec.at('six', 1, 's5b') - 0.5); await rec.point(tag('Carolina'), { dx: 0.35, dy: -0.9, seconds: 0.8 });
  }),

  scout: () => record('scout', { ...DESK, pointer: { x: 700, y: 560 } }, async (rec) => {
    const { page } = rec;
    await page.goto(SITE, { waitUntil: 'load' }); await page.waitForTimeout(3500);
    await page.evaluate(() => { const e = document.querySelector('#scout .words'); scrollTo({ top: e.getBoundingClientRect().top + scrollY - 70, behavior: 'instant' }); });
    await page.waitForTimeout(700); const slider = page.locator('#scout [role=slider]'); await slider.focus(); await page.keyboard.press('Home'); await page.evaluate(() => document.activeElement.blur()); await page.waitForTimeout(1200);
    await page.evaluate(() => window.__film.stop()); await rec.skip(0.4);
    const knob = slider.locator('.size-7'); await rec.point(knob, { seconds: 0.7, dx: 0.6, dy: 0.6 });
    await rec.until(rec.at('sets') - 0.05); rec.cursor.press = 0.01; rec.sound('click'); await page.mouse.down();
    const box = await slider.boundingBox(), y = rec.cursor.y; await rec.glide({ x: box.x + box.width * ((89 - 50) / 45), y }, 2.0); await page.mouse.up(); rec.sound('click');
    await rec.until(rec.at('how') - 0.1); await rec.point(page.locator('#scout dd').first(), { dx: 0.42, dy: 0.5, seconds: 0.7 });
    await rec.until(rec.at('take') - 0.2); await rec.point(page.locator('#scout dd').nth(1), { dx: 0.42, dy: 0.5, seconds: 0.7 });
    await rec.until(rec.at('crediting') - 0.3); await rec.glide({ x: 1075, y: 300 }, 0.9);
  }),

  game: () => record('game', { ...DESK, pointer: { x: 330, y: 470 }, prepare: () => { let s = 11; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; } }, async (rec) => {
    const { page } = rec; await open(rec, 'play');
    // The first three snaps are played but not filmed, so the clip opens on the fourth.
    rec.dark = true; await rec.point(page.locator('#start'), { seconds: 0.3 }); await rec.press();
    const GUESS = [15, 16, 14], KNOW = [11, 12, 10], state = () => page.evaluate(() => ({ cue: document.getElementById('cue')?.dataset.cue || '', head: document.querySelector('#play h1').textContent, done: !!document.querySelector('[data-gain]') }));
    let g = 0, k = 0, shown = 6;
    for (let n = 0; n < shown; n += 1) {
      let s; const told = async () => /^You know/.test((s = await state()).head);
      while (!/^(You know|Coin flip)/.test((await state()).head)) await rec.frame();
      if (n === 3) rec.dark = false;
      const knows = await told(), box = async (p) => rec.spot(page.locator(`[data-key=${p}]`), p === 'run' ? 0.75 : 0.35, 0.72);
      // Told, he waits on the button. Guessing, he waits between the two.
      const [r, p] = [await box('run'), await box('pass')], wait = knows ? (/pass/.test(s.head) ? p : r) : { x: (r.x + p.x) / 2, y: r.y + 4 };
      const goal = wait, from = { x: rec.cursor.x, y: rec.cursor.y }; let i = 0;
      while (!(s = await state()).cue) { i += 1; const v = Math.min(1, i / 11), e = v * v * (3 - 2 * v); rec.cursor.x = from.x + (goal.x - from.x) * e; rec.cursor.y = from.y + (goal.y - from.y) * e; await page.mouse.move(rec.cursor.x, rec.cursor.y); await rec.frame(); }
      const late = knows ? KNOW[k++] : GUESS[g++], aim = s.cue === 'pass' ? p : r;
      if (knows) for (let j = 0; j < late; j += 1) await rec.frame(); else { for (let j = 0; j < late - 7; j += 1) await rec.frame(); await rec.glide(aim, 7 / 30); }
      await rec.press(); await rec.frame();
      console.log(n + 1, s.cue, knows ? 'told' : 'guess', (await state()).head, 'at', rec.now().toFixed(2));
    }
    while (!(await state()).done) await rec.frame();
    console.log('result at', rec.now().toFixed(2), (await state()).head);
    await rec.glide({ x: 560, y: 600 }, 0.6);
  }),
};
const wanted = process.argv.slice(2);
for (const [id, film] of Object.entries(scenes)) if (!wanted.length || wanted.includes(id)) { const t = Date.now(); await film(); console.log(`  filmed in ${((Date.now() - t) / 1000).toFixed(0)} s`); }
