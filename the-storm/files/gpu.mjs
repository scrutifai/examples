// Browser on the graphics card, driven over CDP. Only works on the GPU computer. No dependencies (node 22+ or ws fallback).
import { spawn } from 'node:child_process'; import { mkdtempSync, readFileSync, existsSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { pathToFileURL } from 'node:url';
export async function browser(soft = false) {
  const dir = mkdtempSync(join(tmpdir(), 'gpu-'));
  const proc = spawn('chromium', ['--headless=new', '--no-sandbox', '--ignore-gpu-blocklist', '--enable-gpu', ...(soft ? ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] : ['--use-gl=angle', '--use-angle=gl-egl']), '--disable-frame-rate-limit', '--disable-gpu-vsync', '--autoplay-policy=no-user-gesture-required', '--allow-file-access-from-files', '--remote-debugging-port=0', '--user-data-dir=' + dir, 'about:blank'], { stdio: 'ignore' });
  const f = join(dir, 'DevToolsActivePort'); for (let i = 0; !existsSync(f); i++) { if (i > 150) throw new Error('chromium did not start'); await new Promise(r => setTimeout(r, 200)); }
  await new Promise(r => setTimeout(r, 200)); const [port, path] = readFileSync(f, 'utf8').split('\n');
  const ws = new WebSocket(`ws://127.0.0.1:${port}${path}`); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
  let id = 0; const wait = new Map(), on = new Map();
  ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { const w = wait.get(d.id); wait.delete(d.id); d.error ? w[1](new Error(d.error.message)) : w[0](d.result); } else on.get(d.sessionId)?.(d); };
  const dead = () => { for (const w of wait.values()) w[1](new Error('browser closed')); wait.clear(); }; ws.onclose = dead;
  const send = (method, params = {}, sessionId) => new Promise((r, j) => { const i = ++id; wait.set(i, [r, j]); ws.send(JSON.stringify({ id: i, method, params, sessionId })); });
  return { proc, dead: () => ws.readyState !== 1, close: () => { try { proc.kill('SIGKILL'); } catch {} },
    async page(file, w, h, query = '') {
      const { targetId } = await send('Target.createTarget', { url: 'about:blank' }); const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
      const errors = []; on.set(sessionId, d => { if (d.method === 'Runtime.exceptionThrown') errors.push((d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text).slice(0, 400)); if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error') errors.push(d.params.args.map(a => a.value ?? a.description ?? '').join(' ').slice(0, 400)); });
      const s = (m, p) => send(m, p, sessionId); await s('Runtime.enable'); await s('Page.enable'); await s('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
      await s('Page.navigate', { url: pathToFileURL(file).href + query });
      const ev = async (expression, ms = 180000) => { let to; const r = await Promise.race([s('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }), new Promise((_, j) => { to = setTimeout(() => j(new Error('page took too long')), ms); })]).finally(() => clearTimeout(to)); if (r.exceptionDetails) throw new Error((r.exceptionDetails.exception?.description || r.exceptionDetails.text).slice(0, 600)); return r.result.value; };
      return { ev, errors, close: async () => { on.delete(sessionId); await send('Target.closeTarget', { targetId }).catch(() => {}); } };
    } };
}
