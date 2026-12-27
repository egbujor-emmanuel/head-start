// Joins the clips and lays the voice and clicks on their frames. No music. `node cut.mjs --sound` only mixes the sound again.
import { execFileSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { CLIPS, FPS, layout } from './timing.mjs';
const run = (...a) => execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...a], { stdio: 'inherit' });
const clips = Object.keys(CLIPS).map((id) => ({ id, ...JSON.parse(readFileSync(`clips/${id}.json`, 'utf8')), starts: layout(id).starts }));
if (!process.argv.includes('--sound')) {
  for (const { id, zoom } of clips) {
    const v = zoom && `min(1,max(0,(t-${zoom.from})/${zoom.to - zoom.from}))`, z = zoom && `(1+${zoom.by - 1}*${v}*${v}*(3-2*${v}))`;
    const look = zoom ? `scale=w='2*trunc(960*${z})':h='2*trunc(540*${z})':eval=frame:flags=lanczos,crop=1920:1080:0:0` : 'scale=1920:1080';
    run('-i', `clips/${id}.mp4`, '-vf', `${look},setsar=1`, '-r', String(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-an', `out/${id}.mp4`);
  }
  writeFileSync('out/list.txt', clips.map(({ id }) => `file '${id}.mp4'`).join('\n')); run('-f', 'concat', '-i', 'out/list.txt', '-c', 'copy', 'out/picture.mp4');
}
const SFX = { click: ['click-a', 'click-b', 'click-c'], key: ['key'], pop: ['pop'], stamp: ['stamp'] }, LEVEL = { click: 0.5, key: 0.22, pop: 0.32, stamp: 0.35 };
const inputs = [], filters = [];
const place = (file, at, chain = '') => { filters.push(`[${inputs.length}:a]aresample=48000,aformat=channel_layouts=stereo,${chain}adelay=${Math.max(0, Math.round(at * 1000))}:all=1[a${inputs.length}]`); inputs.push(file); };
let start = 0; const chapters = [];
for (const c of clips) {
  chapters.push([c.id, +start.toFixed(2)]);
  for (const [line, at] of Object.entries(c.starts)) place(`voice/${line}.mp3`, start + at);
  c.sounds.forEach(({ at, sound }, i) => place(`sfx/${SFX[sound][i % SFX[sound].length]}.mp3`, start + at, `volume=${LEVEL[sound]},`)); start += c.seconds;
}
run(...inputs.flatMap((f) => ['-i', f]), '-filter_complex', [...filters, `${inputs.map((_, i) => `[a${i}]`).join('')}amix=inputs=${inputs.length}:normalize=0,apad=whole_dur=${start},loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000[mix]`].join(';'), '-map', '[mix]', '-t', String(start), 'out/sound.wav');
run('-i', 'out/picture.mp4', '-i', 'out/sound.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', 'out/head-start.mp4');
console.log(`${Math.floor(start / 60)}:${String(Math.round(start % 60)).padStart(2, '0')}`, JSON.stringify(chapters));
