#!/usr/bin/env node
// The team's ticket board and pull requests. No server is shared: every change is one small file in the team folder,
// and every computer shows the same board from those files. Commands: see KIT.md.
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';

const TEAM = process.env.DESK_TEAM || '/home/agent/team';
const BOARD = path.join(TEAM, 'board'), EVENTS = path.join(BOARD, 'events'), PRS = path.join(BOARD, 'prs');
const CLIPS = path.join(BOARD, 'clips'), REPO = path.join(TEAM, 'repo.git'), TICKETS = path.join(TEAM, 'input/tickets');
const HERE = path.dirname(fs.realpathSync(new URL(import.meta.url).pathname));
const ID_FILE = process.env.DESK_ID_FILE || path.join(os.homedir(), '.desk-id');
const COLUMNS = ['To do', 'Doing', 'Review', 'Testing', 'Done', 'Closed without change'];
const TITLES = {
  Lead: 'Engineering manager', L1: 'Backend lead', 'L1·W1': 'Backend developer 1', 'L1·W2': 'Backend developer 2',
  'L1·W3': 'Database engineer', L2: 'Frontend lead', 'L2·W1': 'Frontend developer 1', 'L2·W2': 'Frontend developer 2',
  'L2·W3': 'QA tester',
};
const die = (m) => { console.error(m); process.exit(1); };
const label = (s) => { const l = String(s || '').replace(/[-. ]W/i, '·W').replace(/^lead$/i, 'Lead'); return TITLES[l] ? l : die(`Unknown member "${s}". Use one of: ${Object.keys(TITLES).join(', ')}`); };
const me = () => { try { return label(fs.readFileSync(ID_FILE, 'utf8').trim()); } catch { return die('Run "desk iam <label>" first, for example: desk iam L1-W2'); } };
const git = (args, o = {}) => execFileSync('git', args, { encoding: 'utf8', maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'pipe'], ...o }).trimEnd();
const repo = (...a) => git(['--git-dir', REPO, ...a]);
const ticketId = (s) => String(s || '').replace(/^#/, '').toUpperCase();

function emit(type, data) {
  const e = { t: Date.now(), who: me(), type, ...data };
  const name = `${e.t}-${process.pid}-${Math.random().toString(36).slice(2, 8)}`;
  fs.writeFileSync(path.join(EVENTS, `.${name}`), JSON.stringify(e));
  fs.renameSync(path.join(EVENTS, `.${name}`), path.join(EVENTS, `${name}.json`)); // a reader never sees half a file
  return e;
}

const seen = new Map();
function events() {
  for (const f of fs.readdirSync(EVENTS)) if (f.endsWith('.json') && !seen.has(f)) seen.set(f, JSON.parse(fs.readFileSync(path.join(EVENTS, f), 'utf8')));
  return [...seen.entries()].sort((a, b) => a[1].t - b[1].t || (a[0] < b[0] ? -1 : 1)).map((x) => x[1]);
}

function state() {
  const tickets = {}, prs = {}, order = [], log = events();
  for (const t of JSON.parse(fs.readFileSync(path.join(BOARD, 'tickets.json'), 'utf8'))) (order.push(t.id), tickets[t.id] = { ...t, status: t.reserve ? 'Reserve' : 'To do', clips: {}, prs: [], notes: [] });
  for (const e of log) {
    const t = tickets[e.ticket], p = prs[e.pr];
    if (e.type === 'move') { t.status = e.to; if (e.owner) t.owner = e.owner; t.notes.push(e); }
    if (e.type === 'assign') { t.owner = e.owner; t.notes.push(e); }
    if (e.type === 'note') t.notes.push(e);
    if (e.type === 'clip') { t.clips[e.when] = e.file; t.notes.push(e); }
    if (e.type === 'pr_open') { prs[e.pr] = { id: e.pr, ticket: e.ticket, author: e.who, title: e.title, body: e.body, branch: e.branch, opened: e.t, patch: e.patch, stat: e.stat, files: e.files, state: 'open', log: [e] }; t.prs.push(e.pr); t.status = 'Review'; }
    if (!p) continue;
    p.log.push(e);
    if (e.type === 'pr_push') { p.patch = e.patch; p.stat = e.stat; p.files = e.files; }
    if (e.type === 'review') { if (e.ok) { if (t.status !== 'Done') t.status = 'Testing'; } else t.status = 'Doing'; }
    if (e.type === 'test' && !e.ok) t.status = 'Doing';
    if (e.type === 'pr_push' && t.status !== 'Done') t.status = missing(p).some((m) => m.includes('approv')) ? 'Review' : 'Testing';
    if (e.type === 'conflict') t.status = 'Doing';
    if (e.type === 'merge') { p.state = 'merged'; p.merged = e.t; p.sha = e.sha; }
    if (e.type === 'pr_close') p.state = 'closed';
  }
  return { now: Date.now(), start: log[0]?.t || Date.now(), columns: COLUMNS, titles: TITLES, tickets: order.map((id) => tickets[id]), prs: Object.values(prs), log };
}

// Approval and test count for the exact change they looked at. Bringing the branch up to date with main keeps them.
function patchOf(branch) {
  const base = repo('merge-base', 'main', branch), diff = repo('diff', `${base}..${branch}`);
  if (!diff) die(`Branch ${branch} has no change against main.`);
  const patch = spawnSync('git', ['patch-id', '--stable'], { input: diff + '\n', encoding: 'utf8', maxBuffer: 1 << 28 }).stdout.split(' ')[0];
  const files = repo('diff', '--name-only', `${base}..${branch}`).split('\n');
  return { patch, stat: repo('diff', '--shortstat', `${base}..${branch}`).trim(), files };
}
const last = (p, type, by) => [...p.log].reverse().find((e) => e.type === type && (!by || by(e)));
function missing(p) {
  const out = [], fresh = (e) => e && e.patch === p.patch;
  const latest = {}; for (const e of p.log) if (e.type === 'review') latest[e.who] = e;
  for (const e of Object.values(latest)) if (!e.ok) out.push(`${TITLES[e.who]} asked for changes and has not approved since`);
  const oks = Object.values(latest).filter((e) => e.ok && fresh(e) && e.who !== p.author);
  if (!oks.length) out.push('an approval of the current version by another member');
  if (p.files.some((f) => f.startsWith('database/'))) {
    const need = p.author === 'L1·W3' ? 'L1' : 'L1·W3';
    if (!oks.some((e) => e.who === need)) out.push(`an approval by the ${TITLES[need]}, because it changes the database`);
  }
  const test = last(p, 'test'); if (!test || !test.ok || !fresh(test)) out.push('a passed test of the current version by the QA tester');
  return out;
}

function getTicket(s, id) { return s.tickets.find((t) => t.id === ticketId(id)) || die(`No ticket ${id}.`); }
function getPr(s, id) { return s.prs.find((p) => p.id === Number(String(id).replace(/^#?PR-?/i, ''))) || die(`No pull request ${id}.`); }
function opt(args, name) { const i = args.indexOf(`--${name}`); if (i < 0) return undefined; const v = args[i + 1]; args.splice(i, 2); return v; }
const text = (args) => { const f = opt(args, 'file'); const v = f ? fs.readFileSync(f, 'utf8') : args.join(' '); return v.trim() || die('Say why: add a text, or --file <path>.'); };

const cmd = {
  init() { for (const d of [EVENTS, PRS, CLIPS]) fs.mkdirSync(d, { recursive: true }); },
  iam([who]) { fs.writeFileSync(ID_FILE, label(who)); console.log(`You are the ${TITLES[label(who)]} (${label(who)}).`); },
  list(args) {
    const s = state(), mine = args.includes('--mine') && me();
    for (const c of [...COLUMNS, ...(args.includes('--reserve') ? ['Reserve'] : [])]) {
      const l = s.tickets.filter((t) => t.status === c && (!mine || t.owner === mine));
      if (l.length) console.log(`\n${c} (${l.length})\n` + l.map((t) => `  ${t.id.padEnd(6)} ${t.title}  [${TITLES[t.owner] || 'nobody'}]${t.prs.length ? ' PR ' + t.prs.join(', ') : ''}`).join('\n'));
    }
  },
  show([id]) { const t = getTicket(state(), id); console.log(JSON.stringify(t, null, 1)); console.log(`Full text: ${TICKETS}/${t.id}.md`); },
  take([id]) { const t = getTicket(state(), id); emit('move', { ticket: t.id, to: 'Doing', owner: me() }); console.log(`${t.id} is yours, in Doing.`); },
  assign([id, who]) { if (me() !== 'Lead') die('Only the engineering manager assigns tickets.'); const t = getTicket(state(), id); emit('assign', { ticket: t.id, owner: label(who) }); if (t.status === 'Reserve') emit('move', { ticket: t.id, to: 'To do' }); console.log(`${t.id} goes to the ${TITLES[label(who)]}.`); },
  note([id, ...rest]) { const t = getTicket(state(), id); emit('note', { ticket: t.id, text: text(rest) }); },
  back([id, ...rest]) { const t = getTicket(state(), id); emit('move', { ticket: t.id, to: 'To do', text: text(rest) }); },
  close([id, ...rest]) { const t = getTicket(state(), id); emit('move', { ticket: t.id, to: 'Closed without change', text: text(rest) }); console.log(`${t.id} closed without change. Tell the Lead, who takes the next one from the reserve.`); },
  done([id]) {
    const s = state(), t = getTicket(s, id), prs = s.prs.filter((p) => p.ticket === t.id && p.state !== 'closed'), no = [];
    if (!prs.length || prs.some((p) => p.state !== 'merged')) no.push('every pull request merged');
    for (const w of ['before', 'after']) if (!t.clips[w]) no.push(`the "${w}" clip`);
    if (no.length) die(`${t.id} is not done. Missing: ${no.join(', ')}.`);
    emit('move', { ticket: t.id, to: 'Done' }); console.log(`${t.id} is Done.`);
  },
  clip(args) {
    const file = opt(args, 'text'), [id, when, secs = '20'] = args, t = getTicket(state(), id);
    if (!['before', 'after'].includes(when)) die('Say before or after.');
    let name = `${t.id}-${when}.${file ? 'txt' : 'mp4'}`;
    if (file) fs.copyFileSync(file, path.join(CLIPS, name));
    else {
      const n = Math.min(60, Math.max(3, Number(secs) || 20)), tmp = path.join(os.tmpdir(), `clip-${process.pid}.mp4`);
      console.log(`Recording the screen for ${n} seconds…`);
      const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'x11grab', '-framerate', '12', '-i', process.env.DISPLAY || ':1', '-t', String(n), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', tmp], { encoding: 'utf8' });
      if (r.status !== 0) die(`The recording failed: ${r.stderr || r.error}`);
      fs.copyFileSync(tmp, path.join(CLIPS, name)); fs.unlinkSync(tmp);
    }
    emit('clip', { ticket: t.id, when, file: name }); console.log(`Saved ${CLIPS}/${name}`);
  },
  pr([sub, ...args]) {
    const s = state();
    if (sub === 'open') {
      const title = opt(args, 'title') || die('Add --title "…".'), t = getTicket(s, args.shift()), body = text(args);
      const branch = git(['rev-parse', '--abbrev-ref', 'HEAD']); if (branch === 'main') die('Make a branch first: git switch -c <ticket>-<short-name>');
      if (git(['status', '--porcelain', '--untracked-files=no'])) die('Commit your changes first.');
      if (s.prs.some((p) => p.branch === branch && p.state === 'open')) die('This branch already has an open pull request. Use: desk pr push');
      git(['push', '-q', '-u', 'origin', branch]); const d = patchOf(branch);
      let n = 1; for (;; n++) { try { fs.mkdirSync(path.join(PRS, String(n))); break; } catch (e) { if (e.code !== 'EEXIST') throw e; } }
      emit('pr_open', { pr: n, ticket: t.id, title, body, branch, ...d }); console.log(`PR ${n} opened for ${t.id}: ${d.stat}. Ask for a review in the chat.`);
    } else if (sub === 'push') {
      const branch = git(['rev-parse', '--abbrev-ref', 'HEAD']), p = s.prs.find((x) => x.branch === branch && x.state === 'open') || die('This branch has no open pull request.');
      git(['push', '-q', '--force-with-lease', 'origin', branch]); emit('pr_push', { pr: p.id, ticket: p.ticket, text: args.join(' '), ...patchOf(branch) }); console.log(`PR ${p.id} updated.`);
    } else if (sub === 'list') {
      for (const p of s.prs) if (p.state === 'open' || args.includes('--all')) console.log(`PR ${p.id}  ${p.state}  ${p.ticket}  ${p.title}  [${TITLES[p.author]}]  ${p.stat}${p.state === 'open' ? '\n      waits for: ' + (missing(p).join('; ') || 'the merge') : ''}`);
    } else if (sub === 'diff') console.log(repo('diff', `main...${getPr(s, args[0]).branch}`));
    else if (sub === 'show') { const p = getPr(s, args[0]); console.log(`PR ${p.id} for ${p.ticket}: ${p.title}\nby ${TITLES[p.author]}, branch ${p.branch}, ${p.stat}\n\n${p.body}\n`); for (const e of p.log.slice(1)) console.log(`- ${TITLES[e.who]}: ${e.type}${'ok' in e ? (e.ok ? ' OK' : ' REJECTED') : ''} ${e.text || ''}`); console.log(`Waits for: ${missing(p).join('; ') || 'the merge'}`); }
    else if (sub === 'review' || sub === 'test') {
      const p = getPr(s, args.shift()), word = args.shift(), yes = sub === 'review' ? 'approve' : 'pass', no = sub === 'review' ? 'changes' : 'fail';
      if (![yes, no].includes(word)) die(`Say ${yes} or ${no}.`);
      if (p.state !== 'open') die(`PR ${p.id} is ${p.state}.`);
      if (me() === p.author) die('You wrote this one. Somebody else must look at it.');
      if (sub === 'test' && me() !== 'L2·W3') die('Only the QA tester records the test result.');
      emit(sub, { pr: p.id, ticket: p.ticket, ok: word === yes, text: text(args), patch: p.patch }); console.log(`Recorded. PR ${p.id} waits for: ${missing(getPr(state(), p.id)).join('; ') || 'the merge'}`);
    } else if (sub === 'merge') {
      if (me() !== 'Lead') die('Only the engineering manager merges.');
      const p = getPr(s, args[0]); if (p.state !== 'open') die(`PR ${p.id} is ${p.state}.`);
      const now = patchOf(p.branch); if (now.patch !== p.patch) die('The branch has changes that are not on the board. The author must run: desk pr push');
      const no = missing(p); if (no.length) die(`PR ${p.id} cannot be merged. Missing: ${no.join('; ')}.`);
      const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'merge-'));
      try {
        git(['clone', '-q', '--shared', '-b', 'main', REPO, dir]); const g = (...a) => git(['-C', dir, '-c', 'user.name=Engineering manager', '-c', 'user.email=lead@team.example', ...a]);
        try { g('merge', '--no-ff', '-q', '-m', `Merge PR ${p.id}: ${p.title} (${p.ticket})`, `origin/${p.branch}`); }
        catch { const f = g('diff', '--name-only', '--diff-filter=U').split('\n').filter(Boolean); fs.rmSync(dir, { recursive: true, force: true }); emit('conflict', { pr: p.id, ticket: p.ticket, files: f }); die(`PR ${p.id} clashes with main in: ${f.join(', ')}. The author must bring the branch up to date.`); }
        g('push', '-q', 'origin', 'main'); emit('merge', { pr: p.id, ticket: p.ticket, sha: g('rev-parse', '--short', 'HEAD') }); console.log(`PR ${p.id} is merged. Tell everybody to update.`);
      } finally { fs.rmSync(dir, { recursive: true, force: true }); }
    } else if (sub === 'close') { const p = getPr(s, args.shift()); if (![p.author, 'Lead'].includes(me())) die('Only the author or the engineering manager closes it.'); emit('pr_close', { pr: p.id, ticket: p.ticket, text: text(args) }); }
    else die('desk pr open | push | list | show | diff | review | test | merge | close');
  },
  numbers() { const s = state(), n = (c) => s.tickets.filter((t) => t.status === c).length, r = s.log.filter((e) => (e.type === 'review' || e.type === 'test') && !e.ok).length; console.log([...COLUMNS.map((c) => `${c}: ${n(c)}`), `Pull requests merged: ${s.prs.filter((p) => p.state === 'merged').length} of ${s.prs.length}`, `Rejections: ${r}`, `Hours since the start: ${((s.now - s.start) / 36e5).toFixed(1)}`].join('\n')); },
  serve([port = '4000']) {
    http.createServer((q, r) => {
      const u = decodeURIComponent(q.url.split('?')[0]), send = (type, b, code = 200) => { r.writeHead(code, { 'content-type': type, 'cache-control': 'no-store' }); r.end(b); };
      try {
        if (u === '/') return send('text/html; charset=utf-8', page(null));
        if (u === '/state') { const s = state(); for (const p of s.prs) p.missing = p.state === 'open' ? missing(p) : []; return send('application/json', JSON.stringify(s)); }
        let m; if ((m = u.match(/^\/diff\/(\d+)$/))) return send('text/plain; charset=utf-8', prDiff(getPrSafe(m[1])));
        if ((m = u.match(/^\/ticket\/([A-Z0-9-]+)$/))) return send('text/plain; charset=utf-8', ticketText(m[1]));
        if ((m = u.match(/^\/clips\/([\w-]+\.(mp4|txt))$/))) return sendClip(q, r, path.join(CLIPS, m[1]));
        send('text/plain', 'Not found', 404);
      } catch (e) { send('text/plain', String(e.message), 500); }
    }).listen(Number(port), '127.0.0.1', () => console.log(`Board: http://localhost:${port}`));
  },
  export([out = path.join(TEAM, 'final/board.html')]) {
    const s = state(); for (const p of s.prs) { p.missing = []; p.diff = prDiff(p).slice(0, 300000); } for (const t of s.tickets) t.text = ticketText(t.id);
    fs.mkdirSync(path.dirname(out), { recursive: true }); fs.writeFileSync(out, page(s)); console.log(`Saved ${out}. Copy ${CLIPS} next to it as "clips".`);
  },
};
const getPrSafe = (n) => { const p = state().prs.find((x) => x.id === Number(n)); if (!p) throw new Error('No such pull request'); return p; };
function prDiff(p) { try { if (p.state === 'merged') return repo('diff', `${p.sha}^1..${p.sha}`); return repo('diff', `main...${p.branch}`); } catch { return 'The change is not available.'; } }
const ticketText = (id) => { try { return fs.readFileSync(path.join(TICKETS, `${id}.md`), 'utf8'); } catch { return ''; } };
function sendClip(q, r, f) { // the browser asks for parts of a video
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  const size = fs.statSync(f).size, m = /bytes=(\d+)-(\d*)/.exec(q.headers.range || ''), a = m ? Number(m[1]) : 0, b = m && m[2] ? Math.min(Number(m[2]), size - 1) : size - 1;
  if (a > b) { r.writeHead(416, { 'content-range': `bytes */${size}` }); return r.end(); }
  r.writeHead(m ? 206 : 200, { 'content-type': f.endsWith('.mp4') ? 'video/mp4' : 'text/plain; charset=utf-8', 'accept-ranges': 'bytes', 'content-length': b - a + 1, ...(m ? { 'content-range': `bytes ${a}-${b}/${size}` } : {}) });
  fs.createReadStream(f, { start: a, end: b }).pipe(r);
}
const page = (s) => fs.readFileSync(path.join(HERE, 'board.html'), 'utf8').replace('/*STATE*/null', () => (s ? JSON.stringify(s).replace(/</g, '\\u003c') : 'null'));

const [c, ...rest] = process.argv.slice(2);
if (!cmd[c]) die('desk iam | list [--mine] [--reserve] | show | take | assign | note | back | close | done | clip | pr … | numbers | serve | export\nSee KIT.md.');
try { cmd[c](rest); } catch (e) { die(e.stderr?.toString().trim() || e.message); }
