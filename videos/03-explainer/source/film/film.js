import { setVO, segs, word, MARK } from './timeline.js';
import { env, clamp, ez, spr, kick } from './lib.js';
import { FONT } from './props.js';
import { s12 } from './s12.js';
import later, { s3 as exchange } from './s34.js';
import bot from './s5.js';
import playbook from './s6.js';
import friends from './s7.js';
import talk from './s8.js';
let CAPS = [];
const SCENES = [[0, 21.55, s12], ...later, ...bot, ...playbook, ...friends, ...talk];
export async function init() {
  setVO(await (await fetch('vo.json')).json());
  Object.assign(env, await (await fetch('env.json')).json());
  await Promise.all([400, 500, 600, 700, 800].map(w => document.fonts.load(`${w} 40px ${FONT}`)));
  CAPS = segs().filter(s => s.who === 'n').map(s => ({ ...s, words:
    s.words.map(w => ({ ...w, w: w.w === 'forty' ? '40' : w.w })) }));
  for (let i = 0; i < CAPS.length; i++) {
    const a = CAPS[i], end = a.words.at(-1).e, nx = CAPS[i + 1];
    a.end = Math.min(end + (a.id === 'n4' && a.a === 17 ? .12 : .42), nx ? nx.t - .06 : 1e9);
  }
}
export const scene = (E, t) => {
  t = Math.max(0, t);
  for (const [a, b, f] of SCENES) if (t >= a && t < b) {
    const s = f(E, t);
    if (t > 20 && t < 21.55) exchange(E, t, s.D);
    return s;
  }
  return SCENES.at(-1)[2](E, t);
};
export function overlay(g, t, W = 1920, H = 1080) {
  g.clearRect(0, 0, W, H);
  if (t > 84.4) return endCard(g, t);
  if (t > 72.9 && t < MARK.shot - .03) viewfinder(g, t, W, H);
  const c = CAPS.find(c => t >= c.t - .10 && t < c.end + .12);
  if (!c || c.id === 'n10') return;
  const ws = c.words, px = 52, k = Math.min(1, spr(t, c.t - .10, 3.2, .7)) * (1 - ez(t, c.end - .06, c.end + .10));
  if (k <= .01) return;
  g.save();
  g.font = `600 ${px}px ${FONT}`;
  const sp = g.measureText(' ').width, w = ws.reduce((a, q) => a + g.measureText(q.w).width, 0) + sp * (ws.length - 1), h = 86,
    y = 982 + (1 - k) * 26;
  g.globalAlpha = clamp(k * 1.4);
  g.translate(W / 2, y);
  g.scale(.94 + .06 * k, .94 + .06 * k);
  g.fillStyle = '#1A1A1A';
  g.beginPath();
  g.roundRect(-w / 2 - 44, -h / 2, w + 88, h, h / 2);
  g.fill();
  let x = -w / 2;
  g.textBaseline = 'middle';
  for (const q of ws) {
    const on = clamp((t - q.s + .06) / .12);
    g.fillStyle = `rgba(255,255,255,${.42 + .58 * on})`;
    g.fillText(q.w, x, 5);
    x += g.measureText(q.w).width + sp;
  }
  g.restore();
}

// looking through a camera: four corners, and a count to the flash
function viewfinder(g, t, W, H) {
  const k = ez(t, 72.95, 73.25), n = MARK.beeps.filter(q => t >= q).length, x = 170 - 50 * (1 - k), y = 96 - 40 * (1 - k), L = 92;
  g.save();
  g.globalAlpha = k;
  g.strokeStyle = '#fff';
  g.lineWidth = 11;
  g.lineCap = g.lineJoin = 'round';
  for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) {
    const cx = a ? W - x : x, cy = b ? H - 190 + (96 - y) : y;
    g.beginPath();
    g.moveTo(cx + (a ? -L : L), cy);
    g.lineTo(cx, cy);
    g.lineTo(cx, cy + (b ? -L : L));
    g.stroke();
  }
  if (n) {
    const p = Math.min(1.12, spr(t, MARK.beeps[0], 3, .45)) + .30 * Math.max(0, kick(t, MARK.beeps[n - 1], 2.4, .3));
    g.translate(W - x - 116, y + 116);
    g.scale(p, p);
    g.fillStyle = '#1A1A1A';
    g.beginPath();
    g.arc(0, 0, 62, 0, 7);
    g.fill();
    g.fillStyle = '#fff';
    g.font = `800 88px ${FONT}`;
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.fillText(4 - n, 0, 8);
  }
  g.restore();
}

// the end card: name, invitation, where to find us, and what is not finished yet
function endCard(g, t) {
  const X = 930, put = (s, x, y, px, w, c, k, dy = 26) => {
    if (k <= .01) return 0;
    g.globalAlpha = clamp(k);
    g.font = `${w} ${px}px ${FONT}`;
    g.fillStyle = c;
    g.fillText(s, x, y + (1 - k) * dy);
  };
  const row = (id, a, b, x, y, px, w, c) => {
    g.font = `${w} ${px}px ${FONT}`;
    const sp = g.measureText(' ').width;
    for (let i = a; i <= b; i++) {
      const s = CAPS.find(q => q.id === id && i >= q.a &&
        i <= q.b) .words[i - CAPS.find(q => q.id === id && i >= q.a && i <= q.b) .a].w.replace(/^Buddy\.$/, 'Buddy'), at =
        word(id, i) - .07;
      g.font = `${w} ${px}px ${FONT}`;
      const ww = g.measureText(s).width;
      put(s, x, y, px, w, c, Math.min(1, spr(t, at, 2.6, .62)), 34);
      x += ww + sp;
    }
    return x;
  };
  g.save();
  g.textAlign = 'left';
  g.textBaseline = 'alphabetic';
  row('n10', 0, 1, X - 6, 372, 134, 800, '#1A1A1A');
  row('n10', 2, 6, X, 482, 60, 600, '#1A1A1A');
  row('n10', 7, 10, X, 556, 60, 600, '#1A1A1A');
  const kp = Math.min(1.06, spr(t, 87.0, 2.6, .5));
  if (kp > .01) {
    g.save();
    g.globalAlpha = clamp(kp * 1.5);
    g.font = `700 50px ${FONT}`;
    const s = '@bitcoinbuddyhq on X', w = g.measureText(s).width + 76, h = 92, cx = X + w / 2, cy = 652;
    g.translate(cx, cy);
    g.scale(.8 + .2 * kp, .8 + .2 * kp);
    g.fillStyle = '#F7931A';
    g.beginPath();
    g.roundRect(-w / 2, -h / 2, w, h, h / 2);
    g.fill();
    g.fillStyle = '#1A1A1A';
    g.textAlign = 'center';
    g.fillText(s, 0, 17);
    g.restore();
  }
  put('github.com/bitcoinbuddyhq', X + 4, 768, 46, 600, '#1A1A1A', ez(t, 87.25, 87.6), 18);
  g.textAlign = 'center';
  put('The bot is in early testing. The playbook is being written.', 960, 1000, 36, 500, '#5B6470', ez(t, 85.5, 85.9), 0);
  g.restore();
}
