// When each word is spoken and each caption shows, in seconds from the start of its clip.
import { readFileSync } from 'node:fs';
const HERE = import.meta.dirname.replaceAll('\\', '/');
export const FPS = 30, LEAD = 0.35, TAIL = 0.5, GAP = 0.55;
const SWAP = /\{([^=}]+)=([^}]+)\}/g;
/** Every line: the words for the voice, and its captions with how many spoken words each covers. */
export const SCRIPT = Object.fromEntries(readFileSync(`${HERE}/script.txt`, 'utf8').split(/\r?\n/).filter((l) => /^\w+: /.test(l)).map((l) => {
  const [id, text] = [l.slice(0, l.indexOf(':')), l.slice(l.indexOf(':') + 2)], parts = text.split('|');
  return [id, { spoken: parts.map((p) => p.replace(SWAP, '$2')).join(' '), captions: parts.map((p) => ({ text: p.replace(SWAP, '$1'), words: p.replace(SWAP, '$2').trim().split(/\s+/).length })) }];
}));
const said = (id) => JSON.parse(readFileSync(`${HERE}/voice/${id}.json`, 'utf8')).words;
/** Clips in the order they are shown. `from`/`to` cut a line that runs over two clips, at a word. */
export const CLIPS = {
  problem: { lines: ['p1', 'p2'] },
  people: { lines: ['p3'] },
  card2: { lines: [], extra: 1.5 },
  odds: { lines: ['h1'], extra: 0.9 },
  race: { lines: ['h2'], to: 'twenty-four' },
  lanes: { lines: ['h2'], from: 'twenty-four' },
  price: { lines: ['h3'], extra: 0.3 },
  card3: { lines: [], extra: 1.5 },
  opponent: { lines: ['c1', 'c2'] },
  plan: { lines: ['c3'], extra: 0.2 },
  check: { lines: ['c4'], extra: 0.8 },
  card4: { lines: [], extra: 1.5 },
  scout: { lines: ['s1'], extra: 0.3 },
  credit: { lines: ['s2'], extra: 0.6 },
  card5: { lines: [], extra: 1.5 },
  game: { lines: ['t1'], extra: 4.4 },
  ending: { lines: ['t2'], extra: 2.2 },
};
export const plain = (w) => w.toLowerCase().replace(/[^a-z'-]/g, '');
const EARLY = 0.45;      // a cut lands this long before the word it belongs to
export function layout(name) {
  const { lines, from, to, extra = 0 } = CLIPS[name], cues = {}, starts = {}, captions = [];
  if (!lines.length) return { cues, starts, captions, total: extra };
  const cutAt = (word) => said(lines[0]).find(({ w }) => plain(w) === word).s;
  let t = LEAD - (from ? LEAD + cutAt(from) - EARLY : 0);
  for (const id of lines) {
    const words = said(id); starts[id] = t; cues[id] = words.map(({ w, s, e }) => ({ w, s: s + t, e: e + t }));
    let k = 0; const caps = SCRIPT[id].captions.map(({ text, words: n }) => { const c = { text, from: cues[id][k].s - 0.06, to: cues[id][k + n - 1].e + 0.3 }; k += n; return c; });
    if (k !== words.length) throw new Error(`${id}: captions cover ${k} words, the voice has ${words.length}`);
    caps.forEach((c, i) => { if (caps[i + 1]) c.to = Math.min(c.to, caps[i + 1].from); }); captions.push(...caps);
    t += words.at(-1).e + (id === lines.at(-1) ? TAIL : GAP);
  }
  const total = to ? LEAD + cutAt(to) - EARLY : t + extra;
  return { cues, starts: from ? {} : starts, captions, total: Math.round(total * FPS) / FPS };
}
export const cuesFor = (name) => layout(name).cues;
if (process.argv[1]?.endsWith('timing.mjs')) { let s = 0; for (const k in CLIPS) { const l = layout(k); console.log(k.padEnd(9), s.toFixed(1).padStart(6), l.total.toFixed(2), l.captions.map((c) => c.text).join(' | ')); s += l.total; } console.log('total', s.toFixed(1)); }

