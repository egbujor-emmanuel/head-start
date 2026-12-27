// Every clip of the film. `node scenes.mjs game scout` films only those.
import { record } from './recorder.mjs';
import { CLIPS } from './timing.mjs';
const SITE = process.env.SITE ?? 'https://head-start-snap.pages.dev/', FILM = 'http://localhost:5411/film/index.html';
const DESK = { width: 1280, height: 720 }, PAGE = { width: 1440, height: 810 };

/** A scene from site/film: it draws itself, moves the pointer and names its own sounds. */
const drawn = (id) => () => record(id, {}, async (rec) => {
  rec.scene = true; rec.quiet = id === 'ending'; // the last card already carries the sentence
  await rec.page.goto(FILM); await rec.page.waitForFunction(() => window.film);
  await rec.page.evaluate(([n, c]) => window.film.load(n, c), [id, rec.cues]);
  for (const { sound, at } of await rec.page.evaluate(() => window.film.sounds)) rec.sound(sound, at);
  await rec.page.evaluate(() => { window.__film.stop(); window.film.play(); });
});
/** Opens the live site with a part's words 40 px from the top, or scrolled by a share of the screen. */
async function open({ page }, part, words = null) {
  await page.goto(SITE, { waitUntil: 'load' }); await page.waitForTimeout(3500);
  await page.evaluate(([id, gap]) => { const e = gap === null ? document.getElementById(id) : document.querySelector(`#${id} .words`); scrollTo({ top: e.getBoundingClientRect().top + scrollY - (gap ?? 0), behavior: 'instant' }); }, [part, words]);
  await page.waitForTimeout(1200);
}
const hold = async ({ page, skip }) => { await page.evaluate(() => window.__film.stop()); await skip(0.4); };
const team = (page, name) => page.getByRole('button', { name, exact: true });
const tag = (page, text) => page.locator('#opponent .tag').filter({ hasText: text });

const live = {
  race: () => // The big yard number painted under the captions is left off the grass here.
    record('race', { ...DESK, prepare: () => { const write = CanvasRenderingContext2D.prototype.fillText; CanvasRenderingContext2D.prototype.fillText = function (text, ...rest) { if (!/^\d+$/.test(text)) write.call(this, text, ...rest); }; } }, async (rec) => {
    const { page } = rec; await open(rec, 'race'); await hold(rec);
    const top = await page.evaluate(() => scrollY), far = await page.evaluate(() => document.getElementById('race').offsetHeight - innerHeight);
    const from = rec.at('race') - 0.2, to = rec.total - 0.1;
    // The page is scrolled by hand speed: slow away, steady, slow to stop.
    const share = (t) => { const v = Math.min(1, Math.max(0, (t - from) / (to - from))); return v * v * (3 - 2 * v) * 0.35 + v * 0.65; };
    await rec.label(2, 'Race each man against himself');
    while (rec.now() < rec.total - 0.001) { await page.evaluate((y) => scrollTo({ top: y, behavior: 'instant' }), top + far * 0.93 * share(rec.now())); await rec.frame(); }
  }),

  opponent: () => record('opponent', { ...PAGE, pointer: { x: 760, y: 640 } }, async (rec) => {
    const { page } = rec; await open(rec, 'opponent', 40); await hold(rec);
    await rec.until(rec.at('one') - 0.1); await rec.label(1, "Pick this week's opponent");
    await rec.until(rec.at('pick') - 0.5); await rec.point(team(page, 'Dallas'), { seconds: 0.9 });
    await rec.until(rec.at('denver') - 0.5); await rec.click(team(page, 'Denver'), { seconds: 0.45, dx: 0.6, dy: 0.65 });
    await rec.until(rec.at('two', 1, 'c2') - 0.1); await rec.label(2, 'Read their habit');
    await rec.until(rec.at('habit', 1, 'c2') - 0.4); await rec.point(page.locator('#opponent li').first(), { dx: 0.4, dy: 0.7, seconds: 0.7 });
    await rec.until(rec.at('other', 1, 'c2') - 0.2); await rec.point(tag(page, 'Others'), { dx: 0.8, dy: 1.1, seconds: 0.7 });
    await rec.until(rec.at('denver', 1, 'c2') - 0.35); await rec.point(tag(page, 'Denver'), { dx: 0.8, dy: 1.1, seconds: 0.6 });
    await rec.until(rec.at('three', 2, 'c2')); await rec.glide({ x: rec.cursor.x + 26, y: rec.cursor.y + 18 }, 0.9);
  }),

  check: () => record('check', { ...PAGE, pointer: { x: 620, y: 420 } }, async (rec) => {
    const { page } = rec; await open(rec, 'opponent', 40); await team(page, 'Denver').click(); await page.waitForTimeout(1500); await hold(rec);
    await rec.until(rec.at('check') - 0.2); await rec.click(page.locator('#opponent .main-button'), { dx: 0.7, dy: 0.7, seconds: 0.7 });
    const t = rec.now(); for (let k = 0; k < 9; k += 1) rec.sound('pop', t + 0.3 + k * 0.07);
    const said = page.locator('#opponent .words p').nth(1);
    await rec.until(rec.at('passed') - 0.4); await rec.point(said, { dx: 0.2, dy: 1.04, seconds: 0.6 });
    await rec.until(rec.at('six')); await rec.label('', 'They called 6 passes in 9');
    await rec.until(rec.at('page') - 0.6); await rec.point(said, { dx: 0.5, dy: 1.04, seconds: 0.7 });
    await rec.label('', 'The page said 6.0'); await rec.until(rec.at('said') + 0.4); await rec.point(tag(page, 'Denver'), { dx: 0.5, dy: 1.2, seconds: 0.9 });
  }),

  scout: () => record('scout', { ...DESK, pointer: { x: 700, y: 560 } }, async (rec) => {
    const { page } = rec; await open(rec, 'scout', 70);
    const slider = page.locator('#scout [role=slider]'); await slider.focus(); await page.keyboard.press('Home'); await page.evaluate(() => document.activeElement.blur()); await page.waitForTimeout(1000); await hold(rec);
    await rec.until(rec.at('one') - 0.7); await rec.point(slider.locator('.size-7'), { seconds: 0.7, dx: 0.6, dy: 0.6 }); await rec.label(1, 'Set how likely a pass was');
    await rec.until(rec.at('set') - 0.05); rec.cursor.press = 0.01; rec.sound('click'); await page.mouse.down();
    const box = await slider.boundingBox(), y = rec.cursor.y; await rec.glide({ x: box.x + box.width * ((89 - 50) / 45), y }, 1.9); await page.mouse.up(); rec.sound('click');
    await rec.until(rec.at('two') - 0.1); await rec.label(2, 'Read how much to take off');
    await rec.until(rec.at('read') - 0.4); await rec.point(page.locator('#scout dd').first(), { dx: 0.42, dy: 0.5, seconds: 0.7 });
    await rec.until(rec.at('off')); await rec.glide({ x: rec.cursor.x + 18, y: rec.cursor.y + 10 }, 0.8);
  }),

  game: () => record('game', { ...DESK, pointer: { x: 330, y: 470 }, prepare: () => { let s = 11; Math.random = () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; } }, async (rec) => {
    const { page } = rec; await open(rec, 'play'); await hold(rec);
    // The first three snaps are played but not filmed, so the clip opens on the fourth.
    rec.dark = true; await rec.point(page.locator('#start'), { seconds: 0.3 }); await rec.press();
    const GUESS = [15, 16, 14], KNOW = [11, 12, 10], state = () => page.evaluate(() => ({ cue: document.getElementById('cue')?.dataset.cue || '', head: document.querySelector('#play h1').textContent, done: !!document.querySelector('[data-gain]') }));
    let g = 0, k = 0;
    for (let n = 0; n < 6; n += 1) {
      let s; const told = async () => /^You know/.test((s = await state()).head);
      while (!/^(You know|Coin flip)/.test((await state()).head)) await rec.frame();
      if (n === 3) rec.dark = false;
      const knows = await told(), box = async (p) => rec.spot(page.locator(`[data-key=${p}]`), p === 'run' ? 0.75 : 0.35, 0.72);
      // Told, he waits on the button. Guessing, he waits between the two.
      const [r, p] = [await box('run'), await box('pass')], goal = knows ? (/pass/.test(s.head) ? p : r) : { x: (r.x + p.x) / 2, y: r.y + 4 };
      const from = { x: rec.cursor.x, y: rec.cursor.y }; let i = 0;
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
for (const id of wanted.length ? wanted : Object.keys(CLIPS)) { const t = Date.now(); await (live[id] ?? drawn(id))(); console.log(`  filmed in ${((Date.now() - t) / 1000).toFixed(0)} s`); }
