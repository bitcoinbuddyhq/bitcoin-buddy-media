import http from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize } from 'node:path';
const T = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.wav': 'audio/wav' };
export const serve = (root, routes = {}) => new Promise(ok => {
  const s = http.createServer(async (q, r) => {
    const p = decodeURIComponent(q.url.split('?')[0]);
    for (const k in routes) if (p.startsWith(k)) return routes[k](q, r, p);
    try {
      const f = join(root, normalize(p));
      if (!f.startsWith(root)) throw 0;
      const b = await readFile(f);
      r.writeHead(200, { 'content-type': T[extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' });
      r.end(b);
    } catch { r.writeHead(404); r.end(); }
  });
  s.listen(0, '127.0.0.1', () => ok({ url: `http://127.0.0.1:${s.address().port}`, close: () => {
    s.closeAllConnections?.();
    s.close();
  } }));
});
