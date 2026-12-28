// THE GPU QUEUE. Runs ONLY on the GPU computer, started once: node /home/agent/team/input/tools/gpuq.mjs
// Everybody else uses shot.mjs, which puts a job here and waits. Pictures and videos run side by side, a speed test runs alone.
import { browser } from './gpu.mjs'; import { spawn } from 'node:child_process'; import { mkdirSync, readdirSync, readFileSync, writeFileSync, renameSync, statSync, unlinkSync } from 'node:fs'; import { join } from 'node:path';
const Q = process.env.GPUQ || '/home/agent/team/gpuq'; mkdirSync(Q, { recursive: true }); for (const f of readdirSync(Q)) if (f.endsWith('.run')) renameSync(join(Q, f), join(Q, f.replace(/run$/, 'job')));
const GRAB = `window.__grab=async(t,q)=>{await window.renderAt(t);const c=document.querySelector('#stage canvas')||document.querySelector('canvas');const o=window.__o||(window.__o=document.createElement('canvas'));o.width=innerWidth;o.height=innerHeight;const x=o.getContext('2d');x.drawImage(c,0,0,o.width,o.height);const f=document.getElementById('fade'),k=f?+getComputedStyle(f).opacity:0;if(k>0){x.fillStyle=getComputedStyle(f).backgroundColor;x.globalAlpha=k;x.fillRect(0,0,o.width,o.height);x.globalAlpha=1}return o.toDataURL('image/jpeg',q).slice(23)}`;
let B = null; const lanes = { still: null, video: null, speed: null }; const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
async function open(j) { if (!B || B.dead()) B = await browser(); const p = await B.page(j.page, j.w, j.h, j.query || '?rec=1'); for (let i = 0; ; i++) { if (await p.ev(`typeof window.renderAt==='function'&&!(window.READY===false)`)) break; if (i > 480) throw new Error('window.renderAt never appeared. ' + p.errors.slice(0, 5).join(' | ')); await new Promise(r => setTimeout(r, 250)); } await p.ev(GRAB); return p; }
async function run(j) {
  const s = Date.now(), res = { files: [] }, p = await open(j);
  try {
    if (j.kind === 'still') for (const t of j.t) { const f = `${j.out}/t${(+t).toFixed(2).padStart(6, '0')}.jpg`; writeFileSync(f, Buffer.from(await p.ev(`window.__grab(${+t},.92)`), 'base64')); res.files.push(f); }
    if (j.kind === 'video') {
      const f = j.out.endsWith('.mp4') ? j.out : j.out + '/clip.mp4', n = Math.round((j.t1 - j.t0) * j.fps);
      const a = ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', j.fps, '-i', '-', ...(j.wav ? ['-ss', j.t0, '-i', j.wav, '-c:a', 'aac', '-b:a', '192k', '-shortest'] : []), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', j.crf || 21, '-vf', 'scale=in_range=pc:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', f].map(String);
      const ff = spawn('ffmpeg', a, { stdio: ['pipe', 'ignore', 'pipe'] }); let e = ''; ff.stderr.on('data', d => e += d); ff.stdin.on('error', () => {}); const end = new Promise(r => ff.on('close', r));
      for (let i = 0; i < n; i++) { const d = Buffer.from(await p.ev(`window.__grab(${j.t0 + i / j.fps},.92)`), 'base64'); if (!ff.stdin.write(d)) await Promise.race([new Promise(r => ff.stdin.once('drain', r)), end]); }
      ff.stdin.end(); if (await end) throw new Error('ffmpeg: ' + e.slice(0, 400)); res.files.push(f); res.frames = n;
    }
    if (j.kind === 'speed') { // real cost of a frame at each time: 30 frames 1/60 s apart, finished on the card (readPixels)
      res.speed = await p.ev(`(async()=>{const c=document.querySelector('#stage canvas')||document.querySelector('canvas'),g=c.getContext('webgl2'),b=new Uint8Array(4),out=[];for(const t of ${JSON.stringify(j.t)}){await window.renderAt(t);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,b);const a=[];for(let i=0;i<30;i++){const s=performance.now();await window.renderAt(t+i/60);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,b);a.push(performance.now()-s)}a.sort((x,y)=>x-y);const m=window.RENDERER&&window.RENDERER.info?window.RENDERER.info.render:null;out.push({t,ms:+a[15].toFixed(1),worst:+a[29].toFixed(1),fps:Math.round(1000/a[15]),...(m?{triangles:m.triangles,calls:m.calls}:{})})}return out})()`);
    }
    res.errors = [...new Set(p.errors)].slice(0, 10); res.seconds = +((Date.now() - s) / 1000).toFixed(1); return res;
  } finally { await p.close(); }
}
const kindOf = f => { try { return JSON.parse(readFileSync(join(Q, f), 'utf8')); } catch { return null; } };
log('GPU queue is running on', Q);
for (;;) {
  const jobs = readdirSync(Q).filter(f => f.endsWith('.job')).map(f => [f, statSync(join(Q, f), { throwIfNoEntry: false })?.mtimeMs ?? 0]).sort((a, b) => a[1] - b[1]).map(x => [x[0], kindOf(x[0])]).filter(x => x[1]);
  const speedWaits = jobs.some(x => x[1].kind === 'speed');
  for (const [f, j] of jobs) {
    if (lanes.speed || lanes[j.kind]) continue; if (j.kind === 'speed' ? (lanes.still || lanes.video) : (speedWaits && j.kind === 'still' && !lanes.video)) continue;
    const r = join(Q, f.replace(/job$/, 'run')); renameSync(join(Q, f), r); log('start', j.kind, j.who || '', j.page);
    lanes[j.kind] = run(j).catch(async e => { if (/closed|too long|start/.test(e.message)) { B?.close(); B = null; } return { error: e.message }; }).then(res => { writeFileSync(join(Q, f.replace(/job$/, 'tmp')), JSON.stringify(res)); renameSync(join(Q, f.replace(/job$/, 'tmp')), join(Q, f.replace(/job$/, 'done'))); try { unlinkSync(r); } catch {} log('done', j.kind, j.who || '', res.error || (res.seconds + ' s')); lanes[j.kind] = null; });
  }
  await new Promise(r => setTimeout(r, 300));
}
