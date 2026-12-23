"""The voices: cut at word times, placed on the clock, cleaned and levelled."""

import subprocess, json
from snd import *

VO = json.load(open("../film/vo.json"))
FILE = {q["id"]: q["file"] for q in json.load(open("../voice/lines.json"))}


def load(k):
    f = f"voice/{FILE[k]}.wav"
    pitch = {"b": 2 ** (2.6 / 12), "B": 2 ** (-1.1 / 12)}.get(k[0])
    af = "aresample=48000:resampler=soxr:precision=28" + (
        f",rubberband=pitch={pitch:.5f}:formant=shifted:pitchq=quality:transients=smooth:window=short" if pitch else ""
    )
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", f, "-af", af, "-f", "f32le", "-ac", "1", "-"], capture_output=True, check=True
    ).stdout
    return np.frombuffer(r, "<f4").astype(float)


def loud(x):
    L, _ = lufs(np.stack([x, x], 1))
    return L


def comp(x, th=-21.0, ratio=2.6, att=0.006, rel=0.11):  # gentle levelling, computed on a 1 ms envelope
    h = 48
    e = np.sqrt(np.convolve(x**2, np.hanning(480) / np.hanning(480).sum(), "same"))[::h] + 1e-7
    d = 20 * np.log10(e)
    want = np.minimum(0, (th - d) * (1 - 1 / ratio))
    g = np.zeros(len(d))
    s = 0.0
    a, r = np.exp(-1 / (att * 1000)), np.exp(-1 / (rel * 1000))
    for i, q in enumerate(want):
        s = a * s + (1 - a) * q if q < s else r * s + (1 - r) * q
        g[i] = s
    return x * 10 ** (np.interp(np.arange(len(x)), np.arange(len(g)) * h, g) / 20)


def deess(x, lo=5200, hi=12000, th=10.0):  # turn hiss down only while it is too strong
    s = shape(x, lambda f: (1 / np.sqrt(1 + (lo / f) ** 8)) * (1 / np.sqrt(1 + (f / hi) ** 8)))
    w = np.hanning(960) / np.hanning(960).sum()
    es = np.sqrt(np.convolve(s**2, w, "same")) + 1e-7
    ref = np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2)) if (np.abs(x) > 0.01).any() else 1
    over = 20 * np.log10(es / ref) + 18
    cut = np.clip(over, 0, th)
    return x + s * (10 ** (-cut / 20) - 1), float((cut > 1).mean())


EQ = {
    "n": mul(hp(78, 6), peak(260, -2.0, 0.6), peak(3400, 2.0, 0.7), peak(7800, -2.0, 0.7)),
    "b": mul(hp(130, 6), peak(420, -1.5, 0.6), peak(3800, 2.0, 0.7)),
    "B": mul(hp(70, 6), peak(230, -1.0, 0.6), peak(3200, 3.0, 0.7)),
}


def tame(x, ceil=0.46):  # catch single loud syllables here, so the final limiter does not have to
    b = 48
    n = len(x) // b
    p = np.abs(x[: n * b]).reshape(-1, b).max(1)
    need = np.minimum(1, ceil / np.maximum(p, 1e-6))
    w = 6
    mn = np.lib.stride_tricks.sliding_window_view(np.pad(need, w, mode="edge"), 2 * w + 1).min(1)
    k = np.hanning(2 * w + 3)[1:-1]
    g = np.convolve(np.pad(mn, w, mode="edge"), k / k.sum(), "valid")
    return x * np.interp(np.arange(len(x)), np.arange(n) * b + b / 2, g)


V, Z, bg = Bus(), Bus(), Bus()
src = {}
rep = []
for s in CUE["segs"]:
    k = s["id"]
    who = "n" if k[0] == "n" else k[0]
    if k not in src:
        x = load(k)
        x = shape(x, EQ[who])
        x, ds = deess(x)
        x = comp(x * 10 ** ((-20 - loud(x)) / 20))
        x *= 10 ** ((-20 - loud(x)) / 20)
        x = tame(x)
        x *= 10 ** ((-20 - loud(x)) / 20)
        src[k] = x
        rep.append(f"{k}:{ds * 100:.0f}%")
    x = src[k]
    w = VO[k]["words"]
    a, b = s["a"], s["b"]
    p0 = w[a - 1]["e"] if a else 0
    p1 = w[b + 1]["s"] if b + 1 < len(w) else len(x) / SR
    i0 = max(w[a]["s"] - 0.07, (p0 + w[a]["s"]) / 2 if a else 0, 0)
    i1 = min(w[b]["e"] + 0.16, (w[b]["e"] + p1) / 2 if b + 1 < len(w) else len(x) / SR)
    y = x[int(i0 * SR) : int(i1 * SR)].copy()
    f = int(0.010 * SR)
    y[:f] *= np.linspace(0, 1, f)
    y[-f * 2 :] *= np.linspace(1, 0, f * 2)
    t = s["t"] - (w[a]["s"] - i0)
    if k == "B1":
        n = int((19.07 - t) * SR)
        y = y[:n]
        y[-480:] *= np.linspace(1, 0, 480)
        y = shape(y, mul(hp(240, 4), lp(3600, 4)))
        bg.add(y, t, 0.42, -0.30)
        Z.add(y, t, 0.22, -0.3)
        continue  # the lecture runs on behind the storyteller
    pan = {"n": 0, "b": 0.16, "B": -0.16}[who]
    g = {"n": 1.0, "b": 0.95, "B": 1.0}[who]
    V.add(y, t, g, pan)
    Z.add(y, t, g * (0.05 if who == "n" else 0.10), pan)
air = reverb(Z.b, room(0.45, 7000, 0.010, 31)) * 0.8
np.save("voice.npy", (V.b + air)[:N].astype(np.float32))
np.save("bg.npy", bg.b[:N].astype(np.float32))
np.save("key.npy", V.b[:N].astype(np.float32))
print(
    "voice: loudness %.1f LUFS, peak %.2f; hiss control active" % (lufs(V.b[:N])[0], np.abs(V.b).max()), " ".join(rep)
)
