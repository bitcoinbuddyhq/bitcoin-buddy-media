import { Draw } from './engine.js';
import { C, bigB, smallB, bot, coin, wear } from './cast.js';
import { word, wordEnd } from './timeline.js';
import { PI, clamp, lerp, ez, out, inn, spr, kick, keys, pop, hash, blink, shake, hops, fall, lookTo, mix3, lin } from './lib.js';
import { cctv, idCard, padlock, coinTex, playbook, text } from './props.js';
// ------------------------------------------------------------------ the exchange
const TX = 36.6, CUT = 28.93, VAULT = [TX - .1, 2.62, 1.02], CS = 1.5;
const CAMS = [[22.9, -2.6, 5.0, 0], [25.4, -4.2, 6.6, .10], [29.6, -3.2, 5.6, .05], [31.0, .6, 3.4, .18], [23.6, 3.0, 2.5, .24]];
export function s3(E, t, seen) {
  // with `seen`, only the tower is drawn: the camera pans past it before the scene starts
  const D = seen || new Draw(), id = word('n4', 13), trade = word('n4', 14), hold = word('n4', 17), coins = word('n4', 20),
    clunk = 28.30, slate = lin('#3A4452'), dark = lin('#232A34');
  const bp = [[20.9, 26.2], [21.16, 26.7, .2], [trade + .02, 26.7, .2, 0], [trade + .34, 28.6, .2], [trade + .60, 28.6, .2,
    0], [trade + .92, 25.2, .2], [hold - .05, 25.2, .2, 0], [hold + .28, 26.6, .2]];
  const h = hops(t, bp, 1.0), b = [h.x, h.y + 1.3, .2];
  const up = spr(t, 21.55, 1.2, .7);
  const coinP = (() => {
    const a = [h.x - .9, h.y + 4.9 + .12 * Math.sin(t * 4), .4], k = ez(t, hold + .30, coins + .10);
    return [lerp(a[0], VAULT[0], k), lerp(a[1], VAULT[1], k) + Math.sin(PI * k) * 2.6, lerp(a[2], VAULT[2], k)];
  })(), have = pop(t, wordEnd('n4', 16) - .1, 1e9, 3, .4);
  const flash = Math.max(0, 1 - Math.abs(t - id - .14) / .10);
  const target = t > hold + .2 ? coinP : [b[0], b[1], b[2]];
  // the tower
  const scan = [keys(t, [[0, 0], [22.05, .55], [22.55, -.62], [23.0, 0]], 4, .8), -.1], lockOn = ez(t, 23.0, 23.15), lk0 =
    lookTo([TX, 8.1], target, 9, .60), lookE = scan.map((v, i) => lerp(v, lk0[i], lockOn)), drop = (1 - up) * -1.5;
  D.push().T(0, drop, 0);
  D.slab(TX, 6.9, -1.6, 9.2, 14.6, 4.6, .8, slate, .45, .22);
  for (let i = 0; i < 2; i++) D.slab(TX, .35, -1.4, 10.4 - i * .5, .7 + i * .1, 5.2, .3, dark, .4, .12);
  D.push().T(TX, 8.1, .72);
  D.cyl(0, 0, 0, 2.15, .34, .12, dark, .7).ring(0, 0, .18, 1.86, .16, lin('#8A95A3'), .9);
  const wake = clamp((t - 21.95) / .25);
  D.eye(0, 0, .02, 1.62, lookE, lerp(1, .22 + .10 * (t > trade ? 1 : 0), wake) + blink(t, 31) * .5, lerp(1, .06, wake) * .9, 0,
    .36, slate, 2);
  D.pop();
  const sign = E.tex('sign', 1400, 220, 1, (g, w, H) => text(g, 'BIG EXCHANGE', w / 2, H / 2 + 12, 178, { c: '#fff' }));
  D.card(sign, TX, 5.25, .72, 7.0, 1.1, { glow: .35 });
  D.slab(VAULT[0], VAULT[1], .72, 3.7, 2.9, .30, .5, dark, .6, .1)
    .slab(VAULT[0], VAULT[1], .80, 3.2, 2.4, .18, .36, lin('#10141A'), .3, .03);
  D.slab(TX - 3.55, 2.5, .72, 1.5, .34, .12, .16, C.ink, .3, .03);
  const door = ez(t, clunk - .18, clunk);
  if (door > .02) {
    D.push();
    D.alpha = .20 * door * (1 - ez(t, 28.5, 28.8));
    D.slab(VAULT[0] + (1 - door) * 1.1, VAULT[1], 1.72, 3.25, 2.45, .08, .36, lin('#BFE3FF'), 1, .03);
    D.pop();
  }
  padlock(D, { x: VAULT[0] + 1.62, y: VAULT[1] - 1.35, z: 1.95, k: pop(t, clunk - .30, 1e9, 3, .5) * .85, open:
    1 - ez(t, clunk - .06, clunk + .02), rz: .12 * kick(t, clunk, 4, .15) });
  D.pop();
  if (seen) return;
  // the friend
  const sad = ez(t, clunk, clunk + .3);
  const lk = t < id - .3 ? [.55, .55] : t < trade ? [.45, .2] : t < hold ?
    [keys(t, [[0, .2], [trade + .1, -.6], [trade + .6, .6]], 6, .8), .25] : [.6, lerp(.5, .1, sad)];
  smallB(D, { ...h, z: .2, ry: .20, bend: h.bend + .012 * flash - .008 * sad, sq:
    h.sq - .10 * sad - .10 * kick(t, 23.12, 3, .22), eyeS: 1 + .12 * flash + .10 * kick(t, 23.12, 2, .2),
    face: { look: lk, top: clamp(Math.max(blink(t, 5), .10 + .34 * sad)), pupil:
    .66 - .16 * clamp(spr(t, trade, 4, .5)) * (t < hold ? 1 : .4) } });
  // the ID goes in
  const ip = pop(t, id - .02, 1e9, 3.4, .45), fly = ez(t, id + .42, id + .86);
  idCard(D, E, { x: lerp(29.6, TX - 3.55, fly), y: lerp(5.4, 2.5, fly) + Math.sin(PI * fly) * .8, z: lerp(1.6, .9, fly), k:
    ip * lerp(1.05, .38, fly) * (t > id + .88 ? 0 : 1), rz: lerp(.07, 0, fly) + .05 * kick(t, id, 3, .2), rx: -1.15 * fly, ry:
    .12 });
  // cameras come up and follow every move
  CAMS.forEach(([x, z, hh, dl], i) => cctv(D, { x, z, h: hh, k: spr(t, trade - .06 + dl, 2.6, .5), aim: t > hold + .3 ?
    coinP : [b[0] + .12 * Math.sin(t * 9 + i), b[1], b[2]] }));
  if (have > .02) coin(D, { x: coinP[0], y: coinP[1], z: coinP[2], s: have * CS,
    ry: (1 - ez(t, coins - .2, coins + .12)) * (t * 5 % (2 * PI)) * (t < coins ? 1 : 0) }, coinTex(E));
  const push = inn(t, 28.42, CUT) * .85 + .15 * ez(t, 28.42, CUT), sk = shake(t, [[21.75, .10], [clunk, .22], [id + .88, .08]]),
    wd = ez(t, 21.3, 22.6);
  const e0 = [lerp(33.35, 31.6, wd) + sk[0], lerp(4.7 + .5, 2.5, wd) + sk[1], lerp(30.7, 31.4, wd)], a0 =
    [lerp(33.35, 31.6, wd) + sk[0] * .6, lerp(3.8, 4.05, wd) + sk[1] * .6, 0];
  const e1 = [VAULT[0], VAULT[1], VAULT[2] + 1.55], a1 = [...VAULT];
  return { D, cam: { eye: e0.map((v, i) => lerp(v, e1[i], push)), at: a0.map((v, i) => lerp(v, a1[i], Math.min(1, push * 1.35))),
    fov: .40, ap: lerp(.10, .0, push), roll: 0 }, floor: C.grey, key: 1.02 + flash * 1.6, sky: .60 + flash, focus: [31.5, 5, 0],
    radius: 14, light: { az: -.72, el: .92 }, fade: flash * .55 };
}
// ------------------------------------------------------------------ person to person
const NET = (() => {
  const c = [C.rose, C.teal, C.yellow, C.plum, C.blue, C.red, C.green, lin('#8B5E3C'), lin('#FF8FB1'), lin('#3E7BFA'), C.slate,
    lin('#F26B3A'), C.teal, C.plum], w = ['bun', 'glasses', 'cap', 'tache', 'phones', 'bow', 'cap', 'glasses', 'bun', 'tache',
    'bow', 'phones', 'glasses', 'cap'], p = [[9.6, -2.2], [.4, -5.4], [15.6, -5.6], [9.4, -9.4], [-9.8, -7.2], [7.0,
    -13.2], [21.4, -10.4], [16.2, -14.2], [12.8, -18.4], [4.6, -20.6], [-.4, -17.4], [-13.2, -14.0], [-18.0, -8.6], [-13.0,
    -2.4]], par = [-1, -1, 0, 0, 1, 1, 2, 2, 3, 3, 5, 4, 4, 4];
  return p.map(([x, z], i) => ({ x, z, c: c[i], w: w[i], par: par[i], gen: i < 2 ? 0 : i < 6 ? 1 : 2, i }));
})();
const HAT = { bun: C.plum, glasses: C.white, cap: C.red, tache: C.white, phones: C.white, bow: C.yellow };
const B0 = [-4.2, 0], b0 = [3.4, .4];
export function s4(E, t) {
  const D = new Draw(), toss = word('n5', 3), spread = word('n5', 7), two = word('n5', 15), thing =
    word('n5', 16) + .12, tex = coinTex(E);
  const land = i => {
    const n = NET[i];
    return spread + .02 + n.gen * .52 + (i % 4) * .05 + .44;
  };
  const pull = 1 - Math.pow(1 - clamp((t - CUT) / 1.5), 4), P0 = [B0[0] - .3, 10.2, .9];
  const cat = 29.95; // the coin lands on B
  // first coin: into B's care, then over to the friend
  const topB = 7.95, topb = 4.62;
  let c;
  if (t < cat) {
    const u = clamp((t - 29.42) / (cat - 29.42));
    c = [P0[0], lerp(P0[1], topB, u * u), P0[2] * (1 - u)];
  } else if (t < toss) c = [P0[0], topB - .35 * kick(t, cat, 3, .3), 0];
  else {
    const u = clamp((t - toss) / .56);
    c = [lerp(P0[0], b0[0] - .9, u), lerp(topB, topb, u) + Math.sin(PI * u) * 2.4, b0[1] * u];
    if (u >= 1) c[1] = topb - .3 * kick(t, toss + .56, 3, .3);
  }
  const lk = [c[0], c[1]];
  const wave = (x, z) => clamp((t - 36.98 - Math.hypot(x + 3.6, z - 7) / 26) / .34), sink = (x, z) => -6.5 * wave(x, z) ** 2 - 0;
  const spinA = t < cat ? 0 : t < toss + .56 ? (t - toss > 0 ? (t - toss) / .56 * PI * 2 : 0) : 0;
  if (t < spread + 9 && sink(...b0) > -6.4) coin(D, { x: c[0], y: c[1] + (t > 36.9 ? sink(...b0) : 0), z: c[2], s:
    CS * lerp(1, .82, pull), ry: spinA }, tex);
  bigB(D, { x: B0[0], z: B0[1], y: -.0 + sink(...B0), ry: .16, sq: 1 - .10 * kick(t, cat, 3, .22) +
    .10 * kick(t, toss - .10, 3, .25), rz: -.05 * Math.sin(PI * clamp((t - toss + .1) / .5)), bend: .002 * Math.sin(t * 2),
    face: { look: t < spread ? lookTo([B0[0], 5], lk, 6) : [.5, -.1], top: Math.max(blink(t, 1), .1), pupil: .66 } });
  smallB(D, { x: b0[0], z: b0[1], y: sink(...b0), ry: -.12, sq: 1 - .16 * kick(t, toss + .56, 3, .22) +
    .12 * kick(t, spread - .06, 3, .25), bend: .004 * Math.sin(t * 2.2),
    face: { look: t < spread ? lookTo([b0[0], 1.3], lk, 6) : [.3, .3], top: Math.max(blink(t, 5), .08), pupil: .7 } });
  // friends start out pale; the coin brings the colour, the line stays
  for (const n of NET) {
    const L = land(n.i), src = n.par < 0 ? b0 : [NET[n.par].x, NET[n.par].z], st = L - .44, u = clamp((t - st) / .44), up =
      spr(t, 30.9 + n.gen * .10 + hash(n.i) * .25, 2, .6), on = clamp((t - L) / .16), sk = sink(n.x, n.z);
    if (up <= .01 || sk < -6.4) continue;
    const col = mix3(lin('#E3E7EC'), n.c, on), jump = t > L ? Math.max(0, kick(t, L + .02, 1.9, .28)) * 1.5 : 0;
    smallB(D, { x: n.x, z: n.z, y: -5.2 * (1 - up) + sk + jump, ry: (b0[0] - n.x) * .012, c: col, sq:
      1 - .18 * kick(t, L, 3, .22), extra: (d => {
      const k = wear[n.w](mix3(lin('#EEF1F4'), HAT[n.w], on));
      k(d);
    }), face: { look: t < L ? lookTo([n.x, n.z], src, 9, .5) : [clamp((b0[0] - n.x) * .06, -.5, .5), .25], top:
      Math.max(blink(t, n.i + 20), .08 + .22 * (1 - on)), pupil: .7 } });
    if (u > 0 && u < 1) coin(D, { x: lerp(src[0], n.x, u) - .9, y: topb + Math.sin(PI * u) * 3.0, z: lerp(src[1], n.z, u), s:
      1.15, ry: u * PI * 2 }, tex);
    else if (t >= L && t < 37.6) coin(D, { x: n.x - .9, y: topb + jump + sk + .25 * Math.max(0, kick(t, L, 2, .3)), z: n.z, s:
      1.05, ry: .1 }, tex);
    if (u > 0 && sk > -.5) {
      const a = src, e = [lerp(a[0], n.x, u), lerp(a[1], n.z, u)];
      D.push().S(1, .35, 1).tube(a[0], .02 + sk * 2, a[1], e[0], .02 + sk * 2, e[1], .13, C.orange, .5).pop();
    }
  }
  {
    const u = clamp((t - toss) / .56);
    if (u > 0 && wave(...B0) <= 0) D.push().S(1, .35, 1)
      .tube(B0[0], .02, B0[1], lerp(B0[0], b0[0], u), .02, lerp(B0[1], b0[1], u), .13, C.orange, .5).pop();
  }
  // two things
  const hy = t > 36.60 ? hops(t, [[36.66, -3.6, 7], [37.05, -3.6, 7]], 1.9) : { y: 0, sq: 1 };
  if (t > two - .5) bot(D, { x: -3.6, z: 7, y: fall(t, two, 13, .5) + hy.y, sq:
    hy.sq - .22 * Math.exp(-9 * Math.max(0, t - two)) * Math.cos(20 * (t - two)) * (t > two ? 1 : 0), s: 1.05, ry: .10, smile:
    ez(t, 36.75, 37.05), face: { look: [keys(t, [[0, .5], [36.5, 0]], 4), .0], top: blink(t, 41) } });
  if (t > thing - .5) playbook(D, E, { x: 3.7 + inn(t, 36.75, 37.35) * 17, z: 6.4, y: fall(t, thing, 13, .4), ry: -.18, rz:
    -.03 * kick(t, thing, 2.4, .18), s: .72 });
  const over = ez(t, 31.1, 32.6) * (1 - ez(t, 33.95, 35.0)), near = ez(t, 33.95, 35.0), sk =
    shake(t, [[cat, .06], [two, .16], [thing, .22], [37.05, .10]]);
  const eA = [P0[0], P0[1], P0[2] + 1.55], aA = P0, eB = [-.2, 6.4, 34], aB = [-.2, 4.2, 0], eC = [2.2, 19, 41], aC =
    [2.4, 1.4, -5.5], eD = [0, 5.4, 34.5], aD = [0, 3.0, 5];
  let eye = eA.map((v, i) => lerp(v, eB[i], pull)), at = aA.map((v, i) => lerp(v, aB[i], pull));
  eye = eye.map((v, i) => lerp(v, eC[i], ez(t, 31.1, 32.9)));
  at = at.map((v, i) => lerp(v, aC[i], ez(t, 31.1, 32.9)));
  eye = eye.map((v, i) => lerp(v, eD[i], near) + (sk[i] || 0));
  at = at.map((v, i) => lerp(v, aD[i], near) + (sk[i] || 0) * .6);
  const botIn = ez(t, 36.5, 37.4);
  eye = eye.map((v, i) => lerp(v, [-1.2, 4.6, 32][i], botIn));
  at = at.map((v, i) => lerp(v, [-1.2, 3.0, 4][i], botIn));
  return { D, cam: { eye, at, fov: .40, ap: lerp(0, lerp(.10, .30, near), pull) }, floor:
    mix3(lin('#F4F6F8'), C.pink, ez(t, 37.36, 37.72)), ripples:
    t > 37.0 ? [{ x: -3.6, z: 7, r: (t - 37.0) * 42 * clamp((t - 37.0) * 3 + .25), c: C.pink }] : [],
    focus: [lerp(1.5, 1.5, 0), 3, lerp(-2, -4, over)], radius: lerp(11, 23, over), bounce: .42 };
}
export default [[21.55, CUT, s3], [CUT, 37.75, s4]];
