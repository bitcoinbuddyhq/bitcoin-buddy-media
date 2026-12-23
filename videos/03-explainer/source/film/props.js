import { C } from './cast.js';
import { PI, lin, clamp } from './lib.js';
export const FONT = '"Baloo 2"';
export const text = (g, s, x, y, px, { w = 800, c = '#1A1A1A', align = 'center', base = 'middle' } = {}) => {
  g.font = `${w} ${px}px ${FONT}`;
  g.fillStyle = c;
  g.textAlign = align;
  g.textBaseline = base;
  g.fillText(s, x, y);
};
const G = {};
const once = (k, f) => G[k] ||= f();
// ---- shaped meshes ----
const gridIx = (rows, cols) => {
  const ix = [];
  for (let r = 0; r < rows - 1; r++) for (let c = 0; c < cols - 1; c++) {
    const a = r * cols + c;
    ix.push(a, a + cols, a + 1, a + 1, a + cols, a + cols + 1);
  }
  return new Uint32Array(ix);
};
const shaft = () => once('shaft', () => {
  const v = [], cols = 161, H = 5.2;
  for (let r = 0; r < 2; r++) for (let c = 0; c < cols; c++) {
    const a = 2 * PI * c / (cols - 1), k = Math.abs(Math.sin(a * 8)), R = .98 - .10 * (1 - k ** .6) - .06 * r, da = .02, k2 =
      Math.abs(Math.sin((a + da) * 8)), R2 = .98 - .10 * (1 - k2 ** .6) - .06 * r;
    const x = R * Math.cos(a), z = R * Math.sin(a), x2 = R2 * Math.cos(a + da), z2 = R2 * Math.sin(a + da);
    const n = Math.hypot(x2 - x, z2 - z);
    v.push(x, r * H, z, 0, (z2 - z) / n, 0, -(x2 - x) / n, 0);
  }
  return { v: new Float32Array(v), ix: gridIx(2, cols) };
});
export function column(D, o = {}) {
  const c = lin('#F4EFE6');
  D.push().T(o.x || 0, o.y || 0, o.z || 0).Z(o.rz || 0).S(o.s || 1);
  D.box(0, .22, 0, 2.7, .44, 2.7, .08, c, .15).push().T(0, .62, 0).X(PI / 2).cyl(0, 0, 0, 1.18, .36, .17, c, .15).pop();
  D.push().T(0, .78, 0).mesh(shaft(), { c, g: .1 }).pop();
  D.push().T(0, 6.1, 0).X(PI / 2).cyl(0, 0, 0, 1.12, .34, .16, c, .15).pop();
  D.box(0, 6.46, 0, 2.6, .42, 2.6, .08, c, .15)
    .tube(-1.02, 6.12, 1.12, -1.02, 6.12, 1.2, .3, c, .15) .tube(1.02, 6.12, 1.12, 1.02, 6.12, 1.2, .3, c, .15);
  D.pop();
}
const barGeo = () => once('bar', () => {
  const w = 1.25, d = .62, h = .74, k = .78, P =
    [[-w, 0, d], [w, 0, d], [w, 0, -d], [-w, 0, -d], [-w * k, h, d * k * .9], [w * k, h, d * k * .9], [w * k, h,
    -d * k * .9], [-w * k, h, -d * k * .9]], F =
    [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7], [3, 2, 1, 0]], v = [], ix = [];
  F.forEach((f, i) => {
    const [a, b, c] = f.map(q => P[q]);
    const u = [0, 1, 2].map(j => b[j] - a[j]), q = [0, 1, 2].map(j => c[j] - b[j]);
    let n = [u[1] * q[2] - u[2] * q[1], u[2] * q[0] - u[0] * q[2], u[0] * q[1] - u[1] * q[0]];
    const L = Math.hypot(...n);
    n = n.map(t => t / L);
    f.forEach(j => v.push(...P[j], 0, ...n, 0));
    const s = i * 4;
    ix.push(s, s + 1, s + 2, s, s + 2, s + 3);
  });
  return { v: new Float32Array(v), ix: new Uint32Array(ix) };
});
export function gold(D, o = {}) {
  D.push().T(o.x || 0, o.y || 0, o.z || 0).Y(o.ry || 0).S(o.s || 1).mesh(barGeo(), { c: lin('#F6C12E'), g: .95 }).pop();
}
// a closed book lying flat, spine to the camera
export function book(D, E, o = {}) {
  const { w = 3.1, h = .66, d = 2.2 } = o;
  D.push().T(o.x || 0, (o.y || 0) + h / 2, o.z || 0).Y(o.ry || 0).Z(o.rz || 0);
  const c = o.c;
  D.box(0, 0, -.06, w - .16, h - .16, d - .12, .03, C.paper, .05)
    .box(0, h / 2 - .05, 0, w, .10, d, .045, c, .35) .box(0, -h / 2 + .05, 0, w, .10, d, .045, c, .35)
    .box(0, 0, d / 2 - .06, w, h, .16, .075, c, .35);
  if (o.title) {
    const t = E.tex('bk' + o.title, 640, 128, 1, (g, W, H) => text(g, o.title, W / 2, H / 2 + 6, 78, { c: o.tc || '#fff' }));
    D.card(t, 0, 0, d / 2 + .028, 2.6, .52);
  }
  D.pop();
}
// speech bubble: solid, with a tail; the text fits the box
export function bubble(D, E, key, lines, o = {}) {
  const k = o.k ?? 1;
  if (k <= .01) return;
  lines = [].concat(lines);
  const px = o.px || 112, W = o.w || 6.4, H = o.h || (.75 + lines.length * .98);
  D.push().T(o.x || 0, o.y || 0, o.z || 0).S(k).Z(o.rz || 0);
  const c = o.c || C.white;
  D.slab(0, H / 2 + .55, 0, W, H, .5, Math.min(.72, H / 2), c, .35, .16);
  const tx = o.tail ?? -W * .28;
  D.tube(tx, .75, 0, tx + (o.lean ?? -.35), .08, 0, .24, c, .35, .07);
  const t = E.tex('bub' + key, Math.round(W * 128), Math.round(H * 128),
    lines.join('|'), (g, w, h) => lines.forEach((s, i) => text(g, s, w / 2, h / 2 + (i - (lines.length - 1) / 2) * px * 1.02 +
    px * .09, px, { c: o.tc || '#1A1A1A', w: 700 })));
  D.card(t, 0, H / 2 + .55, .262, W, H);
  D.pop();
}
// paper tape: a ribbon that faces the camera and runs out of the big B's mouth
export function tape(D, E, o) {
  const { t, L, x0, y0 = 2.42, z0 = 0, H = 1.45 } = o;
  if (L <= .1) return;
  const n = 150, v = new Float32Array((n + 1) * 16);
  const P = s => {
    const a = .9;
    let x, z;
    if (s < a) {
      x = x0;
      z = z0 - .7 + s;
    } else if (s < a + 1.65) {
      const q = (s - a) / 1.65 * PI / 2;
      x = x0 + 1.05 * (1 - Math.cos(q));
      z = z0 + .2 + 1.05 * Math.sin(q);
    } else {
      const r = s - a - 1.65;
      const k = Math.min(1, r / 4);
      x = x0 + 1.05 + r;
      z = z0 + 1.25 + k * (.34 * Math.sin(r * .85 - t * 7) + (o.dz || 0));
    }
    const k2 = Math.min(1, s / 5);
    return [x, y0 + k2 * (.13 * Math.sin(s * .7 - t * 5)) + (o.sag ? -o.sag * k2 : 0), z];
  };
  const len = 40;
  for (let i = 0; i <= n; i++) {
    const s = L * i / n, p = P(s), q = P(s + .02), dx = q[0] - p[0], dz = q[2] - p[2], m = Math.hypot(dx, dz) || 1, nx = -dz / m,
      nz = dx / m, u = (s - (o.feed ?? L)) / len;
    v.set([p[0], p[1] - H / 2, p[2], u, nx, 0, nz, 1, p[0], p[1] + H / 2, p[2], u, nx, 0, nz, 0], i * 16);
  }
  const tex = E.tex('tape', 8192, 296, 1, (g, W, h) => {
    g.fillStyle = '#FBFAF6';
    g.fillRect(0, 0, W, h);
    g.fillStyle = '#F0453A';
    g.fillRect(0, 16, W, 7);
    g.fillRect(0, h - 23, W, 7);
    const ws = ['ROME', 'THE DENARIUS', 'GOLD', 'WEIMAR', 'BRETTON WOODS', '1971', 'MENGER', 'TIME PREFERENCE', 'STOCK TO FLOW'];
    let x = 60;
    g.font = `800 178px ${FONT}`;
    const tot = ws.reduce((a, s) => a + g.measureText(s).width, 0), gap = (W - tot) / ws.length;
    for (const s of ws) {
      text(g, s, x, h / 2 + 16, 178, { align: 'left' });
      x += g.measureText(s).width + gap / 2;
      g.beginPath();
      g.arc(x - 4, h / 2, 15, 0, 7);
      g.fillStyle = '#F7931A';
      g.fill();
      x += gap / 2;
    }
  });
  if (!tex.rep) {
    tex.rep = 1;
    const gl = E.gl;
    gl.bindTexture(gl.TEXTURE_2D, tex.t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
  }
  D.mesh({ v, ix: once('tapeIx', () => {
    const ix = [];
    for (let i = 0; i < n; i++) {
      const a = i * 2;
      ix.push(a, a + 2, a + 1, a + 1, a + 2, a + 3);
    }
    return new Uint32Array(ix);
  }) }, { tex, g: .05 });
}

export const coinTex = E => E.tex('coin', 512, 512, 1, (g, w) => {
  g.save();
  g.translate(w / 2 + 8, w / 2);
  g.rotate(.22);
  g.strokeStyle = '#fff';
  g.lineWidth = 40;
  g.lineCap = 'round';
  g.lineJoin = 'round';
  const k = .47, P = (x, y) => [(x - 372) * k * 1.02, (y - 512) * k];
  const L = (a, b) => {
    g.beginPath();
    g.moveTo(...P(...a));
    g.lineTo(...P(...b));
    g.stroke();
  };
  L([225, 200], [225, 824]);
  L([338, 200], [338, 256]);
  L([338, 768], [338, 824]);
  L([225, 256], [359, 256]);
  L([225, 502], [380, 502]);
  L([225, 768], [380, 768]);
  g.beginPath();
  g.arc(...P(359, 379), 123 * k, -PI / 2, PI / 2);
  g.stroke();
  g.beginPath();
  g.arc(...P(380, 635), 133 * k, -PI / 2, PI / 2);
  g.stroke();
  g.restore();
});
export function cctv(D, o) {
  const { x, y = 0, z = 0, h = 4.6, aim, k = 1 } = o;
  if (k <= .02) return;
  const c = lin('#F2F4F7'), d = lin('#2A313B'), H = h * k;
  D.push().T(x, y, z);
  D.push().T(0, .06, 0).X(-PI / 2).cyl(0, 0, 0, .55, .16, .07, d, .4).pop();
  D.tube(0, .1, 0, 0, H, 0, .12, d, .4);
  const dx = aim[0] - x, dy = aim[1] - H - y, dz = aim[2] - z, yaw = Math.atan2(dx, dz), pit = Math.atan2(dy, Math.hypot(dx, dz));
  D.T(0, H, 0).ball(0, 0, 0, .24, .24, .24, d, .4).Y(yaw).X(-pit).S(1.25 * Math.min(1, k * 1.2));
  D.slab(0, .34, .12, .86, .80, 1.7, .22, c, .5, .1).slab(0, .80, .28, 1.0, .12, 1.9, .06, c, .5, .05);
  D.cyl(0, .34, 1.02, .30, .22, .06, d, .9).cyl(0, .34, 1.12, .20, .08, .03, C.ink, 1) .ball(-.07, .42, 1.15, .045, .045, .03,
    C.white, 1).ball(.31, .62, .98, .07, .07, .05, o.on === false ? d : C.red, .8);
  D.pop();
}
export function idCard(D, E, o) {
  if ((o.k ?? 1) <= .02) return;
  D.push().T(o.x, o.y, o.z || 0).Y(o.ry || 0).Z(o.rz || 0).X(o.rx || 0).S(o.k ?? 1);
  D.slab(0, 0, 0, 3.7, 2.35, .14, .24, C.white, .5, .05);
  const t = E.tex('id', 960, 610, 1, (g, w, h) => {
    g.fillStyle = '#F0453A';
    g.beginPath();
    g.roundRect(28, 28, w - 56, 104, [40, 40, 10, 10]);
    g.fill();
    text(g, 'ID CARD', w / 2, 86, 76, { c: '#fff' });
    g.fillStyle = '#DDE3EA';
    g.beginPath();
    g.roundRect(44, 168, 330, 394, 30);
    g.fill();
    g.strokeStyle = '#1A1A1A';
    g.lineWidth = 52;
    g.lineCap = 'round';
    g.beginPath();
    g.moveTo(130, 236);
    g.lineTo(130, 508);
    g.stroke();
    g.beginPath();
    g.arc(214, 430, 82, 0, 7);
    g.stroke();
    for (const x of [184, 244]) {
      g.fillStyle = '#fff';
      g.beginPath();
      g.arc(x, 430, 29, 0, 7);
      g.fill();
      g.fillStyle = '#1A1A1A';
      g.beginPath();
      g.arc(x + 4, 432, 16, 0, 7);
      g.fill();
    }
    ['FULL NAME', 'ADDRESS', 'FACE SCAN'].forEach((s, i) => {
      text(g, s, 416, 208 + i * 132, 58, { align: 'left', c: '#1A1A1A', w: 700 });
      g.fillStyle = '#C3CCD6';
      g.beginPath();
      g.roundRect(416, 244 + i * 132, 470 - i * 60, 26, 13);
      g.fill();
    });
  });
  D.card(t, 0, 0, .075, 3.7, 2.35);
  D.pop();
}
export function padlock(D, o) {
  const k = o.k ?? 1;
  if (k <= .02) return;
  const c = o.c || C.yellow;
  D.push().T(o.x, o.y, o.z || 0).Z(o.rz || 0).S(k);
  const up = (o.open || 0) * .42;
  D.arc(0, .52 + up, 0, .36, .10, 0, PI, lin('#8A95A3'), .9)
    .tube(-.36, .1, 0, -.36, .52 + up, 0, .10, lin('#8A95A3'), .9) .tube(.36, .52 + up - .02, 0, .36, .30 + up, 0, .10,
    lin('#8A95A3'), .9);
  D.slab(0, 0, 0, 1.3, 1.05, .5, .26, c, .7, .12)
    .cyl(0, .08, .24, .15, .08, .03, C.ink, .4) .tube(0, .02, .27, 0, -.22, .27, .06, C.ink, .4);
  D.pop();
}
// the playbook: standing and shut, or with its cover swung open
const cover = E => E.tex('cover', 900, 1140, 1, (g, W) => {
  g.fillStyle = '#1A1A1A';
  g.beginPath();
  g.roundRect(96, 150, W - 170, 420, 56);
  g.fill();
  text(g, 'The', W / 2 + 11, 270, 128, { c: '#fff' });
  text(g, 'Playbook', W / 2 + 11, 428, 150, { c: '#fff' });
  text(g, 'for helping a friend', W / 2 + 10, 690, 74, { w: 700 });
  text(g, 'start with bitcoin', W / 2 + 10, 776, 74, { w: 700 });
  g.fillStyle = '#1A1A1A';
  g.fillRect(150, 890, W - 280, 8);
  text(g, 'BEING WRITTEN', W / 2 + 10, 968, 62);
});
export function playbook(D, E, o = {}) {
  const w = 4.5, h = 5.7, d = .95, k = o.s ?? 1, c = C.orange, op = o.open || 0;
  if (k <= .02) return;
  D.push().T(o.x || 0, o.y || 0, o.z || 0).Y(o.ry || 0).Z(o.rz || 0).S(k).T(0, h / 2, 0);
  D.slab(0, 0, -.02, w - .2, h - .26, d - .2, .10, C.paper, .05, .02);
  D.slab(0, 0, -d / 2, w, h, .14, .24, c, .5, .05);
  D.tube(-w / 2 + .06, -h / 2 + .24, 0, -w / 2 + .06, h / 2 - .24, 0, .30, c, .5);
  for (let i = 0; i < 9; i++) D.box(w / 2 - .102, 0, -d / 2 + .14 + i * .085, .02, h - .36, .012, .005, lin('#D9D2C2'), .05);
  D.push().T(-w / 2 + .05, 0, d / 2).Y(-op * 2.75).T(w / 2 - .05, 0, 0);
  D.slab(0, 0, 0, w, h, .14, .24, c, .5, .05);
  D.card(cover(E), 0, 0, .075, w, h, { g: .3 });
  D.pop();
  if (op > .02) o.page?.(D, d / 2 - .09, w, h);
  D.pop();
}
// the same book lying open. The spine is the origin and the pages face +z; shut = 1 turns the left half over the right one.
export const PAGE = { w: 4.5, h: 5.7, z: .42 };
export function openBook(D, E, { shut = 0, left, right } = {}) {
  const { w, h, z } = PAGE, half = q => D.slab(q * w / 2, 0, 0, w, h, .14, .24, C.orange, .5, .05) .slab(q * (w / 2 - .06), 0,
    .24, w - .24, h - .26, .36, .10, C.paper, .05, .04);
  half(1);
  right?.(D);
  if (shut > .5) D.slab(-.02, 0, z, .16, h, .98 * (2 * shut - 1), .07, C.orange, .5, .05);
  D.push().T(0, 0, z).Y(shut * PI).T(0, 0, -z);
  half(-1);
  left?.(D);
  D.push().T(-w / 2, 0, -.076).Y(PI).card(cover(E), 0, 0, 0, w, h, { g: .3 }).pop();
  D.pop();
}
// a pencil standing on its point
export function pencil(D, o) {
  D.push().T(o.x, o.y, o.z).Z(o.rz || 0).X(o.rx || 0).S(o.s ?? 1);
  D.tube(0, .05, 0, 0, .20, 0, .02, C.ink, .3, .06)
    .tube(0, .20, 0, 0, .52, 0, .06, lin('#F3D3A5'), .2, .17) .tube(0, .56, 0, 0, 2.6, 0, .18, C.yellow, .6)
    .tube(0, 2.62, 0, 0, 2.86, 0, .185, lin('#C9D2DC'), .9) .tube(0, 2.9, 0, 0, 3.1, 0, .18, C.rose, .3);
  D.pop();
}
// a quantum computer the way the news shows them: a golden chandelier. The origin is the foot of its lowest can.
export function quantum(D, E, o) {
  const gold = lin('#E2A72E'), copper = lin('#C8743C'), steel = lin('#D5DCE4'), f = o.face;
  D.push().T(o.x, o.y, o.z).Z(o.rz || 0).S(o.s || 1);
  const disc = (y, r, h, c) => D.push().T(0, y, 0).X(-PI / 2).cyl(0, 0, 0, r, h, .06, c, .95).pop();
  for (const [x, z] of [[-1.9, -.6], [1.9, -.6], [0, .9]]) D.tube(x, 7.7, z, x, 34, z, .10, C.ink, .5);
  [[1.8, .66], [2.2, 1.25], [3.9, 1.75], [5.8, 2.3], [7.7, 2.85]].forEach(([y, r], i, L) => {
    if (!i) return;
    disc(y, r, .24, i % 2 ? gold : copper);
    const [y0, r0] = L[i - 1], n = 6 + i;
    for (let k = 0; k < n; k++) {
      const a = 2 * PI * (k + .5) / n, x = Math.cos(a), z = Math.sin(a), q = r0 * .86;
      D.tube(x * q, y0 + .1, z * q, x * q, y - .1, z * q, .055, steel, .9);
      if (i > 1) for (const e of [-.16, 0, .16]) D.push().T(x * q * .48, (y0 + y) / 2 + e, z * q * .48)
        .X(PI / 2) .ring(0, 0, 0, .21, .05, copper, .9).pop();
    }
  });
  disc(1.0, .86, 1.75, gold);
  disc(.06, .60, .22, copper);
  for (const q of [-1, 1]) D.eye(q * .37, 1.10, .68, .33, f.look, f.top, f.bot || 0, -q * (f.tilt || 0), f.pupil, gold);
  tag(D, E, 'quantum', 'QUANTUM COMPUTER', { x: 0, y: 3.05, z: 1.95, w: 6.5, h: 1.0, R: .2, px: 78, c: C.ink, w8: 800 });
  D.pop();
}

// the exchange again, small enough to fall between two friends
export function tower(D, E, o) {
  const slate = lin('#3A4452'), dark = lin('#232A34');
  D.push().T(o.x || 0, o.y || 0, o.z || 0).Z(o.rz || 0)
    .Y(o.ry || 0) .S((o.s || 1) / Math.sqrt(o.sq || 1), (o.s || 1) * (o.sq || 1), (o.s || 1));
  D.slab(0, 7.1, 0, 9.2, 13.6, 4.6, .8, slate, .45, .22).slab(0, .35, .1, 10.4, .7, 5.2, .3, dark, .4, .12);
  D.push().T(0, 9.1, 2.32).cyl(0, 0, 0, 2.15, .34, .12, dark, .7)
    .ring(0, 0, .18, 1.86, .16, lin('#8A95A3'), .9) .eye(0, 0, .02, 1.62, o.look || [0, 0], o.top ?? .2, .06, 0, .36, slate, 2)
    .pop();
  D.card(E.tex('sign', 1400, 220, 1, (g, w, H) => text(g, 'BIG EXCHANGE', w / 2, H / 2 + 12, 178, { c: '#fff' })), 0, 5.9, 2.32,
    7.6, 1.2, { glow: .35 });
  D.slab(0, 3.0, 2.32, 3.7, 2.7, .3, .5, dark, .6, .1);
  D.pop();
}
export const tag = (D, E, key, s, o) => {
  if ((o.k ?? 1) <= .02) return;
  const px = o.px || 92, W = o.w, H = o.h || 1;
  D.push().T(o.x, o.y, o.z || 0).Z(o.rz || 0).Y(o.ry || 0).S(o.k ?? 1);
  D.slab(0, 0, 0, W, H, o.d || .22, o.R ?? H / 2, o.c, .5, .07);
  D.card(E.tex('tag' + key, Math.round(W * 128), Math.round(H * 128),
    s, (g, w, h) => [].concat(s) .forEach((q, i, a) => text(g, q, o.left ? o.left * 128 : w / 2,
    h / 2 + (i - (a.length - 1) / 2) * px * 1.12 + px * .08,
    px, { c: o.tc || '#fff', w: o.w8 || 700, align: o.left ? 'left' : 'center' }))), 0, 0, (o.d || .22) / 2 + .012, W, H);
  D.pop();
};
// a phone with a chat; every message is its own solid bubble
export function phone(D, E, o) {
  D.push().T(o.x || 0, o.y || 0, o.z || 0).Y(o.ry || 0).Z(o.rz || 0).S(o.s || 1);
  const w = 5.3, h = 9.6;
  D.slab(0, h / 2, 0, w, h, .55, .85, C.ink, .85, .16).slab(0, h / 2, .235, w - .34, h - .34, .1, .70, lin('#F7F9FC'), .3, .02);
  const top = h - .2, gr = lin('#E4E8EE'), bl = lin('#2F6BFF');
  D.cyl(-1.85, top - .72, .36, .42, .12, .05, C.orange, .5);
  D.card(coinTex(E), -1.85, top - .72, .43, .66, .66);
  D.card(E.tex('hdr', 520, 160, 1, (g, W, H) => {
    text(g, 'Bitcoin friend', 6, 54, 62, { align: 'left', c: '#1A1A1A' });
    text(g, 'Signal chat', 6, 116, 48, { align: 'left', c: '#7A8594', w: 600 });
  }), .55, top - .74, .30, 3.5, 1.08);
  D.box(0, top - 1.38, .285, w - .5, .03, .02, .008, lin('#D9DEE6'), 0);
  const ms = [['buy', 1, 1.5, .82, 0], [['1.  $50', '2.  $100', '3.  $200', '4.  $500'], 0, 2.35, 2.55, .82], ['1', 1, .86, .82,
    3.55], [['Pay your friend $50.', '1.  I\u2019ve paid'], 0, 4.50, 1.45, 4.55], ['1', 1, .86, .82, 6.18]];
  ms.forEach(([s, me, W, H, y], i) => {
    const k = pop2(o.t, o.times[i]);
    if (k <= .02) return;
    const px = i === 3 ? 54 : 62, L = [].concat(s), x = me ? w / 2 - .42 - W / 2 : -w / 2 + .42 + W / 2;
    D.push().T(x + (me ? 1 : -1) * W / 2, top - 1.62 - y - (i > 0 ? .10 * i : 0), .30).S(k).T((me ? -1 : 1) * W / 2, -H / 2, 0);
    D.slab(0, 0, .06, W, H, .2, .36, me ? bl : gr, .4, .06);
    D.card(E.tex('msg' + i, Math.round(W * 128), Math.round(H * 128),
      1, (g, a, b) => L.forEach((q, j) => text(g, q, L.length > 1 ? 34 : a / 2, b / 2 + (j - (L.length - 1) / 2) * px * 1.18 + 5,
      px, { c: me ? '#fff' : '#1A1A1A', w: 700, align: L.length > 1 ? 'left' : 'center' }))), 0, 0, .172, W, H);
    D.pop();
  });
  o.extra?.(D);
  D.pop();
}
const pop2 = (t, a) => {
  const x = t - a;
  if (x <= 0) return 0;
  const w = 2 * PI * 3.2, z = .55, d = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * x) * (Math.cos(d * x) + z * w / d * Math.sin(d * x));
};
// the seller's spare phone: an old Android on its charger, with a cracked corner and a strip of tape that says what it is
export function sparePhone(D, E, o) {
  const w = 4.4, h = 8.1, y0 = .42, on = clamp(o.on ?? 1), dark = lin('#2A313B');
  D.push().T(o.x || 0, o.y || 0, o.z || 0).Y(o.ry || 0).S(o.s || 1);
  const wire = [[.9, .14, -.7], [2.6, .12, -2.0], [5.2, .12, -2.7], [9.0, .12, -2.4], [16, .12, -3.2]];
  for (let i = 1; i < wire.length; i++) D.tube(...wire[i - 1], ...wire[i], .10, C.ink, .4);
  D.slab(0, .30, .10, 3.0, .60, 1.7, .26, dark, .5, .10);
  D.push().T(0, y0, 0).X(-.05);
  D.slab(0, h / 2, 0, w, h, .50, .62, lin('#3A4452'), .85, .14)
    .slab(0, h / 2, .235, w - .26, h - .26, .08, .50, C.ink, .9, .02) .box(w / 2 + .02, h * .70, 0, .10, 1.1, .18, .04, dark, .6);
  if (on > .02) D.push().T(0, h / 2, .285).S(1, on, 1)
    .card(E.tex('spare', 828, 1568, 1, spareScreen), 0, 0, 0, w - .26, h - .26, { glow: .75 * on }).pop();
  D.cyl(0, h - .52, .30, .13, .04, .015, C.ink, 1);
  for (const c of [[[2.03, 7.80], [1.76, 7.50], [1.84, 7.20], [1.62, 6.92]], [[1.76, 7.50], [1.50, 7.53], [1.34, 7.38]], [[1.84,
    7.20], [2.05, 7.04]], [[1.90, 7.64], [2.02, 7.50]]]) for (let i = 1; i < c.length; i++) D.tube(...c[i - 1], .31, ...c[i],
    .31, .02, C.white, 0);
  D.push().T(-1.72, h - .42, .36).Z(.46).slab(0, 0, 0, 2.9, .84, .05, .05, lin('#FFE9A8'), .1,
    .01) .card(E.tex('spareTape', 580, 168, 1, (g, W, H) => text(g, 'SPARE', W / 2, H / 2 + 9, 118)), 0, 0, .035, 2.9, .84).pop();
  D.pop();
  D.pop();
}
const spareScreen = (g, W, H) => {
  g.fillStyle = '#0F1720';
  g.beginPath();
  g.roundRect(0, 0, W, H, 98);
  g.fill();
  text(g, 'Bitcoin Buddy', W / 2, 296, 98, { c: '#fff' });
  [['#0FA3A3', 2], ['#FFCF3F', 1], ['#FF5C8A', 3]].forEach(([c, n], i) => {
    const y = 470 + i * 190;
    g.fillStyle = '#1B2632';
    g.beginPath();
    g.roundRect(48, y - 78, W - 96, 156, 44);
    g.fill();
    g.fillStyle = c;
    g.beginPath();
    g.arc(134, y, 42, 0, 7);
    g.fill();
    g.fillStyle = '#17A673';
    g.beginPath();
    g.roundRect(216, y - 44, 224, 88, 44);
    g.fill();
    g.strokeStyle = '#fff';
    g.lineWidth = 16;
    g.lineCap = g.lineJoin = 'round';
    g.beginPath();
    g.moveTo(294, y + 2);
    g.lineTo(318, y + 24);
    g.lineTo(364, y - 20);
    g.stroke();
    g.fillStyle = '#F7931A';
    for (let k = 0; k < n; k++) {
      g.beginPath();
      g.arc(522 + k * 98, y, 39, 0, 7);
      g.fill();
    }
  });
  g.fillStyle = '#263341';
  g.beginPath();
  g.roundRect(84, 1066, W - 168, 148, 74);
  g.fill();
  text(g, 'In early testing', W / 2, 1148, 84, { c: '#fff', w: 700 });
  // the three buttons at the foot of an Android screen
  g.strokeStyle = '#8A95A3';
  g.lineWidth = 11;
  g.beginPath();
  g.moveTo(222, 1428);
  g.lineTo(178, 1456);
  g.lineTo(222, 1484);
  g.closePath();
  g.stroke();
  g.beginPath();
  g.arc(W / 2, 1456, 30, 0, 7);
  g.stroke();
  g.beginPath();
  g.roundRect(600, 1428, 56, 56, 8);
  g.stroke();
};
// a front page that shouts
export function newspaper(D, E, o) {
  const w = 4.2, h = 5.0, k = o.k ?? 1;
  if (k <= .02) return;
  D.push().T(o.x, o.y, o.z).Y(o.ry || 0).X(o.rx || 0).Z(o.rz || 0).S(k);
  D.slab(0, 0, 0, w, h, .08, .06, lin('#F8F5EC'), .1, .02);
  D.card(E.tex('news', 1260, 1500, 1, (g, W, H) => {
    const fit = (s, y, px, w8 = 800) => {
      g.font = `${w8} ${px}px ${FONT}`;
      text(g, s, W / 2, y, px * Math.min(1, (W - 110) / g.measureText(s).width), { w: w8 });
    };
    fit('THE NEWS', 118, 150, 700);
    g.fillRect(55, 208, W - 110, 14);
    fit('QUANTUM', 384, 330);
    fit('WILL BREAK', 632, 330);
    fit('BITCOIN!', 876, 330);
    g.fillRect(55, 1012, W - 110, 8);
    // the picture: a coin with a crack through it
    g.fillStyle = '#DCD6C6';
    g.fillRect(55, 1060, 520, 380);
    g.fillStyle = '#F7931A';
    g.beginPath();
    g.arc(315, 1250, 150, 0, 7);
    g.fill();
    g.strokeStyle = '#DCD6C6';
    g.lineWidth = 26;
    g.lineJoin = 'miter';
    g.beginPath();
    [[335, 1080], [275, 1180], [350, 1250], [280, 1330], [310, 1425]].forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y));
    g.stroke();
    g.fillStyle = 'rgba(26,26,26,.30)';
    for (let i = 0; i < 6; i++) {
      g.beginPath();
      g.roundRect(630, 1070 + i * 64, i === 5 ? 320 : 570 - (i % 2) * 50, 32, 16);
      g.fill();
    }
  }), 0, 0, .046, w, h, { g: .05 });
  D.pop();
}
