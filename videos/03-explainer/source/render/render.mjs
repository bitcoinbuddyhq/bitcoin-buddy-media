// node render.mjs firstFrame endFrame passes out.mp4 [crf] — draws frames and pipes them straight into the encoder
import { launch } from './cdp.mjs';
import { serve } from './serve.mjs';
import { spawn } from 'node:child_process';
const [a, b, passes, out, crf = 16] = process.argv.slice(2), W = 1920, H = 1080, FPS = 30;
const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', `${FPS}`, '-i',
  '-', '-vf', 'vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
  '-c:v', 'libx264', '-preset', 'medium', '-crf', `${crf}`, '-tune', 'animation', '-g', '60', '-bf', '2', '-x264-params',
  'aq-mode=3:aq-strength=1.0', '-threads', '3', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
  '-color_range', 'tv', out], { stdio: ['pipe', 'inherit', 'inherit'] });
let next = +a;
const done = new Promise((ok, no) => ff.on('close', c => c ? no(new Error('encoder stopped with ' + c)) : ok()));
const routes = { '/frame': async (q, r) => {
  const n = +new URL(q.url, 'http://x').searchParams.get('n'), parts = [];
  for await (const c of q) parts.push(c);
  const buf = Buffer.concat(parts);
  if (n !== next || buf.length !== W * H * 4) {
    r.writeHead(409);
    return r.end();
  }
  next++;
  if (!ff.stdin.write(buf)) await new Promise(k => ff.stdin.once('drain', k));
  r.writeHead(200);
  r.end();
} };
const s = await serve(new URL('../film', import.meta.url).pathname, routes), c = await launch(), t0 = Date.now();
try {
  const p = await c.page(s.url + '/film.html');
  for (let i = 0; i < 200 && !(await p.evaluate('!!window.ready')); i++) await new Promise(r => setTimeout(r, 50));
  for (let n = +a; n < +b; n += 30) await p.evaluate(`window.run(${n},${Math.min(n + 30, +b)},${FPS},${passes},'/frame')`);
  ff.stdin.end();
  await done;
  console.log(out, next - a, 'frames', ((Date.now() - t0) / (next - a)).toFixed(0), 'ms each');
} finally {
  await c.close();
  s.close();
}
