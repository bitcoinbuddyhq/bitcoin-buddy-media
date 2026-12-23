// The playbook lands between them, and other bitcoiners put their pages into it.
import { Draw } from './engine.js';
import { C, bigB, smallB, bot, coin, specs } from './cast.js';
import { word } from './timeline.js';
import { PI, clamp, lerp, ez, kick, path, pop, blink, shake, hops, fall, up, gone, mix3, lin } from './lib.js';
import { bubble, coinTex, playbook } from './props.js';
const PEOPLE = [C.teal, C.plum, C.blue, C.rose], PX = [[-11.3, -2.5], [-8.2, -6.5], [8.2, -6.5], [11.3, -2.5]];
const CAM = [[52.55, .1, 4.4, 31.6, .1, 3.7, 0], [53.3, .1, 5.0, 33.5, .1, 4.2, 0], [53.75, .1, 5.0, 33.5, .1, 4.2, 0], [54.6,
  1.5, 4.9, 33.0, 1.5, 4.25, 0], [56.5, 1.5, 4.8, 32.3, 1.5, 4.2, 0], [57.6, .1, 7.8, 37.5, .1, 4.5, -1], [59.9, .1, 7.4, 36.0,
  .1, 4.5, -1], [61.1, 0, 18.2, 40.4, 0, 2.7, -7]];
const RAD = [[52.5, 14, 0], [56.5, 14, 0], [57.5, 20, -2], [60.5, 20, -2], [61.0, 24, -9]];
function s6(E, t) {
  const D = new Draw(), tex = coinTex(E), W = { land: word('n7', 2) + .03, gath: word('n7', 13) };
  const floor = mix3(C.pink, C.mint, ez(t, W.land + .35, W.land + .75)), ripples = t > W.land ?
    [{ x: .2, z: -1.2, r: (t - W.land) * 46 * clamp((t - W.land) * 3 + .2), c: C.mint }] : [];
  const cam = path(t, CAM), [radius, fz] = path(t, RAD), focus = [.3, 4, fz], ap = lerp(.10, .14, clamp(-fz / 9));
  // ---- the playbook arrives; other bitcoiners fill it ----
  const open = ez(t, W.gath - .25, W.gath + .35) * (1 - ez(t, 59.72, 60.02)), sinkA = gone(t, 60.12, 9), pg =
    [0, 1, 2, 3, 4, 5].map(i => W.gath + .42 + i * .27), hit = pg.reduce((a, q) => a + kick(t, q + .50, 4, .3), 0), n =
    pg.filter(q => t >= q + .5).length;
  if (t > W.land - .5) playbook(D, E, { x: lerp(-1.4, .2, ez(t, 57.0, 57.6)) + 2.1 * open, y: fall(t, W.land, 14, .4) + sinkA, z:
    -1.2, ry: -.06 + .10 * open, rz: -.03 * kick(t, W.land, 2.4, .18), s: 1.16 * (1 + .012 * hit), open,
    page: (d, z, w, h) => d.card(E.tex('page', 900, 1140, n, (g, a, b) => {
    for (let i = 0; i < n; i++) {
      g.fillStyle = i % 3 === 0 ? '#F7931A' : '#C9C3B4';
      g.beginPath();
      g.roundRect(120, 130 + i * 150, i % 3 === 0 ? 420 : 640 - (i % 2) * 90, 44, 22);
      g.fill();
      g.fillStyle = '#C9C3B4';
      g.beginPath();
      g.roundRect(120, 194 + i * 150, 560 - (i % 3) * 70, 30, 15);
      g.fill();
    }
  }), 0, 0, z + .015, w - .3, h - .3) });
  PEOPLE.forEach((c, i) => {
    const y = up(t, 57.02 + i * .09, 9.5) + (i ? sinkA : 0);
    if (t < 57 || y < -9) return;
    const mine = pg.map((q, k) => [q, k]).filter(([, k]) => k % 4 === i), th =
      mine.reduce((a, [q]) => a + kick(t, q - .05, 3, .25), 0), hp = i === 0 ?
      hops(t, [[60.05, PX[0][0], PX[0][1]], [60.45, -5.0, -2.6], [60.85, 0, 1.0]], 2.2) :
      { x: PX[i][0], y: 0, z: PX[i][1], sq: 1, bend: 0 };
    bigB(D, { x: hp.x, z: hp.z, y: y + hp.y, c, ry: -PX[i][0] * .022 * (1 - (i === 0 ? ez(t, 60.1, 60.8) : 0)), sq: hp.sq +
      .06 * th, bend: hp.bend * .3 + .002 * Math.sin(t * 2 + i),
      face: { look: [clamp(-PX[i][0] * .06, -.5, .5), -.3], top: Math.max(blink(t, 70 + i), .10), bot: .16, pupil: .64 }, extra:
      i === 0 ? specs : null });
  });
  pg.forEach((q, k) => {
    const u = clamp((t - q) / .5);
    if (u <= 0 || u >= 1) return;
    const [x, z] = PX[k % 4];
    D.push().T(lerp(x, 2.2, u), lerp(6.4, 3.6, u) + Math.sin(PI * u) * 3.2, lerp(z + 1, -.2, u))
      .Y(u * 3 - 1) .Z(.5 * Math.sin(u * 5));
    D.slab(0, 0, 0, 1.75, 2.25, .07, .14, C.white, .2, .02);
    for (let r = 0; r < 4; r++) D.box(r === 0 ? -.25 : 0, .65 - r * .40, .045, r === 0 ? .8 : 1.25, .13, .02, .01, r === 0 ?
      C.orange : lin('#C9C3B4'), .1);
    D.pop();
  });
  // B, b and the bot who only knows menus
  const Bp = hops(t, [[W.land + .02, -6.2, 0], [W.land + .36, -7.3, 0, .7]], 1), sinkB = gone(t, 56.98, 9.5), bored =
    ez(t, 56.0, 56.35), bp = hops(t, [[W.land + .02, 7.1, .2], [W.land + .40, 9.3, .2, .9]], 1), sinkb = gone(t, 57.0, 7);
  if (sinkB > -9.3) bigB(D, { x: Bp.x, z: Bp.z, y: Bp.y + sinkB, ry: .26, sq: Bp.sq, bend: Bp.bend * .3,
    face: { look: t < W.land - .1 ? [.45, .5] : t < 54.5 ? [.6, -.1] : t < 55.5 ? [.62, -.2] : t < 56.2 ? [.35, -.55] :
    t < 57.2 ? [.62, -.15] : [.55, .1], top: clamp(Math.max(blink(t, 1) * (Math.abs(t - W.land) < .3 ? 0 : 1), .10 +
    .30 * ez(t, 56.0, 56.2))), pupil: .62 } });
  if (sinkb > -6.4) smallB(D, { x: bp.x, z: bp.z, y: bp.y + sinkb, ry: -.2, sq: bp.sq, bend: .003 * Math.sin(t * 2),
    face: { look: t < W.land - .1 ? [-.45, .55] : t < 54.4 ? [-.6, .2] : t < 55.4 ? [-.60, .10] :
    t < 56.1 ? [-.50, .42] : [-.60, .18], top: clamp(Math.max(blink(t, 5), .08 + .42 * bored)), pupil: .68 } });
  const cp = pop(t, 40, 53.75);
  if (cp > .02 && t < 53.75) coin(D, { x: bp.x - .9, y: 4.62 + bp.y, z: .1, s: 1.23 * cp, ry: 0 }, tex);
  const bt = hops(t, [[W.land - .38, 1.6, 2.6], [W.land + .06, 4.1, 1.2]], 1.8), sad = ez(t, 56.05, 56.4), sb = gone(t, 57.0, 5);
  if (sb > -4.6) bot(D, { x: bt.x, z: bt.z, y: bt.y + sb, sq: bt.sq - .10 * sad, s: 1.05, ry: .15, smile: 1 - 1.5 * sad,
    face: { look: t < W.land - .4 ? [.1, .6] : t < 54.5 ? [-.5, .25] : t < 56.1 ? [.6, .1] : [0, -.5], top:
    Math.max(blink(t, 41), .05 + .25 * sad) } });
  bubble(D, E, 'wh', ['What if', 'it crashes?'], { x: 9.75, y: 4.35, z: .4, w: 5.4, k: pop(t, 54.55, 56.95, 2.6, .62), tail:
    -.95 });
  bubble(D, E, 'mn', ['1. Buy', '2. Check price', '0. Go back'], { x: 3.75, y: 2.55, z: 1.2, w: 5.9, px: 90, h: 3.3, k:
    pop(t, 55.4, 56.95, 2.6, .66) * .90, tail: .1, lean: .1 });
  const sk = shake(t, [[W.land, .30], [60.02, .08]]);
  return { D, cam: { eye: [cam[0] + sk[0], cam[1] + sk[1], cam[2]], at: [cam[3] + sk[0] * .6, cam[4] + sk[1] * .6, cam[5]], fov:
    .40, ap }, floor, ripples: t < W.land + 1 ? ripples : [], focus, radius };
}
export default [[52.55, 60.75, s6]];
