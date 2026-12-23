"""The mix: voices in front, music ducks under them, everything lands at -14 LUFS."""

import wave
from snd import *
from concurrent.futures import ThreadPoolExecutor

TP = ThreadPoolExecutor(4)
two = lambda fn: list(TP.map(fn, (0, 1)))
v, bg, m, f, key = [np.load(q + ".npy").astype(float) for q in ("voice", "bg", "music", "fx", "key")]
H = 96
block = lambda x: np.sqrt((x[: len(x) // H * H].reshape(-1, H, 2) ** 2).mean((1, 2)) + 1e-14)
e = 20 * np.log10(block(key))
on = (e > -46).astype(float)  # 2 ms steps
look = 40
on = np.concatenate([on[look:], np.zeros(look)])
s = 0.0
g = np.zeros(len(on))
a, r = np.exp(-1 / 38), np.exp(-1 / 170)
hold = 0
for i, q in enumerate(on):
    hold = 90 if q else max(0, hold - 1)
    t = 1.0 if hold else 0.0
    s = a * s + (1 - a) * t if t > s else r * s + (1 - r) * t
    g[i] = s
g = np.interp(np.arange(N), np.arange(len(g)) * H, g)
duck = lambda db: (10 ** (-db * g / 20))[:, None]
notch = lambda x, db: np.stack(
    two(lambda c: shape(x[:, c], peak(2300, -db, 1.1))), 1
)  # leave room where consonants live
MUSIC, FX = 10 ** (-6.2 / 20), 10 ** (-3.0 / 20)
air = lambda f: 10 ** (4.5 / 20 / (1 + (3400 / f) ** 3))
m = np.stack(two(lambda c: shape(m[:, c], air)), 1)
mu = notch(m, 1.5) * MUSIC * duck(12.5)
se = f * FX * duck(6.5)
lec = bg * duck(5.0) * 0.9


def rng_(a, b):
    return slice(int(a * SR), int(b * SR))


worst = []
tab = []
for q in CUE["segs"]:
    if q["id"] == "B1":
        continue
    z = rng_(q["t"], max(q["end"], q["t"] + 0.45))
    lv, lm, lf = lufs(v[z])[0], lufs((mu + lec)[z])[0], lufs(se[z])[0]
    lb = 10 * np.log10(10 ** (lm / 10) + 10 ** (lf / 10))
    worst.append((lv - lb, q["id"], q["t"]))
    tab.append(f"{q['id']}@{q['t']:.1f}: {lv - lb:.0f} (music {lv - lm:.0f}, fx {lv - lf:.0f})")
print("dB the voice sits above everything else:")
print(" | ".join(tab))
x = v + mu + se + lec
x = np.stack(two(lambda c: shape(x[:, c], hp(28, 6))), 1)
fade = np.ones(N)
k = int(0.12 * SR)
fade[-k:] = np.cos(np.linspace(0, np.pi / 2, k)) ** 2
x *= fade[:, None]


def over(x):  # peaks between the samples: 4x oversampled, per 32-sample block
    def one(c):
        X = np.fft.rfft(x[:, c].astype(np.float32))
        Y = np.zeros(2 * N + 1, np.complex64)
        Y[: len(X)] = X
        return np.abs(np.fft.irfft(Y, 4 * N) * 4)[: N // 32 * 128].reshape(-1, 128).max(1)

    return np.maximum(*two(one))


def limit(x, ceil):
    p = over(x)
    need = np.minimum(1, ceil / np.maximum(p, 1e-9))
    w = 13
    pad = np.pad(need, w, mode="edge")
    mn = np.lib.stride_tricks.sliding_window_view(pad, 2 * w + 1).min(1)
    h = np.hanning(2 * w + 3)[1:-1]
    sm = np.convolve(np.pad(mn, w, mode="edge"), h / h.sum(), "valid")
    return x * np.interp(np.arange(N), np.arange(len(sm)) * 32 + 16, sm)[:, None], sm


gain = 10 ** ((-14.0 - lufs(x)[0]) / 20)
y, sm = limit(x * gain, 10 ** (-1.5 / 20))
gain *= 10 ** ((-14.0 - lufs(y)[0]) / 20)
y, sm = limit(x * gain, 10 ** (-1.5 / 20))
db = 20 * np.log10(sm)
hot = [i for i in range(len(db)) if db[i] < -2.5]
spots = sorted({round(i * 32 / SR, 1) for i in hot})
print(
    "master %.2f LUFS, true peak %.2f dB, limiter working %.1f%% of the time, deepest %.1f dB, harder than 2.5 dB at %s"
    % (lufs(y)[0], 20 * np.log10(over(y).max()), (db < -0.5).mean() * 100, db.min(), spots)
)
q = np.clip(
    np.round(
        (y + (np.random.default_rng(1).random(y.shape) - np.random.default_rng(2).random(y.shape)) / 32768) * 32767
    ),
    -32768,
    32767,
).astype("<i2")
w = wave.open("mix.wav", "wb")
w.setnchannels(2)
w.setsampwidth(2)
w.setframerate(SR)
w.writeframes(q.tobytes())
w.close()
np.save("stems.npy", np.stack([v * gain, mu * gain, se * gain, lec * gain]).astype(np.float32))
