// Minimal Chrome DevTools driver: no packages, Node 22's built-in WebSocket.
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const CHROME = process.env.CHROME;
if (!CHROME) throw new Error('Set CHROME to the path of a chrome-headless-shell or Chrome program');
export async function launch({ width = 1920, height = 1080, args = [] } = {}) {
  const dir = mkdtempSync(join(tmpdir(), 'bbv-'));
  const p = spawn(CHROME, ['--headless', '--remote-debugging-port=0', `--user-data-dir=${dir}`, '--no-first-run',
    '--hide-scrollbars', '--mute-audio', '--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist',
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding', `--window-size=${width},${height}`, ...args,
    'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const gone = new Promise(r => p.once('exit', r));
  const wsUrl = await new Promise((ok, no) => {
    let b = '';
    p.stderr.on('data', d => {
      b += d;
      const m = b.match(/ws:\/\/\S+/);
      if (m) ok(m[0]);
    });
    p.on('exit', c => no(new Error('chrome exited ' + c + '\n' + b)));
  });
  const ws = new WebSocket(wsUrl);
  await new Promise(r => ws.onopen = r);
  let id = 0;
  const pend = new Map();
  const subs = [];
  ws.onmessage = e => {
    const m = JSON.parse(e.data);
    if (m.id) {
      const q = pend.get(m.id);
      pend.delete(m.id);
      m.error ? q.no(new Error(m.error.message)) : q.ok(m.result);
    } else subs.forEach(f => f(m));
  };
  const send = (method, params = {}, sessionId) => new Promise((ok, no) => {
    const i = ++id;
    pend.set(i, { ok, no });
    ws.send(JSON.stringify({ id: i, method, params, sessionId }));
  });
  const page = async (url) => {
    const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
    const s = (m, a) => send(m, a, sessionId);
    await s('Runtime.enable');
    await s('Page.enable');
    await s('Log.enable');
    await s('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
    subs.push(m => {
      if (m.sessionId !== sessionId) return;
      if (m.method === 'Runtime.consoleAPICalled') console.error('[page]',
        ...m.params.args.map(a => a.value ?? a.description ?? a.type));
      if (m.method === 'Runtime.exceptionThrown') console.error('[page error]',
        m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
      if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') console.error('[page log]', m.params.entry.text,
        m.params.entry.url || '');
    });
    const loaded = new Promise(r => subs.push(m => m.sessionId === sessionId && m.method === 'Page.loadEventFired' && r()));
    await s('Page.navigate', { url });
    await loaded;
    const evaluate = async (expression) => {
      const r = await s('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
      return r.result.value;
    };
    return { send: s, evaluate };
  };
  const nap = ms => new Promise(r => setTimeout(r, ms));
  const close = async () => {
    await Promise.race([send('Browser.close').catch(() => {}), gone, nap(1500)]);
    await Promise.race([gone, nap(3000)]);
    if (p.exitCode === null && p.signalCode === null) {
      p.kill('SIGKILL');
      await gone;
    }
    p.stderr.destroy(); // a helper process may outlive Chrome for a while and keep this pipe open
    try { ws.close(); } catch {}
    rmSync(dir, { recursive: true, force: true, maxRetries: 3 });
  };
  return { page, close };
}
