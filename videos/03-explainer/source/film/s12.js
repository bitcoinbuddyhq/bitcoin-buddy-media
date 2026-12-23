import { Draw } from './engine.js';
import { C, bigB, smallB } from './cast.js';
import { word } from './timeline.js';
import { PI, clamp, lerp, ez, inn, spr, kick, keys, pop, hash, blink, shake, hops, fall, loud, mix3, lin } from './lib.js';
import { column, gold, book, bubble, tape } from './props.js';
const BOOKC = ['#2F6BFF', '#F0443A', '#17A673', '#7A3FF2', '#FFCF3F', '#0FA3A3', '#FF5C8A', '#1A1A1A'];
const BX = -3.0, SX = 3.3; // where the big B and the small b stand
export const T2 = () => {
  const rome = word('n2', 5) + .05, au = word('n2', 6) + .05, econ = word('n2', 7) + .06, hrs = word('n2', 9), lose =
    word('n3', 0);
  return { rome, au, econ, hrs, lose, shoot: word('n2', 4) + .5, snap: 19.05 };
};
const bookList = () => {
  const { econ, hrs } = T2(), L = [];
  for (let i = 0; i < 3; i++) L.push({ t: econ + i * .30, on: 1, i, x: SX + .1, z: 0, ry: (hash(i + 3) - .5) * .5 });
  let n = 0;
  const add = (x, z, k, t) => {
    L.push({ t, x: x + (hash(n) - .5) * .26, z: z + (hash(n + 50) - .5) * .2, y: k * .67, ry: (hash(n + 90) - .5) * .26, i: n +
      3 });
    n++;
  };
  const S = [[SX + 3.0, .2, 6], [SX - 2.5, .5, 5], [SX + .35, 2.9, 6]];
  const tot = 17;
  let q = 0;
  for (let k = 0; k < 6; k++) for (const [x, z, m] of S) if (k < m) { add(x, z, k, hrs + .10 + (q++ / tot) * 2.55); }
  return L;
};
let BK;
const NAMES = ['MONEY, VOL. 1', 'MONEY, VOL. 2', 'MONEY, VOL. 3', 'BEFORE MONEY', 'AFTER MONEY', '1971', 'MONEY, VOL. 9',
  'FOOTNOTES', 'MONEY, VOL. 12', 'SOUND MONEY', 'APPENDIX B', 'MONEY, VOL. 17', 'MORE MONEY', 'HOMEWORK', 'VOL. 23', 'ERRATA',
  'VOL. 31', 'INDEX', 'VOL. 40', 'READ ME'];
export function s12(E, t) {
  const D = new Draw(), K = T2();
  BK ||= bookList();
  const ask = word('b1', 0), hits = [[K.rome, .34], [K.au, .24], [K.econ, .20], [K.econ + .3, .14], [K.econ + .6, .14],
    ...BK.slice(3).map(b => [b.t, .05])];
  // ---- big B ----
  const joy = spr(t, ask + 1.15, 2.6, .35) * (1 - ez(t, K.shoot - 1.2, K.shoot - .4)), inh =
    ez(t, 7.0, 8.0) * (1 - spr(t, K.shoot - .03, 4, .5)), rant = clamp((t - K.shoot) * 4) * (1 - clamp((t - K.snap) * 6));
  const l = loud('B1', t, 8.75) * rant;
  const hello = t > 19.3, bx = lerp(0, BX, ez(t, 2.0, 3.2));
  const jump = t > ask + 1.2 && t < ask + 1.2 + .42 * 3 ? Math.abs(Math.sin((t - ask - 1.2) * PI / .42)) * .55 * joy : 0;
  const wave = kick(t, .95, 1.5, .10) * .10;
  let look = t < 2.1 ? [.05, -.05] : t < 6.9 ? [.58, -.42] : [.5, -.30];
  look = [keys(t, [[0, .02], [2.15, .60], [19.32, -.58, 6, .9], [19.72, .58, 6, .9], [20.12, .30, 5, .9]], 5, .85),
    keys(t, [[0, -.04], [2.15, -.30], [19.32, -.12, 6, .9]], 5, .85)];
  const shut = clamp(ez(t, 7.0, 7.4) - ez(t, K.shoot - .1, K.shoot)) * .8 + rant * .66 * ez(t, K.shoot + .7, K.shoot + 1.2);
  bigB(D, { x: bx, y: jump, ry: lerp(.05, .20, ez(t, 2, 3)), rz: wave + inh * .13 - rant * .03 + .02 * Math.sin(t * 9) * rant,
    bend: inh * .012 - rant * .004 + .003 * Math.sin(t * 1.8), sq: 1 + inh * .07 - .05 * rant * l - jump * 0 +
    .10 * kick(t, .35, 2.4, .2) + .05 * kick(t, K.snap, 3, .2), mouth: t > K.shoot - .2 ? lerp(1, .80 + .32 * l, rant) : 1 +
    inh * .05 + .10 * loud('B3', t, 19.45), eyeS: 1 + .12 * joy + .06 * (hello ? 1 : 0), brow: hello ? -.25 :
    keys(t, [[0, 0], [ask + 1.1, -.16], [7.0, .1]], 3), browY: .20 * joy + .16 * (hello ? spr(t, 19.3, 3) : 0) - rant * .02,
    face: { look, top: clamp(Math.max(blink(t, 1) * (joy > .5 ? 0 : 1), .10 - joy * .2 + shut)), pupil: .62 +
    .22 * joy - (hello ? .14 : 0), bot: joy > .3 ? .12 * joy : 0 } });
  // ---- small b ----
  const inPath = [[2.2, 13.2, 1], [2.62, 10.2, .8], [3.02, 7.4, .5], [3.42, 5.1, .2], [3.80, SX, 0]];
  let h = hops(t, inPath, 1.25);
  const push = ez(t, K.shoot + .35, K.shoot + .75) * .35, gone = t > K.lose - .15;
  const bored = ez(t, 13.9, 15.2), sleep = ez(t, 15.6, 16.8);
  if (!gone) {
    const load = [0, 1, 2].reduce((a, i) => a + spr(t, K.econ + i * .3, 4, .4) * .085, 0);
    const start = kick(t, K.rome, 3, .2) * .10 + kick(t, K.au, 3, .2) * .06;
    const ql = loud('b1', t, ask);
    smallB(D, { x: h.x + push, y: h.y + Math.max(0, kick(t, K.rome + .02, 2.2, .3)) * .55, z: h.z, ry: -.16, sq:
      h.sq - start * .4 + ql * .06, bend: h.bend + .010 * ql + .012 * push * Math.sin(t * 8) * clamp(1 - bored) +
      .004 * Math.sin(t * 2.1), rz: -.05 * push, stem: 1 - load, eyeS: 1 + .10 * spr(t, K.rome, 4, .4) * (1 - bored),
      face: { look: [keys(t, [[0, -.5], [K.shoot + .2, -.6], [K.rome, .55], [K.au, -.55], [K.econ, 0], [K.econ + 1.2, -.3]], 5,
      .8), keys(t, [[0, .32], [K.shoot + .2, .1], [K.rome, .3], [K.au, -.2], [K.econ, .62], [K.econ + 1.2, .1]], 5, .8)], top:
      clamp(Math.max(blink(t, 5), .10 + .42 * bored + .5 * sleep)), pupil: .66 - .10 * spr(t, K.rome, 4, .4) * (1 - bored) } });
  }
  if (t > K.lose - .2) {
    const p = hops(t, [[K.lose + .05, SX + 1.2, -2.6], [K.lose + .42, SX + 5.0, -2.9], [K.lose + .80, SX + 7.4, -2.2], [K.lose +
      1.35, SX + 7.4, -2.2, 0], [K.lose + 1.72, SX + 10.4, -1.6], [K.lose + 2.08, SX + 13.6, -1], [K.lose + 2.44, SX + 16.8,
      -.6], [K.lose + 2.80, SX + 20.2, 0], [K.lose + 3.16, SX + 23.4, .2]], 1.35);
    const back = clamp(ez(t, K.lose + .82, K.lose + .98) - ez(t, K.lose + 1.28, K.lose + 1.4));
    smallB(D, { ...p, ry: lerp(.35, -.35, back),
      face: { look: [lerp(.62, -.62, back), lerp(.05, .25, back)], top: .1 + .2 * back, pupil: .64 } });
  }
  // ---- everything that lands on the friend ----
  if (t > K.shoot) {
    const Lmax = 34, L = t < K.snap ? Math.min(Lmax, (t - K.shoot) * 21) : Lmax * (1 - inn(t, K.snap, K.snap + .34));
    tape(D, E, { t: t * (1 - 0), L, feed: t < K.snap ? (t - K.shoot) * 7 +
      14 * (1 - Math.exp(-(t - K.shoot) * 2)) : (K.snap - K.shoot) * 7 + 14 + (Lmax - L) * -1, x0: BX + .22, z0: 0 });
  }
  if (t > K.rome - .5) {
    const y = fall(t, K.rome, 15, .35);
    column(D, { x: SX + 5.15, y, z: -1.6, rz: -.05 * kick(t, K.rome, 2.2, .14) });
  }
  if (t > K.au - .5) {
    const gx = -.05, gz = 2.7;
    [[-1.35, 0, 0], [1.35, 0, 0], [0, .76, 0]].forEach(([x, y, z],
      i) => gold(D, { x: gx + x * .98, y: y + fall(t, K.au + i * .09, 14, .3), z: gz + z, ry: (i - 1) * .06 }));
  }
  for (const b of BK) {
    if (t < b.t - .45) continue;
    let y;
    if (b.on) {
      const top = (3.62 - [0, 1, 2].reduce((a, i) => a + spr(t, K.econ + i * .3, 4, .4) * .085 * 3.4, 0)) + b.i * .67;
      const drop = inn(t, K.lose - .1, K.lose + .22);
      y = Math.max(top * (1 - drop) + (b.i * .67 + 0) * drop, 0) + fall(t, b.t, 12, .15);
    } else y = b.y + fall(t, b.t, 12, .22);
    book(D, E, { x: b.x + (b.on ? push : 0), y, z: b.z, ry: b.ry, rz: b.on ? .03 * Math.sin(t * 5 + b.i) * (gone ? 0 : 1) : 0, c:
      lin(BOOKC[b.i % 8]), title: NAMES[b.i % 20], tc: b.i % 8 === 4 ? '#1A1A1A' : '#fff' });
  }
  // ---- speech ----
  bubble(D, E, 'ask', ['So… should I get', 'some bitcoin?'], { x: SX + 2.5, y: 4.3, z: .3, w: 7.0, k: pop(t, ask - .05, 7.35),
    tail: -2.4, rz: .015 * Math.sin(t * 3) });
  bubble(D, E, 'hello', '…hello?', { x: BX + 3.6, y: 6.1, z: .4, w: 4.0, k: pop(t, 19.42, 20.9), tail: -1.2 });
  // ---- time runs: the sun goes round while the homework piles up ----
  const lapse = ez(t, K.hrs + .05, K.hrs + 2.75), spin = lapse * PI * 2 * 3, nite =
    clamp(Math.sin(PI * clamp((t - K.hrs) / 2.8))) * (.5 - .5 * Math.cos(spin));
  const wide = ez(t, K.hrs, K.hrs + 2.4), sk = shake(t, hits), pan = ez(t, 20.0, 21.7);
  const intro = ez(t, 1.7, 3.3);
  const eye = [lerp(-.2, .15, intro) + sk[0] + pan * 33, lerp(4.0, 4.7, intro) + sk[1] + wide * .5, lerp(25.6, 29.5, intro) +
    wide * 1.2 - 1.3 * ez(t, ask + 1, ask + 1.5) * (1 - ez(t, 6.9, 7.8))], at =
    [lerp(.1, .35, intro) + sk[0] * .6 + pan * 33, lerp(3.05, 3.45, intro) + sk[1] * .6 + wide * .35, 0];
  const floor = mix3(mix3(C.sky, lin('#33508F'), nite * .85), C.grey, pan);
  return { D, cam: { eye, at, fov: .40, ap: .10 }, floor, light: { az: -.72 + spin, el: .92 - .25 * nite }, key:
    1.02 - .35 * nite, sky: .60 - .18 * nite, focus: [lerp(.8, 1.4, intro) + pan * 30, 3, 0], radius: 11.5 };
}
