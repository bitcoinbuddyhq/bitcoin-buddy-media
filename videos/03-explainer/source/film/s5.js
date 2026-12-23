import { Draw } from './engine.js';
import { C, bigB, smallB, bot, coin, wear } from './cast.js';
import { word, MARK } from './timeline.js';
import { PI, clamp, lerp, ez, inn, spr, kick, path, pop, hash, blink, shake, hops, fall, lookTo, lin } from './lib.js';
import { bubble, coinTex, text, phone, sparePhone, tower, tag } from './props.js';
export const S5 = { a: 37.75, end: 52.55 };
const FR = [[-6.2, -1.6, C.teal, 'glasses', C.white], [5.6, -1.6, C.yellow, 'phones', C.white], [9.3, -.7, C.rose, 'bun',
  C.plum]];
const gone = (t, a, H = 8) => -H * inn(t, a, a + .42), up = (t, a, H = 8, f = 1.9) => -H * (1 - Math.min(1.2, spr(t, a, f, .62)));
export function s5(E, t) {
  const D = new Draw(), tex = coinTex(E), W =
    { jug: word('n6', 12), hand: word('n6', 16), withb: word('n6', 17), paid: word('n6', 29), owed: word('n6', 32), runs:
    word('n6', 35), comp: word('n6', 45), mid: word('n6', 48) };
  const drop = W.hand + .22, ph = 42.92, bd = 45.55, lp = 48.45, tw = W.comp + .12, bonk = W.mid + .10;
  // ---- B: juggles, drops it all, then can relax ----
  const by = up(t, 37.85, 9), jugg = clamp((t - 38.5) * 2) * (1 - clamp((t - drop) * 6)), fast = 1 +
    .55 * ez(t, W.jug - .3, W.jug + .3);
  const ph0 = (t - 38.4) * .78 + .32 * Math.max(0, t - W.jug);
  const bpos = path(t, [[0, .3, 0], [42.6, .3, 0], [43.3, -6.6, -1.2], [50.4, -6.6, -1.2], [51.0, -6.2, 0]]);
  const dizzy = clamp((t - drop) * 5) * (1 - ez(t, 43.3, 43.8)), calm = ez(t, 45.9, 46.4);
  const talk = [[39.15, -1], [39.95, 1], [40.86, 1.5], [41.45, -1]], who = talk.filter(q => t >= q[0]).at(-1) || talk[0];
  let bl = t < 39.1 ? [0, .5] : t < drop ? (Math.sin((t - who[0]) * 9) > -.2 &&
    t - who[0] < .5 ? [who[1] * .4, -.45] : [.5 * Math.sin(ph0 * 9), .5]) : dizzy > .3 ?
    [.45 * Math.cos(t * 9), .45 * Math.sin(t * 9)] : t < 45.6 ? [.6, 0] : t < 48.4 ? [.6, .05] : [.6, -.2];
  bigB(D, { x: bpos[0], z: bpos[1], y: by, ry: lerp(.06, .26, ez(t, 42.6, 43.3)), rz: jugg * .07 * Math.sin(t * 6.4 * fast) +
    .05 * kick(t, drop, 2, .15), bend: jugg * .004 * Math.sin(t * 6.4 * fast + 1), sq: 1 +
    jugg * .035 * Math.sin(t * 12.8 * fast) - .14 * kick(t, drop + .05, 2.4, .2) +
    .05 * kick(t, 37.95 + .3, 2, .2) - .08 * kick(t, tw, 3, .2), mouth: 1, brow: lerp(-.22 * jugg, -.07, calm), browY:
    .06 * jugg + .05 * calm, eyeS: 1 + .08 * jugg,
    face: { look: bl, top: clamp(Math.max(blink(t, 1), .08 + .30 * dizzy + .10 * calm)), bot:
    .26 * calm * (1 - ez(t, tw - .1, tw)) * (1 - 0), pupil: .62 - .10 * jugg } });
  // the friends who all want something at once
  FR.forEach(([x, z, c, w, hc], i) => {
    const y = up(t, 38.0 + i * .10, 6) + gone(t, 42.55 + i * .06, 6);
    if (y < -5.6) return;
    const sp = [39.15, 39.95, 40.8][i], hop = Math.max(0, kick(t, sp, 2, .2)) * .8;
    smallB(D, { x, z, y: y + hop, c, ry: -x * .02, extra: wear[w](hc), sq: 1 - .10 * kick(t, sp + .24, 3, .2),
      face: { look: lookTo([x, 1.3], [0, 7 + 2 * Math.sin(ph0 * 6)], 8), top: Math.max(blink(t, i + 60), .08), pupil: .68 } });
  });
  bubble(D, E, 'q1', 'I paid!', { x: -6.6, y: 4.5, z: -1.2, w: 3.5, k: pop(t, 39.15, 41.2), tail: -.6 });
  bubble(D, E, 'q2', 'Did it arrive?', { x: 7.3, y: 4.4, z: -1.2, w: 5.8, k: pop(t, 39.95, 41.0), tail: -2.1 });
  bubble(D, E, 'q3', 'How much was it?', { x: 8.2, y: 4.5, z: -.7, w: 7.7, k: pop(t, 40.86, 42.35), tail: .1, lean: .25 });
  bubble(D, E, 'q4', '…I think.', { x: -6.8, y: 4.5, z: -1.2, w: 4.3, k: pop(t, 41.45, 42.4), tail: -.6 });
  // the things in the air
  const items = 6;
  if (t > 38.35 && t < 43.1) for (let i = 0; i < items; i++) {
    const q = (d => {
      const f = ((d + i / items) % 1 + 1) % 1;
      const bx = bpos[0] - .1;
      if (f < .70) {
        const u = f / .70;
        return [bx + lerp(2.1, -2.1, u), 7.7 + 4.0 * 4 * u * (1 - u) * .98];
      }
      const u = (f - .70) / .30;
      return [bx + lerp(-2.1, 2.1, u), 7.7 - .25 * Math.sin(PI * u)];
    });
    let [x, y] = q(ph0), rz = ph0 * 7 + i;
    const a = clamp((t - 38.4 - i * .07) / .25);
    y = lerp(3.5, y, a);
    if (t > drop) {
      const [x0, y0] = q((drop - 38.4) * .78 + .32 * Math.max(0, drop - W.jug)), d = t - drop, vx = (hash(i + 7) - .5) * 9, gT =
        Math.sqrt((y0 - .3) / 22);
      y = d < gT ? y0 - 22 * d * d : .3 + Math.abs(Math.sin((d - gT) * 9)) * .7 * Math.exp(-(d - gT) * 5);
      x = x0 + vx * Math.min(d, .75);
      rz = i * 1.3 + vx * Math.min(d, .75) * .6;
      y += gone(t, 42.72, 3);
    }
    const z = .9 + (t > drop ? .8 * (hash(i) - .2) * Math.min(1, (t - drop) * 2) * 3 : 0);
    if (i % 3 === 0) coin(D, { x, y, z, s: 1.05, ry: Math.sin(rz) * .5 }, tex);
    else if (i % 3 === 1) {
      D.push();
      tag(D, E, 'n' + i, i === 1 ? ['paid?', '$50'] : ['owes', '$200'], { x, y, z, rz: Math.sin(rz * .7) * .35, w: 1.7, h: 1.6,
        R: .12, px: 62, c: C.yellow, tc: '#1A1A1A', d: .10 });
      D.pop();
    } else {
      D.push().T(x, y, z).Z(Math.sin(rz * .6) * .4).slab(0, 0, 0, 1.15, 2.0, .2, .22, C.ink, .8, .06)
        .slab(0, 0, .1, .98, 1.8, .03, .15, C.blue, .6, .01);
      D.slab(-.12, .34, .13, .56, .3, .05, .13, C.white, .3, .02).slab(.12, -.1, .13, .56, .3, .05, .13, C.white, .3, .02);
      D.pop();
    }
  }
  // ---- the bot ----
  const boardY = up(t, bd, 9.5) + gone(t, lp - .22, 9.5), phoneY = up(t, ph, 10.5) + gone(t, bd - .22, 10.5);
  const hp = [[37.95, -3.6, 7], [38.30, -6.2, 5.6, 1.0], [38.62, -8.6, 4.6, .9], [ph - .32, -8.6, 4.6, 0], [ph + .22, 1.6, .2,
    9], [bd - .30, 1.6, .2, 0], [bd + .22, 8.3, 1.0, 5], [lp - .10, 8.3, 1.0, 0], [lp + .42, 3.9, .9, 3.2], [bonk - .42, 3.9, .9,
    0], [bonk - .02, 1.0, 1.9, 1.4], [bonk + .5, 1.6, 2.6, 1.2]];
  const h = hops(t, hp, 1), onPhone = t > ph + .2 && t < bd - .30 ? 8.62 + Math.min(0, phoneY) : 0, carry = t > ph - .32 &&
    t <= ph + .22 ? 8.62 * clamp((t - ph + .32) / .54) : t >= bd - .30 && t < bd + .22 ?
    8.62 * (1 - clamp((t - bd + .30) / .52)) ** 1.5 : 0, ticks = [0, 1, 2].map(i => W.paid - .02 + i * .22), owes =
    [0, 1, 2].map(i => W.owed - .10 + i * .24), nod =
    [...ticks, ...owes].reduce((a, q) => a + Math.max(0, kick(t, q, 3, .25)), 0);
  const deck = t > lp + .40 && t < bonk - .42 ? 0 : 0;
  bot(D, { x: h.x, z: h.z, y: h.y + (onPhone || carry) + deck + .30 * nod, sq: h.sq - .05 * nod, bend: h.bend * 1.5, s:
    lerp(1.05, .84, ez(t, ph - .2, ph + .2) * (1 - ez(t, bd - .3, bd + .2))), rz: t > bonk - .42 && t < bonk ?
    -.35 * Math.sin(PI * clamp((t - bonk + .42) / .42)) : 0, ry: t < ph ? .35 : t > bd && t < lp ? -.35 : .05,
    face: { look: t < ph - .2 ? [.55, .25] : t < bd - .2 ? [clamp(.1 + .3 * Math.sin(t * 2)), -.5] :
    t < lp ? [-.6, .15 + .1 * Math.sin(t * 5)] : t < tw - .1 ? [-.3, -.1] : t < bonk ? [-.55, .3] : [.5, .1], top:
    clamp(Math.max(blink(t, 41), t > tw + .05 && t < bonk + .1 ? .34 : .05)), tilt: t > tw + .05 && t < bonk + .1 ? .55 : 0 },
    smile: t > tw && t < bonk ? .15 : 1 });
  // ---- order on Signal ----
  const tm = [43.42, 43.86, 44.52, 44.86, 45.36];
  if (phoneY > -10.4 && t > ph) phone(D, E, { x: 1.6, y: phoneY, z: -.2, s: .90, t, times: tm, ry: -.10 +
    .02 * Math.sin(t * 1.5) });
  const inkY = up(t, 43.0, 6) + gone(t, bd - .25, 6) + 0;
  if (t > 43 && t < bd + .3) smallB(D, { x: 7.6, z: .8, y:
    inkY + [0, 2, 4].reduce((a, i) => a + Math.max(0, kick(t, tm[i] - .05, 2.2, .25)) * .7, 0), ry: -.25, sq:
    1 - [0, 2, 4].reduce((a, i) => a + kick(t, tm[i] + .16, 3, .25) * .08, 0),
    face: { look: [-.6, .3], top: Math.max(blink(t, 5), .08), pupil: .7 } });
  // ---- who paid, who is owed what ----
  if (t > bd && boardY > -9.4) {
    D.push().T(.6, boardY, -.4).Y(-.04);
    D.slab(0, 4.55, 0, 11.2, 7.9, .5, .7, C.white, .4, .14);
    D.card(E.tex('bdh', 1400, 150, 1, (g, w, hh) => {
      text(g, 'Paid', 610, 84, 96);
      text(g, 'Owed', 1100, 84, 96);
    }), .1, 7.72, .262, 10.9, 1.17);
    for (let i = 0; i < 3; i++) {
      const y = 6.05 - i * 2.05, f = FR[i], a = PI * clamp(spr(t, ticks[i], 1.9, .55), 0, 1.15);
      if (i) D.box(0, y + 1.03, .26, 10.2, .035, .02, .008, lin('#DDE2EA'), 0);
      D.push().T(-3.95, y - .86, .62);
      smallB(D, { x: 0, y: .30 * Math.max(0, kick(t, ticks[i], 2.4, .22)), c: f[2], s: .44, extra: wear[f[3]](f[4]),
        face: { look: [.4, .1], top: Math.max(blink(t, i + 60), .06), pupil: .7 } });
      D.pop();
      D.push().T(-.70, y, .46).X(-a);
      const g2 = a > PI / 2;
      D.slab(0, 0, 0, 3.0, 1.2, .22, .6, g2 ? C.green : lin('#FFD76A'), .5, .07);
      if (g2) {
        D.push().X(PI);
        D.tube(-.32, .02, .16, -.08, -.24, .16, .085, C.white, .4).tube(-.08, -.24, .16, .42, .30, .16, .085, C.white, .4);
        D.pop();
      } else D.card(E.tex('wait', 384, 154, 1, (g, w, hh) => text(g, 'waiting', w / 2, hh / 2 + 7,
        76, { c: '#1A1A1A', w: 700 })), 0, 0, .125, 3.0, 1.2);
      D.pop();
      const n = [2, 1, 3][i];
      for (let k = 0; k < n; k++) {
        const p = pop(t, owes[i] + k * .07, 1e9, 3, .45);
        if (p > .02) coin(D, { x: 3.35 + (k - (n - 1) / 2) * 1.12, y, z: .58 + k * .02, s: p * .88,
          ry: (1 - Math.min(1, p)) * 2 }, tex);
      }
    }
    D.pop();
  }
  // ---- on a spare Android phone ----
  const spareY = up(t, lp, 9.5) + gone(t, 50.70, 10);
  if (t > lp && spareY > -9.4) sparePhone(D, E, { x: -.9, y: spareY, z: -.6, ry: .10 + .02 * Math.sin(t * 1.4), s: .90, on:
    ez(t, lp + .30, lp + .46) });
  // ---- no company in the middle ----
  if (t > tw - .5) {
    const d = Math.max(0, t - bonk), fly = d > 0;
    if (d < .56) tower(D, E, { x: d * 46, y: fly ? 50 * d : fall(t, tw, 15, .25), z: -.4 - 150 * d - 330 * d * d, s:
      .50 * (1 - .9 * inn(d, .18, .56)), rz: -d * 9, ry: d * 3, sq:
      1 - .10 * Math.exp(-8 * Math.max(0, t - tw)) * Math.cos(20 * (t - tw)) * (t > tw ? 1 : 0), look:
      t < bonk - .1 ? [.55 * Math.sin((t - tw) * 9), -.3] : [.3, -.5], top: t < tw + .05 ? .9 : fly ? .0 : .22 });
    const st = Math.sin(PI * clamp((d - .52) / .33));
    if (st > .01) {
      const c = C.white, X = .56 * 46, Y = 50 * .56 + 1, Z = -.4 - 84 - 103;
      D.push().T(X, Y, Z).Z(d * 2).S(st * 8.5);
      for (let q = 0; q < 4; q++) D.push().Z(q * PI / 2).tube(0, 0, 0, 0, .78, 0, .13, c, 0, .01).pop();
      D.pop();
    }
  }
  if (t > 50.3) {
    const y = up(t, 50.35, 6), rec = MARK.catch;
    smallB(D, { x: 7.1, z: .2, y: y + .3 * Math.max(0, kick(t, tw, 2.4, .3)), ry: -.2, sq:
      1 - .10 * kick(t, tw + .02, 3, .22) - .12 * kick(t, rec, 3, .22), bend: .012 * kick(t, bonk, 2, .2), eyeS: 1 +
      .1 * kick(t, tw, 1.5, .3), face: { look: t < tw ? [-.55, .2] : t < bonk ? [-.6, .35] : t < 52.0 ?
      lookTo([7.1, 1.3], [3 + (t - bonk) * 8, 9], 6) : [-.5, .5], top: Math.max(blink(t, 5), .08), pupil: .68 } });
    const u = clamp((t - 51.92) / (rec - 51.92));
    if (t > 51.66) {
      const cx = lerp(-6.5, 6.2, u);
      coin(D, { x: cx, y: u >= 1 ? 4.62 - .3 * kick(t, rec, 3, .3) : lerp(7.95, 4.62, u) + Math.sin(PI * u) * 2.2, z: .1, s:
        1.23 * pop(t, 51.66, 1e9, 3, .5), ry: u * 2 * PI }, tex);
    }
  }
  const sk = shake(t, [[drop + .35, .10], [tw, .24], [bonk, .20]]);
  const cam = path(t, [[37.75, -1.2, 4.6, 32, -1.2, 3.0, 4], [38.75, .2, 5.6, 39.5, .2, 4.85, 0], [42.5, .2, 5.4, 38, .2, 4.75,
    0], [43.45, 1.5, 5.4, 32.6, 1.5, 4.72, 0], [45.35, 1.6, 5.3, 31.9, 1.6, 4.80, 0], [46.15, .1, 5.2, 33.2, .1, 4.15, 0], [48.3,
    .3, 5.2, 32.0, .3, 4.15, 0], [49.1, -.6, 5.6, 29.5, -.6, 3.15, 0], [50.4, -.5, 5.4, 28.5, -.5, 3.15, 0], [51.0, .1, 4.4, 32,
    .1, 3.7, 0], [52.5, .1, 4.4, 31.6, .1, 3.7, 0]]);
  return { D, cam: { eye: [cam[0] + sk[0], cam[1] + sk[1], cam[2]], at: [cam[3] + sk[0] * .6, cam[4] + sk[1] * .6, cam[5]], fov:
    .40, ap: .10 }, floor: C.pink, focus: [.3, 4, 0], radius: 13.5 };
}
export default [[S5.a, S5.end, s5]];
