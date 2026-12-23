// One bitcoiner and the forty friends they helped: the quantum scare arrives, and everybody holds.
import { Draw } from './engine.js';
import { C, bigB, smallB, coin, wear, specs } from './cast.js';
import { word, at, MARK } from './timeline.js';
import { PI, clamp, lerp, ez, inn, kick, path, pop, hash, blink, shake, hops, up, leap, loud, mix3, lin } from './lib.js';
import { bubble, coinTex, newspaper, quantum } from './props.js';
const H = MARK.scare, WARM = MARK.warm, SHOT = MARK.shot, BEAT = at(1, 2), COLD = lin('#66789A');
const COLS = [C.rose, C.yellow, C.plum, C.ink, C.red, C.blue, C.green, C.white, lin('#F26B3A')], HATS =
  ['bun', 'cap', 'glasses', 'tache', 'phones', 'bow'], HATC = [C.plum, C.red, C.white, C.white, C.white, C.yellow];
// row by row, how far from the middle they stand: twenty on each side, and nobody hides behind the one who helped them.
// Then, from left to right in each row, everybody's colour and what they wear.
const ROWS = [[3.5, 6.5, 9.5, 12.5], [5.3, 8.5, 11.7, 14.9], [4.0, 7.3, 10.7, 14.1], [6.0, 9.6, 13.1, 16.7],
  [4.4, 8.2, 12.0, 15.8]];
const COLOUR = '07531864' + '31864207' + '64207531' + '07531864' + '31864207';
const WEARS = '-1-32415' + '2-4--5-0' + '-05--324' + '1--10-53' + '0-2-3-4-';
const near = (d, z = 1) => Math.hypot(d, z);
// x, z: the place in the crowd; px, pz: the place in the photo, and q when they set off for it; d, w: distance from the middle,
// and how long the warmth takes to get there
export const FRIENDS = ROWS.flatMap((a, r) => [-1, 1].flatMap(side => (side < 0 ? a.toReversed() : a)
  .map(x => [side * x, r, side * (3.1 + 2.25 * a.indexOf(x)) + .12 * r]))).map(([x, r, px], k) => {
  const z = -4.2 - r * 3.4 + .011 * x * x, w = WEARS[k], hat = HATS[w];
  return { k, r, x: x + (hash(k) - .5) * .4, z, px, pz: -2.5 - r * 1.75, c: COLS[COLOUR[k]], s:
    .86 + hash(k + 2) * .10, ry: -x * .014, wear: hat ? wear[hat](HATC[w]) : null, lift: { bun: .36, cap: .05 }[hat] || 0, d:
    near(x, z + 3), q: 71.2 + hash(k + 60) * .3 + r * .04, w: (Math.sqrt(400 + 56 * near(x, z - 1)) - 20) / 28 };
});
const ASKER = 2, FRONT = [-5.4, 1.7];
// for the photo the floor lifts each row a step higher than the one in front
const rise = (t, r) => 1.7 * r * ez(t, 72.22 + r * .05, 72.72 + r * .05);
const mix2 = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
export function crowd(D, E, t) {
  const tex = coinTex(E), forty = word('n7', 25), start = word('n7', 27), ask = word('b2', 0), joy = at(34), sway =
    ez(t, 72.7, 73.0) * (1 - ez(t, 74.2, 74.5)) * Math.sin(PI * (t - at(35)) / BEAT);
  // the one who helped them all
  const hp = t < 64 ? hops(t, [[60.05, -11.3, -2.5], [60.45, -5.0, -2.6], [60.85, 0, 1.0]], 2.2) :
    hops(t, [[WARM - .46, 0, 1.0], [WARM, 0, 1.0, 1.4]]), calm = t > H && t < WARM, to = calm && t > 66.0 ? [-.52, -.42] :
    [0, -.1];
  bigB(D, { x: hp.x, z: hp.z, y: hp.y + leap(t, joy - .34, .34, .6), c: C.teal, bend: t < 61 ? hp.bend * .3 : 0, rz: .05 * sway +
    .045 * ez(t, 66.0, 66.3) * (1 - ez(t, 68.4, 68.6)), sq: hp.sq +
    .03 * Math.sin(t * 8) * ez(t, 61.2, 61.5) * (1 - ez(t, 63.2, 63.6)), extra: specs,
    face: { look: mix2(mix2([.25 * Math.sin(t * 2.2) * (1 - ez(t, 63.2, 63.6)), -.1], [.05, .62], ez(t, 65.0, 65.2)), to,
    ez(t, 65.95, 66.15)), top: Math.max(blink(t, 70), calm ? .20 : .12), bot: .3, pupil: .66 } });
  for (let r = 1; r < ROWS.length && t > 72.2; r++) {
    const top = rise(t, r);
    if (top > .05) D.box(0, top / 2 - .05, -2.5 - r * 1.75, 22.6, top + .1, 1.74, Math.min(.08, top / 2), C.paper, .25);
  }
  for (const f of FRIENDS) {
    const a = forty - .22 + f.d * .034;
    if (t < a) continue;
    const h1 = hash(f.k + 60), h2 = hash(f.k + 90), tw = WARM + f.w, me = f.k === ASKER, q = f.q, from = me ? FRONT : [f.x, f.z];
    const fear = ez(t, H - .05, H + .08) * (1 - ez(t, tw - .02, tw + .16)), glad = ez(t, tw, tw + .2);
    const p = me && t < 67 ? hops(t, [[65.68, f.x, f.z], [66.04, ...FRONT, 1.3]]) :
      hops(t, [[q, ...from], [q + .36, (from[0] + f.px) / 2, (from[1] + f.pz) / 2], [q + .72, f.px, f.pz]], .75);
    const peek = f.r === 4 && f.k % 3 === 0 ? leap(t, SHOT - .36, .76, 1.5) : 0;
    const y = up(t, a, 5, 2.2) + Math.max(0, kick(t, a + .35 + hash(f.k + 5) * .5, 2.1, .16)) * .5 + p.y +
      leap(t, H + .01 + h1 * .06, .30, .55) + leap(t, tw, .44, .8) + leap(t, joy - .34, .34, .7) + peek + rise(t, f.r);
    // where they look: at the one who helped them, up at the machine, and into the lens
    const home = [clamp(-p.x * .05, -.45, .45), .2], sky = [clamp(-p.x * .05, -.5, .5), .60], lens =
      [clamp(-p.x * .015, -.2, .2), .16];
    let look = mix2(home, sky, ez(t, 64.7 + h1 * .3, 64.95 + h1 * .3));
    if (t > 67.6) look = mix2(sky, [h2 > .5 ? .5 : -.5, .15],
      ez(t, 67.7 + h1 * .6, 67.85 + h1 * .6) * (1 - ez(t, 68.3 + h1 * .3, 68.45 + h1 * .3)));
    if (me && t > 66) look = [.55, .52];
    look = mix2(mix2(look, home, ez(t, tw - .05, tw + .12)), lens, ez(t, 73.1 + h2 * .3, 73.3 + h2 * .3));
    // the coin they started with: it rattles, it flies up, and it always comes back down on the same head
    const ck = pop(t, start + .02 + f.d * .014), cu = clamp((t - tw - .04) / .56), cs = 1.06;
    smallB(D, { x: p.x + .025 * fear * Math.sin(t * 47 + f.k), z: p.z, y, c: f.c, s: f.s, ry: f.ry, rz:
      .024 * fear * Math.sin(t * 52 + f.k * 2.1) + (f.px * .007 * ez(t, 72.0, 72.4)) + .085 * sway, sq:
      p.sq - .08 * fear + (me ? .07 * loud('b2', t, ask) : 0), eyeS: 1 + .15 * fear, wink: f.k % 11 === 3 && t > 74.3 ? 1 : 0,
      face: { look, top: Math.max(blink(t, f.k), .08), bot: .30 * glad, pupil: .70 - .20 * fear }, extra: d => {
      f.wear?.(d);
      if (ck > .02) coin(d, { y: 3.9 + f.lift + .63 * cs + leap(t, H + .03, .36, .5) + leap(t, tw + .04, .56, 2.2), s: cs * ck,
        ry: 2 * PI * cu * (cu < 1 ? 1 : 0), rz: .16 * fear * Math.sin(t * 31 + f.k * 3) }, tex);
    } });
  }
}
// sheets of the same front page, drifting down between them; the warmth blows them away
export const SHEETS = Array.from({ length: 13 }, (_, i) => {
  const front = i % 4 === 0, side = (hash(i + 200) - .5) * 30, x = front ? Math.sign(side) * Math.max(8.5, Math.abs(side)) : side;
  const z = front ? 4.4 : -6.3 - Math.floor(hash(i + 220) * 4) * 3.5; // the front ones keep clear of the faces
  return { x, z, t: H + .5 + hash(i + 240) * 1.7, a: hash(i + 260) * 6, w: (Math.sqrt(400 + 56 * near(x, z - 1)) - 20) / 28 };
});
const CAM = [[59.9, .1, 7.4, 36.0, .1, 4.5, -1], [61.1, 0, 18.2, 40.4, 0, 2.7, -7], [63.4, 0, 18.4, 41.2, 0, 2.6, -7.2],
  [64.95, 0, 12.2, 48.4, 0, 6.8, -3], [65.8, 0, 12.0, 47.6, 0, 6.8, -3], [66.4, -2.6, 5.5, 30.5, -2.6, 4.6, 0],
  [67.6, -2.7, 5.4, 29.8, -2.7, 4.6, 0], [68.35, 0, 12.2, 47.6, 0, 6.6, -3], [69.0, 0, 12.2, 47.0, 0, 6.6, -3],
  [70.5, 0, 17.6, 42.8, 0, 3.0, -7], [71.2, 0, 17.5, 42.4, 0, 3.0, -7], [72.5, 0, 12.4, 41.6, 0, 6.0, -4],
  [75.1, 0, 12.1, 40.0, 0, 6.0, -4]];
const RAD = [[60.5, 20, -2], [61.0, 24, -9], [65.7, 24, -9], [66.3, 16, -1], [67.6, 16, -1], [68.3, 24, -9], [71.4, 24,
  -9], [72.4, 18, -4]];
export const lensAt = t => path(t, CAM);
// the camera's flash: full white on the beat, gone a third of a second later
export const flash = t => ez(t, SHOT - .035, SHOT - .005) * (1 - ez(t, SHOT + .06, SHOT + .42));
function s7(E, t) {
  const D = new Draw(), cam = lensAt(t), [radius, fz] = path(t, RAD), P = MARK.paper, ask = word('b2', 0);
  crowd(D, E, t);
  // the machine: lowered on its cables, stopped with a jerk, and wound up again when nobody runs
  const my = 9.5 + (t < H ? 22 * (1 - clamp((t - 63.7) / (H - 63.7))) : t < 72 ? 26 * inn(t, 69.95, 70.95) :
    13 - 13.7 * (ez(t, 73.66, 74.0) - ez(t, 74.52, 74.8))), shy = t > WARM + .3, pose = t > 72;
  if (t > 63.7 && my < 21) quantum(D, E, { x: 0, y: my, z: -9, s: 1.32, rz: .05 * kick(t, H, .85, .10),
    face: { look: pose ? [0, .02] : shy ? [.55 * Math.sin((t - WARM) * 5), -.35] : [.45 * Math.sin((t - H) * 1.9), -.55], top:
    shy ? .05 : .30, bot: pose ? .32 : 0, tilt: shy ? -.10 : .28, pupil: pose ? .62 : shy ? .44 : .60 } });
  for (const s of SHEETS) {
    const u = clamp((t - s.t + 1.7) / 1.7), k = 1 - ez(t, WARM + s.w, WARM + s.w + .30);
    if (u <= 0 || k <= .02) continue;
    newspaper(D, E, { x: s.x + 1.5 * Math.sin(u * 8 + s.a) * (1 - u), y: 17 * (1 - u) + .06 + 3 * (1 - k), z: s.z, ry: s.a * .3 +
      .8 * Math.sin(u * 7 + s.a) * (1 - u), rx: lerp(.9 * Math.sin(u * 9 + s.a), -PI / 2, ez(u, .72, 1)), rz: .3 * Math.sin(s.a),
      k: .42 * k });
  }
  // the front page spins up to the lens, as in an old film
  const e = 1 - (1 - clamp((t - 63.36) / (P - 63.36))) ** 2.2, drop = 34 * Math.max(0, t - 64.95) ** 2, far = 14;
  if (t > 63.36 && drop < 8) {
    const f = [cam[3] - cam[0], cam[4] - cam[1], cam[5] - cam[2]], n = Math.hypot(...f), pitch = Math.asin(-f[1] / n);
    newspaper(D, E, { x: cam[0] + f[0] / n * far, y: cam[1] + f[1] / n * far + .32 - drop, z: cam[2] + f[2] / n * far, rx:
      -pitch, rz: (1 - e) * 15 + .045 * kick(t, P, 2.4, .2) - .03 + drop * .06, k: lerp(.03, .82, e) });
  }
  const said = (key, lines, x, y, z, a, b, w, tail) => bubble(D, E, key, lines, { x, y, z, w, k: pop(t, a, b, 2.6, .55), tail });
  said('broken', ['Is bitcoin', 'broken?'], -8.0, 4.2, 1.8, ask - .05, 67.72, 5.7, 1.5);
  said('sell', ['Should', 'I sell?'], -12.6, 4.9, -5.0, 67.98, 69.12, 4.3, .4);
  said('what', ['Quantum', 'what?'], 12.9, 4.9, -5.0, 68.20, 69.20, 5.0, -.6);
  said('over', ['Is it over?'], 6.4, 5.2, -3.4, 68.42, 69.10, 5.6, -.9);
  // cold light with the headline, warm light from the middle outwards
  const cold = ez(t, 63.35, 64.9) * (1 - ez(t, WARM + .1, WARM + .9)), base =
    mix3(C.mint, COLD, ez(t, 63.35, 64.9) * (1 - ez(t, WARM + .75, WARM + 1.25))), u = t - WARM;
  const sk = shake(t, [[H, .62], [WARM, .28], [at(34), .07]]), focus = ez(t, 63.3, 63.7) * (1 - ez(t, 65.0, 65.3));
  const dist = Math.hypot(cam[3] - cam[0], cam[4] - cam[1], cam[5] - cam[2]);
  return { D, cam: { eye: [cam[0] + sk[0], cam[1] + sk[1], cam[2]], at: [cam[3] + sk[0] * .6, cam[4] + sk[1] * .6, cam[5]], fov:
    .40, ap: lerp(.14, .05, focus), fd: lerp(dist, far, focus) }, floor: base, ripples: u > 0 &&
    u < 1.6 ? [{ x: 0, z: 1, r: 20 * u + 14 * u * u, c: C.mint }] : [], focus: [.3 * (1 - ez(t, 63, 64)), 4, fz], radius, key:
    1.02 - .34 * cold, sky: .60 - .06 * cold, keyC: mix3([1, .985, .96], [.80, .92, 1.12], cold), fade: flash(t) };
}
export default [[60.75, SHOT, s7]];
