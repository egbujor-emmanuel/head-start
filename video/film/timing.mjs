// When each word is spoken, in seconds from the start of its clip.
import { readFileSync } from 'node:fs';
const HERE = import.meta.dirname.replaceAll('\\', '/');
export const FPS = 30, LEAD = 0.35, TAIL = 0.5;
const said = (id) => JSON.parse(readFileSync(`${HERE}/voice/${id}.json`, 'utf8')).words;
/** Clips in the order they are shown. `from`/`to` cut a line that runs over two clips, at a word. */
export const CLIPS = {
  opening: { lines: ['s1', 's1b', 's2'] },
  race: { lines: ['s3'], to: 'twenty-four' },
  lanes: { lines: ['s3'], from: 'twenty-four' },
  price: { lines: ['s4'] },
  opponent: { lines: ['s5', 's5b'], extra: 0.5 },
  scout: { lines: ['s6'], extra: 0.3 },
  game: { lines: ['s7'], extra: 3.6 },
  ending: { lines: ['s8'], extra: 1.8 },
};
export const plain = (w) => w.toLowerCase().replace(/[^a-z'-]/g, '');
const EARLY = 0.45;      // a cut lands this long before the word it belongs to
const cutAt = (id, word) => said(id).find(({ w }) => plain(w) === word).s;
export function layout(name) {
  const { lines, from, to, extra = 0 } = CLIPS[name], cues = {}, starts = {};
  let t = LEAD - (from ? LEAD + cutAt(lines[0], from) - EARLY : 0);
  for (const id of lines) { const words = said(id); starts[id] = t; cues[id] = words.map(({ w, s, e }) => ({ w, s: s + t, e: e + t })); t += words.at(-1).e + (id === lines.at(-1) ? TAIL : 0.55); }
  const total = to ? LEAD + cutAt(lines[0], to) - EARLY : t + extra;
  return { cues, starts: from ? {} : starts, total: Math.round(total * FPS) / FPS };
}
export const cuesFor = (name) => layout(name).cues;
