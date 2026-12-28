// Pictures, clips and speed numbers of a page, made on the graphics card (through gpuq). Usable from EVERY computer:
//   node shot.mjs still PAGE.html OUT_DIR 12,45.5,90 [1280x720]        one JPEG per time
//   node shot.mjs video PAGE.html OUT.mp4 40-55 [24] [1280x720] [sound.wav]
//   node shot.mjs speed PAGE.html 10,60,95,130 [1920x1080]             ms per frame, triangles, draw calls
// The page must define window.renderAt(t) (may be async). It may set window.READY=false while loading, window.RENDERER=its THREE renderer.
// Add ?a=b to PAGE.html to pass a query. Only paths under /home/agent/team work. Keep clips short: the card is shared by nine.
import { mkdirSync, writeFileSync, renameSync, readFileSync, existsSync, unlinkSync } from 'node:fs'; import { join, resolve, dirname } from 'node:path'; import { hostname } from 'node:os';
const Q = process.env.GPUQ || '/home/agent/team/gpuq'; mkdirSync(Q, { recursive: true }); const [kind, pg, ...a] = process.argv.slice(2); const [file, qs] = (pg || '').split('?');
if (!['still', 'video', 'speed'].includes(kind) || !file) { console.log(readFileSync(new URL(import.meta.url), 'utf8').split('\n').slice(0, 7).join('\n')); process.exit(1); }
const size = s => (s || '').split('x').map(Number), j = { kind, page: resolve(file), query: qs ? '?' + qs : '', who: hostname() };
if (kind === 'still') { j.out = resolve(a[0]); mkdirSync(j.out, { recursive: true }); j.t = a[1].split(',').map(Number); [j.w, j.h] = size(a[2] || '1280x720'); }
if (kind === 'video') { j.out = resolve(a[0]); mkdirSync(dirname(j.out), { recursive: true }); [j.t0, j.t1] = a[1].split('-').map(Number); j.fps = +(a[2] || 24); [j.w, j.h] = size(a[3] || '1280x720'); if (a[4]) j.wav = resolve(a[4]); }
if (kind === 'speed') { j.t = a[0].split(',').map(Number); [j.w, j.h] = size(a[1] || '1920x1080'); }
const n = `${Date.now()}-${Math.random().toString(36).slice(2, 7)}`; writeFileSync(join(Q, n + '.new'), JSON.stringify(j)); renameSync(join(Q, n + '.new'), join(Q, n + '.job'));
const d = join(Q, n + '.done'); for (let i = 0; !existsSync(d); i++) { if (i === 40 && existsSync(join(Q, n + '.job'))) console.log('waiting for the GPU queue...'); await new Promise(r => setTimeout(r, 250)); }
const r = JSON.parse(readFileSync(d, 'utf8')); unlinkSync(d); if (r.speed) { console.table(r.speed); delete r.speed; } console.log(JSON.stringify(r, null, 1)); process.exit(r.error ? 1 : 0);
