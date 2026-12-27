// Records every line of script.txt with Lily, two at a time. Lines already recorded are kept.
import { execFile } from 'node:child_process';
import { existsSync } from 'node:fs';
import { SCRIPT } from './timing.mjs';
const LILY = 'pFZP5JQG7iQjIQuC4Bku', jobs = Object.entries(SCRIPT).filter(([id]) => !existsSync(`voice/${id}.mp3`));
const one = async () => { for (let j = jobs.shift(); j; j = jobs.shift()) await new Promise((done) => execFile('node', ['tts.mjs', LILY, `voice/${j[0]}`, j[1].spoken], (e, out, err) => { console.log((out || err || String(e)).trim()); done(); })); };
await Promise.all([one(), one()]);
