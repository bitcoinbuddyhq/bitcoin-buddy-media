// The group photo is a page in the playbook. Then somebody asks the first question again, and the answer is short.
import { Draw, apply } from './engine.js';
import { C, bigB, smallB, LEAN } from './cast.js';
import { word, wordEnd, MARK } from './timeline.js';
import { PI, clamp, lerp, ez, inn, spr, kick, keys, path, pop, blink, shake, hops, gone, leap, loud, mix3, lin } from './lib.js';
import { text, bubble, openBook, pencil, PAGE } from './props.js';
import { crowd, lensAt, flash } from './s7.js';
const SHOT = MARK.shot, SHUT = MARK.shut, LEANS = 83.25, LOGO = 84.55;
export const LAND = SHUT - .268;
// the book lies on a sloping stand; the photo stands on its right page, everyone in it a seventh of their size
const BOOK = [-9.3, 3.5, .4], SLOPE = .64;
const stand = (D, sink = 0, slope = SLOPE) => D.T(BOOK[0], BOOK[1] + sink, BOOK[2]).X(slope - PI / 2);
const photo = (D, tall = 1) => D.T(2.22, -1.58, PAGE.z + .03).X(PI / 2).S(.148, .148 * tall, .148);
// the camera leaves the photo from exactly where it was taken
const WIDE = [-6.9, 5.7, 26.6, -6.9, 4.1, 0];
const CAM = [[76.8, ...WIDE], [78.1, -6.7, 5.6, 26.0, -6.7, 4.1, 0], [79.25, -2.0, 5.0, 32.8, -2.0, 4.35, 0], [82.85, -1.8, 4.9,
  32.2, -1.8, 4.3, 0], [84.6, 4.06, 3.05, 40.6, 4.06, 3.05, 0]];
const M = photo(stand(new Draw())).m;
const camera = t => {
  if (t > 76.8) return path(t, CAM);
  const c = lensAt(SHOT), e = apply(M, ...c.slice(0, 3)), a = apply(M, ...c.slice(3)), k = ez(t, SHOT + .03, 76.8);
  const v0 = e.map((q, i) => q - a[i]), v1 = [0, 1, 2].map(i => WIDE[i] - WIDE[i + 3]), d0 = Math.hypot(...v0), d1 =
    Math.hypot(...v1), d = d0 * (d1 / d0) ** k, m = (d - d0) / (d1 - d0), v = v0.map((q, i) => lerp(q / d0, v1[i] / d1, k)), n =
    Math.hypot(...v);
  const to = a.map((q, i) => lerp(q, WIDE[i + 3], m));
  return [...to.map((q, i) => q + v[i] / n * d), ...to];
};
// what the pencil writes: a heading, then line after line. [starts, ends, from x, to x, y]
export const LINES = [[75.95, 76.52, -4.02, -.72, 2.05],
  ...[3.3, 2.9, 3.2, 1.9, 3.3, 2.5].map((w, i) => [76.66 + i * .30, 76.90 + i * .30, -4.0, -4.0 + w, 1.22 - i * .56])];
const leftPage = (D, E, t) => {
  LINES.forEach(([a, b, x0, x1, y], i) => {
    const u = clamp((t - a) / (b - a));
    if (u <= 0) return;
    if (i) D.slab((x0 + lerp(x0, x1, u)) / 2, y, PAGE.z + .006, Math.max(.16, (x1 - x0) * u), .16, .02, .08, i % 3 === 1 ?
      C.orange : lin('#C9C3B4'), .1, .008);
    else D.card(E.tex('worked', 1056, 224, 1, (g, W, H) => text(g, 'What worked', 6, H / 2 + 12, 172, { align: 'left' })),
      x0 + (x1 - x0) * u / 2, y, PAGE.z + .012, (x1 - x0) * u, .70, { uv: [0, 0, u, 1] });
  });
  const k = pop(t, 75.62, 78.72, 2.4, .6);
  if (k <= .02) return;
  let i = LINES.findIndex(l => t < l[1]);
  if (i < 0) i = LINES.length - 1;
  const [a, b, x0, x1, y] = LINES[i], p = LINES[i - 1], u = clamp((t - a) / (b - a)), w = p ? ez(t, p[1], a) : 1, on = t > a &&
    t < b;
  const x = lerp(p ? p[3] : x0, lerp(x0, x1, u), w), yy = lerp(p ? p[4] : y, y, w);
  pencil(D, { x: x + .06, y: yy + (on ? .09 * Math.sin(t * 74) : 0), z: PAGE.z +
    .06 + (on ? 0 : .35 * Math.sin(PI * clamp((t - (p ? p[1] : 75.6)) / (a - (p ? p[1] : 75.6))))), rx: .95, rz:
    -.55 + (on ? .05 * Math.sin(t * 74) : 0), s: .92 * k });
};
function s8(E, t) {
  const D = new Draw(), ask = word('b3', 0), ans = word('B2', 0), asked = wordEnd('b3', 5) - .03;
  const white = ez(t, 83.2, 84.3), flat = ez(t, 83.95, LOGO), eyes = 1 - ez(t, 84.35, 84.55) +
    (t > 88.7 ? spr(t, 88.75, 2.6, .45) : 0);
  // ---- the book on its stand ----
  const sink = gone(t, 82.60, 13, .5), shut = inn(t, SHUT - .34, SHUT), slope = lerp(SLOPE, 1.02, ez(t, SHUT - .1, SHUT + .45));
  if (sink > -12.5) {
    const dark = lin('#3A4452');
    D.tube(BOOK[0], .3 + sink, BOOK[2] - .5, BOOK[0], BOOK[1] - .4 + sink, BOOK[2] - .4, .24, dark, .6);
    D.push().T(BOOK[0], .14 + sink, BOOK[2] - .5).X(-PI / 2).cyl(0, 0, 0, 1.9, .28, .10, dark, .6).pop();
    D.push();
    stand(D, sink, slope).slab(0, 0, -.22, 6.6, 5.0, .26, .4, dark, .5, .08)
      .slab(0, -2.99, .02, 6.6, .24, .62, .10, dark, .5, .06);
    D.T(-PAGE.w / 2 * ez(t, SHUT - .34, SHUT + .06), 0, 0).Z(-.02 * kick(t, SHUT, 3, .25));
    openBook(D, E, { shut, left: d => { if (shut < .97) leftPage(d, E, t); }, right: d => {
      if (shut > .97) return;
      d.slab(2.22, -.06, PAGE.z + .014, 4.02, 4.1, .03, .28, C.mint, .1, .01);
      d.card(E.tex('caption', 1024, 160, 1, (g, W, H) => text(g, '40 friends, all still holding', W / 2, H / 2 + 6,
        76, { w: 700 })), 2.22, -2.42, PAGE.z + .012, 4.0, .625);
      const tall = 1 - ez(t, SHUT - .22, SHUT - .06);
      if (tall < .03) return;
      d.push();
      photo(d, tall);
      crowd(d, E, SHOT - .004);
      d.pop();
    } });
    D.pop();
  }
  // ---- you, and the friend who asks ----
  const h = t < 81 ? hops(t, [[LAND - 1.08, 13.6, .3], [LAND - .81, 10.7, .3], [LAND - .54, 8.0, .3], [LAND - .27, 5.4,
    .3], [LAND, 2.95, .3]], .95) : hops(t, [[LEANS, 2.95, .3], [LEANS + .40, 1.85, .1]], .9);
  const lb = loud('b3', t, ask), lB = loud('B2', t, ans), turn = ez(t, 78.45, 79.0), you = word('n9b', 5), too = word('n9b', 9);
  // the lecture is on its way up, as it was the first time... and then it isn't
  const inh = ez(t, asked - .06, asked + .24) * (1 - ez(t, asked + .52, asked + .66)), kind = ez(t, asked + .5, asked + .7),
    nudge = Math.max(0, kick(t, SHUT - .30, 1.6, .3)), nod = kick(t, ans + .06, 2, .16);
  const Bx = lerp(-2.6, -2.35, ez(t, LEANS, LEANS + .5)), lk = spr(t, LEANS + .42, 1.9, .42), set = ez(t, LEANS + .42, LOGO);
  const lookB = t < you - .05 ? [-.60, -.34] : t < 78.35 ? [0, -.05] : t < SHUT - .42 ? [.62, -.30] : t < SHUT + .10 ?
    [-.60, -.30] : t < asked + .24 ? [.60, -.38] : t < asked + .52 ? [-.62, -.24] : t < 84.3 ? [.60, -.38] :
    [keys(t, [[0, .55], [89.25, 0]], 4, .8), keys(t, [[0, -.3], [89.25, 0]], 4, .8)];
  bigB(D, { x: Bx, y: leap(t, too - .08, .36, .65), ry: lerp(lerp(-.26, .22, turn), 0, ez(t, LEANS, LOGO - .1)), rz: .12 * inh +
    .10 * nudge - .03 * nod + .02 * kick(t, LEANS + .46, 2, .2), bend: .012 * inh, sq: 1 +
    .085 * inh - .05 * kick(t, asked + .54, 2.2, .3) - .05 * nod + .05 * lB + .05 * kick(t, too + .28, 3, .22), mouth: 1 +
    .05 * inh + .08 * lB, brow: t < LOGO - .5 ? -.09 * kind : null, browY: .06 + .14 * inh +
    .12 * ez(t, you - .05, you + .05) * (1 - ez(t, 78.3, 78.5)), eyeS: eyes * (1 + .10 * inh), noEyes: eyes < .03, g:
    lerp(.72, 0, flat), face: { look: lookB, top:
    clamp(Math.max(blink(t, 1) * (t < 84 && inh < .1 ? 1 : 0), .10 - .1 * inh, ez(t, 84.25, 84.42) * (t < 88 ? 1 : 0))), bot:
    .28 * Math.max(kind, ez(t, you, you + .1) * (1 - turn)) * (t < 88 ? 1 : 0), pupil: .64 } });
  const target = Bx + 2.777, bx = lerp(h.x, target, ez(t, LEANS + .36, LEANS + .75));
  if (t > LAND - 1.3) smallB(D, { x: bx, y: h.y + .8326 * ez(t, LEANS + .5, LOGO - .1) + leap(t, ans + .52, .34, .5), z:
    lerp(h.z, 0, ez(t, LEANS, LEANS + .7)), ox: lerp(-.9, 0, ez(t, LEANS + .36, LEANS + .75)), ry:
    lerp(-.18, 0, ez(t, LEANS, LOGO - .2)), rz: LEAN * lk, sq: lerp(h.sq, 1, set) + .06 * lb - .05 * kick(t, ans + .86, 2.4, .2),
    bend: h.bend + .010 * lb, wink: t > 89.42 && t < 89.76 ? 1 : 0, eyeS: eyes, noEyes: eyes < .03, g: lerp(.72, 0, flat),
    face: { look: t < 84.3 ? [-.52, .42] : [keys(t, [[0, -.5], [89.25, 0]], 4, .8), keys(t, [[0, .35], [89.25, 0]], 4, .8)], top:
    clamp(Math.max(blink(t, 5) * (t < 84 ? 1 : 0), .10, ez(t, 84.25, 84.42) * (t < 88 ? 1 : 0))), top2:
    clamp(Math.max(.10, blink(t, 5) * (t < 84 ? 1 : 0), ez(t, 84.25, 84.42) * (t < 88 ? 1 : 0),
    ez(t, 89.36, 89.46) * (1 - ez(t, 89.68, 89.80)))), bot: .28 * ez(t, ans + .4, ans + .6) * (t < 88 ? 1 : 0), pupil: .70 } });
  bubble(D, E, 'ask', ['So… should I get', 'some bitcoin?'], { x: 5.45, y: 4.3, z: .3, w: 7.0, k: pop(t, ask - .05, asked + .42),
    tail: -2.4, rz: .015 * Math.sin(t * 3) });
  bubble(D, E, 'talk', ['Let’s talk.'], { x: 2.2, y: 5.0, z: .5, w: 5.4, k: pop(t, ans - .06, 83.28), tail: -1.9, lean: -1.0 });
  // ---- camera, floor and light: at first the light falls on the page as it fell on the crowd ----
  const u = t - LAND, base = mix3(mix3(C.mint, C.sky, ez(t, LAND + .35, LAND + .75)), [1, 1, 1], white), cam = camera(t), k =
    ez(t, 75.05, 76.8), done = ez(t, 82.9, LOGO + .05), lit = ez(t, 75.3, 77.0), sk = shake(t, [[SHUT, .12]]);
  return { D, cam: { eye: [cam[0] + sk[0], cam[1] + sk[1], cam[2]], at: [cam[3] + sk[0] * .6, cam[4] + sk[1] * .6, cam[5]], fov:
    .40, ap: lerp(.02, .10, k) * (1 - done) }, floor: base, ripples: u > 0 &&
    u < 1.5 ? [{ x: 2.95, z: .3, r: u * 46 * clamp(u * 3 + .2), c: C.sky }] : [], focus:
    t < 79 ? [lerp(-7.1, -4.0, k), lerp(3.4, 4, k), lerp(.8, 0, k)] : [lerp(-4.0, 0, ez(t, 82.6, 83.4)), 4, 0], radius:
    lerp(3.4, 15.5, k), light: { az: lerp(-.50, -.72, lit), el: lerp(.42, .92, lit) }, flat, shadow: 1 - flat, vig: 1 - flat,
    fade: flash(t) };
}
export default [[SHOT, 90.1, s8]];
