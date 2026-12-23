import { lin, mix3 } from './engine.js';
export const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
export const ez = (t, a, b) => {
  const x = clamp((t - a) / (b - a));
  return x * x * x * (x * (x * 6 - 15) + 10);
}; // smooth start and stop
export const out = (t, a, b) => 1 - (1 - clamp((t - a) / (b - a))) ** 3, inn = (t, a, b) => clamp((t - a) / (b - a)) ** 3;
export const spr = (t, t0, f = 2.2, z = .45) => {
  const x = t - t0;
  if (x <= 0) return 0;
  const w = 2 * PI * f, d = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * x) * (Math.cos(d * x) + z * w / d * Math.sin(d * x));
};
export const kick = (t, t0, f = 3.4, z = .22) => {
  const x = t - t0;
  if (x <= 0) return 0;
  const w = 2 * PI * f;
  return Math.exp(-z * w * x) * Math.sin(w * x);
}; // hit, then ring out
export const keys = (t, ks, f = 2.2, z = .5) => {
  let v = ks[0][1];
  for (let i = 1; i < ks.length; i++) v += (ks[i][1] - ks[i - 1][1]) * spr(t, ks[i][0], ks[i][2] ?? f, ks[i][3] ?? z);
  return v;
};
export const path = (t, ks) => {
  let i = 0;
  while (i < ks.length - 1 && t >= ks[i + 1][0]) i++;
  const a = ks[i], b = ks[i + 1];
  if (!b || t <= a[0]) return a.slice(1);
  const k = ez(t, a[0], b[0]);
  return a.slice(1).map((v, j) => lerp(v, b[j + 1], k));
};
export const pop = (t, a, b = 1e9, f = 2.6, z = .5) => Math.max(0, spr(t, a, f, z)) * (1 - inn(t, b - .22, b));
export const hash = n => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
// blinks at irregular moments; the same seed always blinks at the same time
export const blink = (t, seed = 0) => {
  const p = 2.9 + hash(seed) * 1.3, k = Math.floor((t + hash(seed + 9) * p) / p), x =
    (t + hash(seed + 9) * p) - k * p - hash(seed + k * 3.7) * (p - .4);
  return x > 0 && x < .17 ? Math.sin(PI * x / .17) : 0;
};
export const shake = (t, hits) => {
  let x = 0, y = 0;
  for (const [h, a] of hits) {
    const d = t - h;
    if (d > 0 && d < 1) {
      const e = a * Math.exp(-7.5 * d);
      x += e * Math.sin(d * 61 + h);
      y += e * Math.cos(d * 73 + h * 2);
    }
  }
  return [x, y];
};
// a chain of hops through [time, x, z]; returns place, squash and bend
export const hops = (t, ps, h = 1.2) => {
  let x = ps[0][1], z = ps[0][2] || 0, y = 0, sq = 1, bend = 0;
  const n = ps.length;
  for (let i = 0; i < n - 1; i++) {
    const a = ps[i], b = ps[i + 1];
    if (t >= b[0]) {
      x = b[1];
      z = b[2] || 0;
      continue;
    }
    if (t > a[0]) {
      const u = (t - a[0]) / (b[0] - a[0]);
      x = lerp(a[1], b[1], u);
      z = lerp(a[2] || 0, b[2] || 0, u);
      const hh = b[3] ?? h;
      y = 4 * hh * u * (1 - u);
      sq += .13 * Math.sin(PI * u);
      bend += -.035 * Math.sign(b[1] - a[1]) * Math.cos(PI * u);
    }
    break;
  }
  for (let i = 1; i < n; i++) {
    const d = t - ps[i][0];
    if (d > 0 && d < 1.2) sq -= .26 * Math.exp(-9 * d) * Math.cos(2 * PI * 3.1 * d);
  }
  const pre = ps[0][0] - t;
  if (pre > 0 && pre < .16) sq -= .16 * Math.sin(PI * (1 - pre / .16));
  return { x, y, z, sq: clamp(sq, .55, 1.5), bend };
};
// something falls from height H and lands at time t0 with a small bounce
export const fall = (t, t0, H = 14, b = .5) => {
  const T = .42;
  if (t < t0 - T) return H;
  if (t < t0) {
    const u = (t - (t0 - T)) / T;
    return H * (1 - u * u);
  }
  const d = t - t0, B = .30;
  return d < B ? 4 * b * (d / B) * (1 - d / B) : 0;
};
// comes up through the floor, goes back down through it, and one jump on the spot
export const up = (t, a, H = 8, f = 1.9) => -H * (1 - Math.min(1.2, spr(t, a, f, .62)));
export const gone = (t, a, H = 8, d = .42) => -H * inn(t, a, a + d);
export const leap = (t, a, d, h) => t > a && t < a + d ? 4 * h * (t - a) / d * (1 - (t - a) / d) : 0;
export const lookTo = (from, to, k = 7, m = .62) => {
  const dx = to[0] - from[0], dy = to[1] - from[1], n = Math.hypot(dx, dy) || 1, s = Math.min(m, n / k);
  return [dx / n * s, dy / n * s];
};
export const env = {}; // each character's speech loudness, 100 values a second
export const loud = (id, t, at) => {
  const e = env[id];
  if (!e) return 0;
  const i = (t - at) * 100;
  return i < 0 || i >= e.length - 1 ? 0 : lerp(e[Math.floor(i)], e[Math.floor(i) + 1], i % 1);
};
export { lin, mix3 };
