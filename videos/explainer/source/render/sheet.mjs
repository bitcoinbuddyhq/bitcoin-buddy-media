// node sheet.mjs out.jpg t0 t1 step [cols] [cellWidth] | node sheet.mjs out.jpg @t,t,t [cols] [cellWidth]
import { launch } from './cdp.mjs';
import { serve } from './serve.mjs';
import { writeFileSync } from 'node:fs';
const [out, a, ...r] = process.argv.slice(2);
let ts, cols, cw;
if (a[0] === '@') {
  ts = a.slice(1).split(',').map(Number);
  [cols, cw] = r;
} else {
  ts = [];
  for (let t = +a; t <= +r[0] + 1e-6; t += +r[1]) ts.push(+t.toFixed(3));
  [, , cols, cw] = r;
}
const s = await serve(new URL('../film', import.meta.url).pathname), b = await launch();
try {
  const p = await b.page(s.url + '/film.html');
  for (let i = 0; i < 100 && !(await p.evaluate('!!window.ready')); i++) await new Promise(r => setTimeout(r, 50));
  const o = await p.evaluate(`window.sheet(${JSON.stringify(ts)},${cols || 3},${cw || 640},${process.env.PASSES || 16})`);
  writeFileSync(out, Buffer.from(o.url.split(',')[1], 'base64'));
  console.log(out, ts.length + ' frames', o.ms.toFixed(0) + ' ms each');
} finally {
  await b.close();
  s.close();
}
