// The cast is the logo itself: the big B, the small b, both built from its exact measurements (1 unit = 100 logo px).
import { lin } from './engine.js';
export const C = { orange: lin('#F7931A'), ink: lin('#1A1A1A'), white: lin('#FFFFFF'), paper: lin('#FBFAF6'), sky:
  lin('#7CC6FE'), mint: lin('#93E2C0'), pink: lin('#FF9FB4'), grey: lin('#C9D0D8'), slate: lin('#4B5563'), blue: lin('#2F6BFF'),
  yellow: lin('#FFCF3F'), green: lin('#17A673'), red: lin('#F0443A'), plum: lin('#7A3FF2'), teal: lin('#0FA3A3'), rose:
  lin('#FF5C8A') };
const PI = Math.PI;
export const face = (o = {}) => ({ look: [0, 0], top: .12, bot: 0, tilt: 0, pupil: .62, ...o });

// B: origin at the middle of its base. mouth = 1 is the logo; below closes the lower bowl, above opens it.
export function bigB(D, o = {}) {
  const c = o.c || C.orange, r = .36, g = o.g ?? .72, m = o.mouth ?? 1, X = 3.685, f = face(o.face), yB = 1.08, yM = 3.74, yT =
    6.20;
  D.push().T(o.x || 0, o.y || 0, o.z || 0).Y(o.ry || 0);
  D.bend(o.bend || 0, o.bendZ || 0, o.twist || 0);
  D.Z(o.rz || 0).X(o.rx || 0);
  const s = o.sq ?? 1;
  D.S((o.s || 1) / Math.sqrt(s), (o.s || 1) * s, (o.s || 1) / Math.sqrt(s)).T(-X, 0, 0);
  const lo = 1.325 * m, dy = (1 - m) * 1.325, drop = o.jaw === 'up' ? 0 :
    2 * dy; // when the mouth closes, the upper half sinks onto it
  const up = -drop;
  const kl = o.legL || 0, kr = o.legR || 0;
  D.tube(2.25, .36 + kl, 0, 2.25, 6.92 + up, 0, r, c, g);
  D.tube(3.38, .36 + kr, 0, 3.38, yB, 0, r, c, g);
  D.tube(3.38, yT + up, 0, 3.38, 6.92 + up, 0, r, c, g);
  D.tube(2.25, yT + up, 0, 3.59, yT + up, 0, r, c, g)
    .tube(2.25, yM + up, 0, 3.80, yM + up, 0, r, c, g) .tube(2.25, yB, 0, 3.80, yB, 0, r, c, g);
  D.arc(3.59, (yT + yM) / 2 + up, 0, 1.23, r, PI / 2, -PI / 2, c, g);
  D.arc(3.80, yB + lo, 0, lo, r, PI / 2, -PI / 2, c, g);
  if (!o.noEyes) {
    const e = o.eyeS ?? 1, ey = 4.97 + up;
    for (const [k, x] of [[0, 3.07], [1, 3.99]]) D.eye(x, ey, .12, .455 * e, f.look, f.top, f.bot, k ? -f.tilt : f.tilt, f.pupil,
      c);
  }
  if (o.brow != null) for (const k of [-1, 1]) {
    const bx = 3.53 + k * .47, by = 5.98 + up + (o.browY || 0);
    D.tube(bx - .26, by + k * o.brow * .5 * -1, .42, bx + .26, by + k * o.brow * .5, .42, .085, C.ink, .3);
  }
  o.extra?.(D, up);
  D.pop();
}
// round glasses for a big B
export const specs = (D, up) => {
  for (const x of [3.07, 3.99]) D.ring(x, 4.97 + up, .52, .47, .055, C.ink, .8);
};
// b: origin at the foot of its stem; stands upright and leans 14.04 degrees in the logo.
export const LEAN = Math.atan2(82, 328);
export function smallB(D, o = {}) {
  const c = o.c || C.ink, r = .255, g = o.g ?? .72, f = face({ pupil: .66, ...o.face }), s = o.sq ?? 1, k = o.s || 1;
  D.push().T(o.x || 0, o.y || 0, o.z || 0).Y(o.ry || 0);
  D.bend(o.bend || 0, o.bendZ || 0, o.twist || 0);
  D.Z(o.rz || 0).X(o.rx || 0).S(k / Math.sqrt(s), k * s, k / Math.sqrt(s)).T(o.ox ?? -.9, 0, 0);
  const st = o.stem ?? 1;
  D.tube(0, r, 0, 0, r + 3.381 * st, 0, r, c, g).ring(.975, 1.2275, 0, .975, r, c, g);
  if (!o.noEyes) {
    const e = o.eyeS ?? 1;
    for (const [q, x] of [[0, .635], [1, 1.315]]) if (q && o.wink > .5) D.arc(x, 1.13, .20, .22, .058, PI * .92, PI * .08, c, 0);
    else D.eye(x, 1.245, .10, .338 * e, f.look, q ? f.top2 ?? f.top : f.top, f.bot, q ? -f.tilt : f.tilt, f.pupil, c);
  }
  o.extra?.(D);
  D.pop();
}
// extras, drawn in the small b's own space
export const wear = { glasses: (c = C.white) => D => {
  for (const x of [.635, 1.315]) D.ring(x, 1.245, .36, .37, .05, c, .8);
  D.tube(.94, 1.27, .40, 1.01, 1.27, .40, .045, c, .8);
}, tache: (c = C.white) => D => {
  D.tube(.98, .76, .30, .52, .66, .28, .13, c, .2, .05).tube(.98, .76, .30, 1.44, .66, .28, .13, c, .2, .05);
}, cap: (c = C.red) => D => {
  D.ball(0, 3.62, 0, .40, .30, .40, c, .3).tube(0, 3.58, .1, .52, 3.52, .2, .08, c, .3);
}, bun: (c = C.rose) => D => { D.ball(0, 3.98, 0, .30, .30, .30, c, .4); }, bow: (c = C.rose) => D => {
  D.ball(-.26, 3.66, .22, .24, .17, .12, c, .4)
    .ball(.26, 3.66, .22, .24, .17, .12, c, .4) .ball(0, 3.66, .27, .10, .10, .10, c, .4);
}, phones: (c = C.white) => D => {
  D.arc(.975, 1.2275, 0, 1.30, .07, .25, PI - .9, c, .6).ball(2.20, 1.30, 0, .16, .34, .30, c, .6);
}, };
// bot: a chat bubble with eyes, and a tick for a smile
export function bot(D, o = {}) {
  const c = o.c || C.white, f = face({ pupil: .70, top: .05, ...o.face }), s = o.sq ?? 1, k = o.s || 1;
  D.push().T(o.x || 0, o.y || 0, o.z || 0).Y(o.ry || 0);
  D.bend(o.bend || 0, 0, o.twist || 0);
  D.Z(o.rz || 0).S(k / Math.sqrt(s), k * s, k / Math.sqrt(s));
  D.box(0, 1.42, 0, 2.9, 2.0, .95, .47, c, .6);
  D.tube(-.80, .62, 0, -1.16, .20, 0, .30, c, .6, .14);
  for (const [q, x] of [[0, -.46], [1, .46]]) D.eye(x, 1.66, .34, .31, f.look, f.top, f.bot, q ? -f.tilt : f.tilt, f.pupil, c);
  const m = o.smile ?? 1;
  D.tube(-.34, .98, .50, -.10, .98 - .24 * m, .50, .075, C.blue, .5) .tube(-.10, .98 - .24 * m, .50, .42, .98 + .16 * m, .50,
    .075, C.blue, .5);
  o.extra?.(D);
  D.pop();
}
export function coin(D, o = {}, tex) {
  D.push().T(o.x || 0, o.y || 0, o.z || 0).Y(o.ry || 0).X(o.rx || 0).Z(o.rz || 0).S(o.s || 1);
  D.cyl(0, 0, 0, .62, .20, .07, C.orange, .8);
  D.ring(0, 0, .085, .50, .035, C.orange, .8);
  if (tex) {
    D.card(tex, 0, 0, .112, .92, .92, { g: .4 });
    D.push().Y(PI);
    D.card(tex, 0, 0, .112, .92, .92, { g: .4 });
    D.pop();
  }
  D.pop();
}
