"""Instruments and tools. Every sound is computed here; there are no samples."""

import numpy as np, functools, json

SR = 48000
DUR = 90.0
N = int(SR * DUR)
TAU = 2 * np.pi
B = 60 / 112
BAR = 4 * B
CUE = json.load(open("cues.json"))


def at(bar, beat=1.0):
    return (bar - 1) * BAR + (beat - 1) * B


def T(d):
    return np.arange(int(d * SR)) / SR


def hz(m):
    return 440.0 * 2 ** ((np.asarray(m, float) - 69) / 12)


PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def nn(s):
    if not isinstance(s, str):
        return s
    p = PC[s[0]]
    i = 1
    while s[i] in "#b":
        p += 1 if s[i] == "#" else -1
        i += 1
    return p + 12 * (int(s[i:]) + 1)


def env(d, a=0.004, r=0.02):
    n = int(d * SR)
    e = np.ones(n)
    k = min(n, max(1, int(a * SR)))
    e[:k] = np.sin(np.linspace(0, np.pi / 2, k)) ** 2
    k = min(n, max(1, int(r * SR)))
    e[-k:] *= np.cos(np.linspace(0, np.pi / 2, k)) ** 2
    return e


def rnd(seed):
    return np.random.default_rng(seed)


def shape(x, fn):  # filter by drawing the response directly
    n = len(x)
    m = 1 << int(np.ceil(np.log2(n + 2048)))
    X = np.fft.rfft(x, m)
    f = np.fft.rfftfreq(m, 1 / SR)
    return np.fft.irfft(X * fn(np.maximum(f, 1.0)), m)[:n]


def lp(fc, o=4):
    return lambda f: 1 / np.sqrt(1 + (f / fc) ** o)


def hp(fc, o=4):
    return lambda f: 1 / np.sqrt(1 + (fc / f) ** o)


def bp(fc, q=2.0):
    return lambda f: 1 / np.sqrt(1 + (q * (f / fc - fc / f)) ** 2)


def peak(fc, db, w=0.5):
    return lambda f: 10 ** (db / 20 * np.exp(-((np.log2(f / fc) / w) ** 2)))


def mul(*fs):
    return lambda f: functools.reduce(lambda a, b: a * b, [g(f) for g in fs])


def noise(d, seed=1, fn=None):
    x = rnd(seed).standard_normal(int(d * SR))
    return x if fn is None else shape(x, fn)


def norm(x, p=1.0):
    m = np.max(np.abs(x))
    return x * (p / m) if m > 0 else x


class Bus:
    def __init__(s):
        s.b = np.zeros((N + 4 * SR, 2))
        s.r = rnd(5)

    def add(s, x, t, g=1.0, pan=0.0, human=0.0):
        t = max(0, t + (s.r.uniform(-human, human) if human else 0))
        i = int(round(t * SR))
        n = min(len(x), len(s.b) - i)
        if n <= 0:
            return
        if x.ndim == 1:
            a = (np.clip(pan, -1, 1) + 1) * np.pi / 4
            s.b[i : i + n, 0] += x[:n] * g * np.cos(a) * 1.414
            s.b[i : i + n, 1] += x[:n] * g * np.sin(a) * 1.414
        else:
            s.b[i : i + n] += x[:n] * g


# ---------- plucked, struck and blown ----------
def partials(f, d, ratios, amps, decs, a=0.0015, seed=0, detune=0.0):
    t = T(d)
    y = np.zeros(len(t))
    r = rnd(seed)
    for q, m, k in zip(ratios, amps, decs):
        if f * q < 17000:
            y += m * np.sin(TAU * f * q * (1 + detune * r.uniform(-1, 1)) * t + r.uniform(0, 0.6)) * np.exp(-k * t)
    return y * env(d, a, min(0.05, d / 4))


def string(f, d, pos, slope, d0, d1, a=0.0015, inh=0.0, top=9000, seed=0):
    n = max(2, min(36, int(top / f)))
    k = np.arange(1, n + 1)
    return partials(
        f,
        d,
        k * np.sqrt(1 + inh * k * k),
        np.abs(np.sin(np.pi * k * pos)) / k**slope + 0.001,
        d0 + d1 * k**1.7,
        a,
        seed,
    )


@functools.lru_cache(None)
def pizz(m, d=0.55):
    f = hz(m)
    y = string(f, d, 0.19, 1.25, 7.5 + f / 160, 0.55, seed=m) + 0.12 * np.pad(
        noise(0.02, m, bp(1500, 0.7)) * env(0.02, 0.001, 0.015), (0, int(d * SR) - int(0.02 * SR))
    )
    return norm(shape(y, mul(peak(300, 4, 0.5), peak(700, 2, 0.4), lp(5200))), 0.8)


@functools.lru_cache(None)
def guitar(m, d=1.8):
    f = hz(m)
    y = string(f, d, 0.15, 1.08, 1.6 + f / 420, 0.075, seed=m + 3)
    y[: int(0.014 * SR)] += 0.10 * noise(0.014, m, bp(2300, 0.8)) * env(0.014, 0.001, 0.01)
    return norm(shape(y, mul(peak(190, 3, 0.5), peak(2600, 2, 0.6), lp(7500))), 0.8)


@functools.lru_cache(None)
def bass(m, d=0.6):
    f = hz(m)
    t = T(d)
    y = string(f, d, 0.23, 1.35, 2.6, 0.12, 0.004, top=2600, seed=m)
    y += 0.55 * np.sin(TAU * f * t) * np.exp(-3.0 * t) * env(d, 0.006, 0.04)
    y[: int(0.02 * SR)] += 0.10 * noise(0.02, m, bp(900, 0.8)) * env(0.02, 0.001, 0.015)
    return norm(y * env(d, 0.003, 0.05), 0.9)


@functools.lru_cache(None)
def kalimba(m, d=1.5):
    f = hz(m)
    y = partials(f, d, [1, 2.0, 3.01, 5.43, 8.9], [1, 0.16, 0.05, 0.15, 0.05], [3.4, 7, 9, 16, 26], 0.0012, m)
    y[: int(0.012 * SR)] += 0.10 * noise(0.012, m, bp(1100, 1)) * env(0.012, 0.0008, 0.01)
    return norm(y, 0.8)


@functools.lru_cache(None)
def marimba(m, d=0.8):
    f = hz(m)
    y = partials(f, d, [1, 3.93, 9.2], [1, 0.22, 0.05], [6 + f / 260, 16, 42], 0.0012, m)
    return norm(y, 0.8)


@functools.lru_cache(None)
def glock(m, d=2.2):
    f = hz(m)
    return norm(
        partials(f, d, [1, 2.0, 2.756, 5.404, 8.933], [1, 0.06, 0.38, 0.18, 0.07], [2.4, 4, 4.2, 7.5, 14], 0.0008, m),
        0.7,
    )


@functools.lru_cache(None)
def musicbox(m, d=2.4):
    f = hz(m)
    return norm(
        partials(f, d, [1, 2.0, 3.0, 4.2, 6.3], [1, 0.30, 0.16, 0.12, 0.05], [2.6, 4.0, 6.5, 10, 18], 0.0008, m), 0.7
    )


@functools.lru_cache(None)
def epiano(m, d=1.6):
    f = hz(m)
    t = T(d)
    y = np.sin(TAU * f * t + 1.15 * np.exp(-2.6 * t) * np.sin(TAU * f * t)) * np.exp(-1.5 * t) + 0.11 * np.sin(
        TAU * f * 14 * t
    ) * np.exp(-22 * t) * (f * 14 < 15000)
    return norm(y * env(d, 0.003, 0.12), 0.8)


@functools.lru_cache(None)
def whistle(m, d, frm=None):
    t = T(d)
    f1 = hz(m)
    f0 = hz(frm) if frm is not None else f1 * 2 ** (-70 / 1200)
    gl = f1 + (f0 - f1) * np.exp(-t / 0.028)
    vib = 1 + 0.0105 * np.sin(TAU * 5.4 * t) * np.clip((t - 0.14) / 0.18, 0, 1)
    ph = TAU * np.cumsum(gl * vib) / SR
    br = noise(d, int(m) + 9, bp(f1, 5))
    br = br / (np.std(br) + 1e-9)
    return (np.sin(ph) + 0.07 * np.sin(2 * ph) + 0.055 * br) * env(d, 0.035, min(0.09, d / 3)) * 0.7


# ---------- wavetables: strings, choir, organ, brass, reeds, the bot's voice ----------
@functools.lru_cache(None)
def table(kind, f):
    k = np.arange(1, max(2, min(90, int(11000 / f))) + 1)
    fk = k * f
    if kind == "saw":
        a = 1 / k * lp(3800, 4)(fk)
    elif kind == "soft":
        a = 1 / k * lp(1100, 4)(fk)
    elif kind == "square":
        a = np.where(k % 2, 1 / k, 0.02) * lp(3600, 4)(fk)
    elif kind == "reed":
        a = 1 / k**0.85 * lp(3400, 5)(fk) * (1 + 0.7 * (k % 2))
    elif kind == "ah":
        a = (
            1
            / k**0.7
            * (
                np.exp(-(((fk - 780) / 170) ** 2))
                + 0.55 * np.exp(-(((fk - 1180) / 190) ** 2))
                + 0.22 * np.exp(-(((fk - 2800) / 380) ** 2))
                + 0.16 * np.exp(-((fk / 420) ** 2))
                + 0.02
            )
        )
    elif kind == "brass":
        a = 1 / k**0.9 * lp(2100, 4)(fk)
    x = np.arange(4096) / 4096
    r = rnd(len(k))
    ph = r.uniform(0, TAU, len(k)) if kind in ("saw", "soft", "ah") else np.zeros(len(k))
    y = (a[:, None] * np.sin(TAU * k[:, None] * x[None] + ph[:, None])).sum(0)
    y -= y.mean()
    y /= np.sqrt(np.mean(y**2))
    return np.append(y, y[0])


def osc(kind, f, d, cents=0.0, ph=0.0, vib=0.0, rate=5.2, bend=None):
    t = T(d)
    w = f * 2 ** (
        (cents + vib * np.sin(TAU * rate * t + ph * 7) * np.clip(t / 0.35, 0, 1) + (bend(t) if bend is not None else 0))
        / 1200
    )
    p = (np.cumsum(np.broadcast_to(w, t.shape)) / SR + ph) % 1.0
    return np.interp(p * 4096, np.arange(4097), table(kind, float(f)))


@functools.lru_cache(None)
def ens(kind, m, d, a=0.25, r=0.35, spread=9.0, voices=5, vib=8.0):  # a section of players, already stereo
    f = float(hz(m))
    g = rnd(int(m) * 7 + len(kind))
    out = np.zeros((int(d * SR), 2))
    for i in range(voices):
        y = osc(kind, f, d, g.uniform(-spread, spread), g.uniform(), vib * g.uniform(0.6, 1.2), g.uniform(4.6, 5.9))
        p = (i / (voices - 1) if voices > 1 else 0.5) * 1.4 - 0.7
        q = (p + 1) * np.pi / 4
        out += y[:, None] * [np.cos(q), np.sin(q)]
    return out / voices**0.5 * env(d, a, min(r, d / 2))[:, None] * 0.22


@functools.lru_cache(None)
def organ(m, d):
    f = float(hz(m))
    t = T(d)
    y = np.zeros(len(t))
    g = rnd(int(m))
    lz = 1 + 0.0011 * np.sin(TAU * 6.1 * t)
    for q, a in [(0.5, 0.55), (1, 1), (1.498, 0.28), (2, 0.75), (3, 0.38), (4, 0.42), (5, 0.16), (6, 0.2), (8, 0.22)]:
        if f * q < 9000:
            y += a * np.sin(TAU * np.cumsum(f * q * lz) / SR + g.uniform(0, 6)) + a * 0.35 * np.sin(
                TAU * f * q * 1.0032 * t + g.uniform(0, 6)
            )
    return norm(y, 0.8) * env(d, 0.012, min(0.10, d / 3))


@functools.lru_cache(None)
def brass(m, d, a=0.05, vib=10.0, bend=0.0):
    f = float(hz(m))
    t = T(d)
    e = env(d, a, min(0.18, d / 2))
    y = np.zeros(len(t))
    o = np.clip(t / (a * 2.2), 0, 1) * np.exp(-t * 0.5)
    for i, c in enumerate((-5, 0, 6)):
        b = osc("brass", f, d, c, i * 0.3, vib, 5.1, (lambda q: bend * (q / d) ** 2) if bend else None)
        s = osc("soft", f, d, c, i * 0.3, vib, 5.1, (lambda q: bend * (q / d) ** 2) if bend else None)
        y += b * o + s * (1 - o)
    return norm(y, 0.8) * e


@functools.lru_cache(None)
def beep(m, d=0.22):
    f = float(hz(m))
    t = T(d)
    y = osc("square", f, d, 0, 0, 0, 5, lambda q: -140 * np.exp(-q / 0.012))
    y = y * (0.35 + 0.65 * np.exp(-t * 9))
    return norm(shape(y, lp(4200)), 0.55) * env(d, 0.003, 0.04)


@functools.lru_cache(None)
def accordion(m, d):
    f = float(hz(m))
    return norm(osc("reed", f, d, -7) + osc("reed", f, d, 8, 0.4), 0.6) * env(d, 0.018, 0.05)


# ---------- drums ----------
@functools.lru_cache(None)
def kick(v=0):
    t = T(0.36)
    return norm(
        np.sin(TAU * np.cumsum(50 + 95 * np.exp(-t / 0.022) + 260 * np.exp(-t / 0.0035)) / SR) * np.exp(-t * 11)
        + 0.05 * noise(0.36, 3, bp(3200, 0.8)) * np.exp(-t * 320),
        0.95,
    ) * env(0.36, 0.001, 0.06)


@functools.lru_cache(None)
def snap(v=0):
    t = T(0.22)
    y = np.zeros(len(t))
    for o, g in [(0, 0.5), (0.009, 1)]:
        q = np.clip(t - o, 0, None)
        y += g * (t >= o) * np.exp(-q * 60)
    return norm(noise(0.22, 40 + v, bp(2300, 2.4)) * y + 0.5 * noise(0.22, 50 + v, bp(1250, 4)) * y, 0.8)


@functools.lru_cache(None)
def clap(v=0):
    t = T(0.30)
    y = np.zeros(len(t))
    for o in (0, 0.010, 0.021, 0.030):
        q = np.clip(t - o, 0, None)
        y += (t >= o) * np.exp(-q * (150 if o < 0.03 else 22)) * (0.7 if o < 0.03 else 0.8)
    return norm(noise(0.30, 60 + v, mul(bp(1300, 0.9), hp(600))) * y, 0.8)


@functools.lru_cache(None)
def shaker(v=0, d=0.09):
    t = T(d)
    return norm(noise(d, 70 + v, mul(hp(5200, 6), lp(13000))) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6, 0.5)


@functools.lru_cache(None)
def hat(v=0, d=0.06):
    return norm(noise(d, 80 + v, hp(7800, 8)) * np.exp(-T(d) * 70), 0.5)


@functools.lru_cache(None)
def brush(v=0):
    t = T(0.20)
    return norm(
        noise(0.20, 90 + v, mul(bp(2600, 0.5), hp(500))) * np.exp(-t * 24)
        + 0.35 * np.sin(TAU * 195 * t) * np.exp(-t * 34),
        0.7,
    ) * env(0.20, 0.002, 0.05)


@functools.lru_cache(None)
def timpani(m, d=1.7):
    f = hz(m)
    t = T(d)
    y = sum(
        a * np.sin(TAU * np.cumsum(f * q * (1 + 0.035 * np.exp(-t / 0.05))) / SR) * np.exp(-k * t)
        for q, a, k in [(1, 1, 2.4), (1.5, 0.55, 3.4), (1.99, 0.35, 4.4), (2.44, 0.2, 6), (2.9, 0.12, 8)]
    )
    return norm(y + 0.35 * noise(d, m, lp(420)) * np.exp(-t * 26), 0.95) * env(d, 0.002, 0.2)


@functools.lru_cache(None)
def cymbal(d=2.2, v=0):
    t = T(d)
    y = noise(d, 100 + v, mul(hp(3200, 4), lp(14500))) * (np.exp(-t * 2.2) + 0.6 * np.exp(-t * 16))
    y += 0.10 * partials(410, d, [1, 1.34, 1.79, 2.31, 3.02, 4.16, 5.43, 7.1], [1] * 8, [3] * 8, 0.001, v)
    return norm(y, 0.7) * env(d, 0.001, 0.3)


def swell(d, v=0):
    return cymbal(d + 0.3, v)[: int(d * SR)][::-1].copy() * np.linspace(0, 1, int(d * SR)) ** 1.8


@functools.lru_cache(None)
def block(m=84):
    return norm(partials(hz(m), 0.14, [1, 2.7, 4.6], [1, 0.3, 0.1], [42, 70, 100], 0.0006, m), 0.8)


# ---------- moving noise, thuds, metal ----------
_bands = {}


def _band(seed, L=5.0):
    if seed not in _bands:
        n = int(L * SR)
        X = np.fft.rfft(rnd(seed).standard_normal(n))
        f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1)
        cs = np.linspace(np.log2(55), np.log2(16500), 34)
        w = cs[1] - cs[0]
        _bands[seed] = (cs, np.stack([np.fft.irfft(X * np.clip(1 - np.abs(np.log2(f) - c) / w, 0, 1), n) for c in cs]))
        _bands[seed] = (cs, _bands[seed][1] / (_bands[seed][1].std(1, keepdims=True) + 1e-9))
    return _bands[seed]


def whoosh(d, f, w=0.8, amp=None, seed=1, tilt=0.0):  # f: function of 0..1 giving the centre in Hz
    cs, X = _band(seed)
    n = int(d * SR)
    u = np.linspace(0, 1, n)
    c = np.log2(f(u))
    y = np.zeros(n)
    for i, b in enumerate(cs):
        y += X[i, :n] * np.exp(-(((b - c) / w) ** 2))
    return norm(y * (np.sin(np.pi * u) ** 1.5 if amp is None else amp(u)), 0.7)


def thud(f=70, d=0.4, k=12, slap=0.3, sf=900, seed=1):
    t = T(d)
    return norm(
        np.sin(TAU * np.cumsum(f * (1 + 1.2 * np.exp(-t / 0.016))) / SR) * np.exp(-k * t)
        + slap * noise(d, seed, bp(sf, 0.6)) * np.exp(-t * 48),
        0.95,
    ) * env(d, 0.0015, 0.08)


def metal(f, d, ratios=(1, 1.47, 2.09, 2.56, 3.39, 4.08, 5.9), k=4.0, seed=1):
    return norm(
        partials(
            f,
            d,
            ratios,
            [1 / (i + 1) ** 0.5 for i in range(len(ratios))],
            [k * (1 + 0.5 * i) for i in range(len(ratios))],
            0.0008,
            seed,
        ),
        0.8,
    )


def blip(f0, f1, d, curve=1.0, h=0.15):
    t = T(d)
    u = t / d
    p = TAU * np.cumsum(f0 * (f1 / f0) ** (u**curve)) / SR
    return (np.sin(p) + h * np.sin(2 * p)) * env(d, 0.004, d * 0.5) * 0.7


def pop_(m=72, d=0.11):
    f = float(hz(m))
    return norm(blip(f * 0.55, f * 1.15, d, 0.55, 0.08) * np.exp(-T(d) * 14), 0.8)


# ---------- rooms ----------
@functools.lru_cache(None)
def room(rt=1.4, bright=5500, pre=0.012, seed=11):
    n = int((rt * 1.15 + pre) * SR)
    t = np.arange(n) / SR
    out = []
    for s in (seed, seed + 1):
        x = rnd(s).standard_normal(n)
        lo = shape(x, mul(hp(180, 2), lp(900, 2))) * np.exp(-6.9 * t / rt)
        hi = shape(x, mul(hp(900, 2), lp(bright, 2))) * np.exp(-6.9 * t / (rt * 0.62))
        y = lo * 0.8 + hi
        y = np.concatenate([np.zeros(int(pre * SR)), y])[:n]
        y *= np.clip((t - pre) / 0.006, 0, 1)
        out.append(y / np.sqrt(np.sum(y**2)))
    return np.stack(out, 1)


def reverb(x, ir):
    n = len(x)
    m = 1 << int(np.ceil(np.log2(n + len(ir))))
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, c], m) * np.fft.rfft(ir[:, c], m), m)[:n] for c in (0, 1)], 1)


def lufs(x):  # BS.1770 loudness with gating (weighting applied as a magnitude response)
    kw = lambda f: 1 / np.sqrt(1 + (38 / f) ** 4) * 10 ** (4.0 / 20 / (1 + (1680 / f) ** 2.6))
    y = np.stack([shape(x[:, c], kw) for c in (0, 1)], 1)
    h = int(0.1 * SR)
    e = np.add.reduceat((y**2).sum(1), np.arange(0, len(y), h))[: len(y) // h] / h
    e = np.convolve(e, np.ones(4) / 4, "valid")
    L = -0.691 + 10 * np.log10(e + 1e-12)
    g = e[L > -70]
    if not len(g):
        return -99.0, L
    th = -0.691 + 10 * np.log10(g.mean()) - 10
    g = e[(L > -70) & (L > th)]
    return -0.691 + 10 * np.log10(g.mean()), L
