// What the render scripts call: a contact sheet of any moments, or a run of finished frames.
import { Engine } from './engine.js';
import * as F from './film.js';
const W = 1920, H = 1080, cv = document.getElementById('c'), E = new Engine(cv, W, H), ov = new OffscreenCanvas(W, H),
  og = ov.getContext('2d');
await F.init();
window.E = E;
const draw = (t, passes, o = {}) => {
  F.overlay(og, t);
  E.render(x => F.scene(E, x), t, { passes, overlay: ov, ...o });
};
window.sheet = (ts, cols = 3, cw = 640, passes = 16, crop = null) => {
  const ch = Math.round(cw * 9 / 16), rows = Math.ceil(ts.length / cols), s = new OffscreenCanvas(cols * cw, rows * ch),
    g = s.getContext('2d');
  const t0 = performance.now();
  ts.forEach((t, i) => {
    draw(t, passes);
    const x = (i % cols) * cw, y = Math.floor(i / cols) * ch;
    if (crop) g.drawImage(cv, ...crop, x, y, cw, ch);
    else g.drawImage(cv, x, y, cw, ch);
    g.fillStyle = 'rgba(0,0,0,.6)';
    g.fillRect(x, y, 74, 24);
    g.fillStyle = '#fff';
    g.font = '600 16px Menlo';
    g.fillText(t.toFixed(2), x + 6, y + 17);
  });
  const ms = (performance.now() - t0) / ts.length;
  return s.convertToBlob({ type: 'image/jpeg', quality: .88 }).then(b => new Promise(r => {
    const f = new FileReader();
    f.onload = () => r({ ms, url: f.result });
    f.readAsDataURL(b);
  }));
};
window.still = (t, passes = 64) => {
  draw(t, passes);
  return cv.toDataURL('image/png');
};
const buf = new Uint8Array(W * H * 4);
window.run = async (a, b, fps, passes, url) => {
  for (let n = a; n < b; n++) {
    draw(n / fps, passes, { dt: 1 / fps });
    E.gl.readPixels(0, 0, W, H, E.gl.RGBA, E.gl.UNSIGNED_BYTE, buf);
    const r = await fetch(url + '?n=' + n, { method: 'POST', body: buf });
    if (!r.ok) throw new Error('frame ' + n + ' refused');
  }
  return b - a;
};
window.ready = true;
