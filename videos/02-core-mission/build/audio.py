#!/usr/bin/env python3
"""Deterministic procedural audio generator for Bitcoin Buddy 02-core-mission (85.0s).

Generates two stereo 44.1 kHz music beds in assets/audio/ and nine crisp SFX in
assets/sfx/ (including cold-gas thruster burst for the flying car demo).

Timeline alignment:
  - dark_pulse.wav:     0.0s .. 31.0s (Acts 1 & 2, pulls back at 28.4s for punchline)
  - bright_mission.wav: 31.0s .. 85.0s (Acts 3..7, crash dip at 59.8s..68.2s global)

Run: python3 build/audio.py
"""
import array
import math
import os
import random
import struct
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DIR = os.path.join(ROOT, "assets", "audio")
SFX_DIR = os.path.join(ROOT, "assets", "sfx")

SR = 44100
BPM = 110.0
BEAT = 60.0 / BPM
BAR = 4.0 * BEAT

NOTE_FREQ = {}
_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
for _oct in range(1, 7):
    for _idx, _nm in enumerate(_NAMES):
        _midi = (_oct + 1) * 12 + _idx
        NOTE_FREQ[f"{_nm}{_oct}"] = 440.0 * (2.0 ** ((_midi - 69) / 12.0))


def write_wav(path, left, right=None, peak_target=0.88):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if right is None:
        right = left
    n = min(len(left), len(right))
    mx = 1e-6
    for i in range(n):
        a = abs(left[i])
        b = abs(right[i])
        if a > mx:
            mx = a
        if b > mx:
            mx = b
    gain = min(1.0, peak_target / mx) if mx > peak_target else peak_target / mx
    buf = bytearray(n * 4)
    pack = struct.pack_into
    tanh = math.tanh
    for i in range(n):
        l = tanh(left[i] * gain)
        r = tanh(right[i] * gain)
        il = max(-32767, min(32767, int(l * 32767)))
        ir = max(-32767, min(32767, int(r * 32767)))
        pack("<hh", buf, i * 4, il, ir)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(buf)


def mix_into(dst_l, dst_r, src, start_sec, vol=1.0, pan=0.0):
    i0 = int(start_sec * SR)
    n_dst = len(dst_l)
    n_src = len(src)
    if i0 >= n_dst or i0 + n_src <= 0:
        return
    gl = vol * math.cos((pan + 1.0) * math.pi / 4.0) * 1.4142
    gr = vol * math.sin((pan + 1.0) * math.pi / 4.0) * 1.4142
    s0 = max(0, -i0)
    d0 = max(0, i0)
    count = min(n_src - s0, n_dst - d0)
    for k in range(count):
        v = src[s0 + k]
        dst_l[d0 + k] += v * gl
        dst_r[d0 + k] += v * gr


# ---------------------------------------------------------------- instrument templates
def make_pluck(freq, dur=0.75, warmth=1.0):
    n = int(dur * SR)
    out = array.array("f", [0.0]) * n
    w = 2.0 * math.pi * freq / SR
    att = max(1, int(0.012 * SR))
    sin = math.sin
    exp = math.exp
    for i in range(n):
        t = i / SR
        a = (i / att) if i < att else 1.0
        env1 = a * exp(-t * (4.2 / warmth))
        env2 = a * exp(-t * (10.5 / warmth))
        env3 = a * exp(-t * (18.0 / warmth))
        out[i] = (
            0.70 * sin(w * i) * env1
            + 0.24 * sin(2.0 * w * i) * env2
            + 0.08 * sin(3.0 * w * i) * env3
        )
    return out


def make_pad(freqs, dur=2.4):
    n = int(dur * SR)
    out = array.array("f", [0.0]) * n
    att = int(0.32 * SR)
    rel = int(0.55 * SR)
    sin = math.sin
    ws = []
    for f in freqs:
        ws.append((2.0 * math.pi * f / SR, 1.0))
        ws.append((2.0 * math.pi * (f * 1.003) / SR, 0.45))
        ws.append((2.0 * math.pi * (f * 2.0) / SR, 0.12))
    scale = 1.0 / (len(freqs) * 1.5)
    for i in range(n):
        if i < att:
            env = 0.5 - 0.5 * math.cos(math.pi * i / att)
        elif i > n - rel:
            env = 0.5 - 0.5 * math.cos(math.pi * (n - i) / rel)
        else:
            env = 1.0
        s = 0.0
        for w, amp in ws:
            s += amp * sin(w * i)
        out[i] = s * env * scale
    return out


def make_bass(freq, dur=0.55):
    n = int(dur * SR)
    out = array.array("f", [0.0]) * n
    w = 2.0 * math.pi * freq / SR
    att = int(0.015 * SR)
    sin = math.sin
    exp = math.exp
    for i in range(n):
        t = i / SR
        a = (i / att) if i < att else 1.0
        env = a * exp(-t * 3.2) * (1.0 - max(0.0, (t - (dur - 0.06)) / 0.06))
        out[i] = (0.78 * sin(w * i) + 0.22 * sin(2.0 * w * i) * exp(-t * 5.0)) * max(0.0, env)
    return out


def make_kick(soft=False):
    dur = 0.22
    n = int(dur * SR)
    out = array.array("f", [0.0]) * n
    phase = 0.0
    f0 = 105.0 if soft else 135.0
    f1 = 44.0
    for i in range(n):
        t = i / SR
        freq = f1 + (f0 - f1) * math.exp(-t * 34.0)
        phase += 2.0 * math.pi * freq / SR
        env = math.exp(-t * (14.0 if soft else 11.5))
        click = math.exp(-t * 140.0) * (0.08 if soft else 0.16)
        out[i] = (math.sin(phase) + click) * env
    return out


def make_shaker(seed=7, dur=0.065):
    rng = random.Random(seed)
    n = int(dur * SR)
    out = array.array("f", [0.0]) * n
    prev = 0.0
    for i in range(n):
        t = i / SR
        x = rng.uniform(-1.0, 1.0)
        hp = x - 0.86 * prev
        prev = x
        att = min(1.0, i / (0.004 * SR))
        env = att * math.exp(-t * 58.0)
        out[i] = hp * env * 0.45
    return out


def make_snap(seed=19):
    rng = random.Random(seed)
    dur = 0.085
    n = int(dur * SR)
    out = array.array("f", [0.0]) * n
    prev = 0.0
    for i in range(n):
        t = i / SR
        x = rng.uniform(-1.0, 1.0)
        hp = x - 0.72 * prev
        prev = x
        body = math.sin(2.0 * math.pi * 680.0 * t) * math.exp(-t * 65.0)
        env = math.exp(-t * 42.0)
        out[i] = (0.55 * hp * env + 0.55 * body) * 0.7
    return out


# ---------------------------------------------------------------- music beds
def build_dark_pulse():
    """Act 1 & Act 2 (0.0s to 31.0s): moody, dry editorial pulse in D minor.

    Pulls back cleanly at 28.2s so 'Normies aren't dumb. Our pitch is.' lands with punch.
    """
    dur = 31.2
    n = int(dur * SR)
    L = array.array("f", [0.0]) * n
    R = array.array("f", [0.0]) * n

    chords = [
        ("D2", ["D3", "F3", "A3", "E4"]),
        ("A#1", ["A#2", "D3", "F3", "A3"]),
        ("C2", ["C3", "E3", "G3", "A3"]),
        ("A1", ["A2", "C3", "E3", "G3"]),
    ]
    pads = [make_pad([NOTE_FREQ[x] for x in notes], dur=BAR + 0.25) for _, notes in chords]
    basses = {nm: make_bass(NOTE_FREQ[nm], dur=BEAT * 1.4) for nm, _ in chords}
    plucks = {nm: make_pluck(NOTE_FREQ[nm], dur=0.55, warmth=0.85) for _, notes in chords for nm in notes}
    kick = make_kick(soft=True)
    shaker = make_shaker(seed=11)

    for bar in range(14):
        t_bar = bar * BAR
        if t_bar >= 28.8:
            break
        ci = bar % len(chords)
        root_nm, notes = chords[ci]
        bar_gain = 1.0 if bar < 12 else 0.45
        mix_into(L, R, pads[ci], t_bar, vol=0.22 * bar_gain, pan=0.0)
        mix_into(L, R, basses[root_nm], t_bar, vol=0.40 * bar_gain, pan=0.0)
        if bar < 12:
            mix_into(L, R, basses[root_nm], t_bar + 2.5 * BEAT, vol=0.28 * bar_gain, pan=0.0)
            for b in (0.0, 2.0):
                mix_into(L, R, kick, t_bar + b * BEAT, vol=0.34 * bar_gain, pan=0.0)
            for b in (0.5, 1.0, 1.5, 2.5, 3.0, 3.5):
                v = 0.14 if b in (1.0, 3.0) else 0.08
                mix_into(L, R, shaker, t_bar + b * BEAT, vol=v * bar_gain, pan=0.15 if b % 1 == 0 else -0.15)
        if 4 <= bar <= 11:
            pattern = [0, 2, 1, 3, 2, 1]
            times = [0.0, 0.75, 1.5, 2.0, 2.75, 3.5]
            for step, bt in zip(pattern, times):
                mix_into(L, R, plucks[notes[step]], t_bar + bt * BEAT, vol=0.18 * bar_gain, pan=-0.22 if step % 2 == 0 else 0.22)

    # Clean fade-out between 28.4s and 30.9s right before the dawn transition
    f0, f1 = int(28.4 * SR), int(30.95 * SR)
    for i in range(f0, min(n, f1)):
        k = 1.0 - (i - f0) / (f1 - f0)
        L[i] *= k * k
        R[i] *= k * k
    for i in range(f1, n):
        L[i] = 0.0
        R[i] = 0.0

    write_wav(os.path.join(AUDIO_DIR, "dark_pulse.wav"), L, R, peak_target=0.78)


def build_bright_mission():
    """Act 3 to Act 7 (31.0s to 85.0s -> 54.0s local): uplifting warm D major groove.

    Dips briefly at local 28.5s..37.1s (global 59.5s..68.1s) for the -70% crash test,
    builds cleanly through the manifesto and honey badger slides (local 37.2s..47.7s),
    then resolves warmly on the BB end card before a 2.5s fade.
    """
    dur = 54.2
    n = int(dur * SR)
    L = array.array("f", [0.0]) * n
    R = array.array("f", [0.0]) * n

    chords = [
        ("D2", ["D3", "F#3", "A3", "E4", "F#4"]),
        ("G2", ["G3", "B3", "D4", "F#4", "A4"]),
        ("B1", ["B2", "D3", "F#3", "A3", "D4"]),
        ("A1", ["A2", "C#3", "E3", "A3", "E4"]),
    ]
    pads = [make_pad([NOTE_FREQ[x] for x in notes[:4]], dur=BAR + 0.35) for _, notes in chords]
    basses = {nm: make_bass(NOTE_FREQ[nm], dur=BEAT * 1.6) for nm, _ in chords}
    plucks = {nm: make_pluck(NOTE_FREQ[nm], dur=0.82, warmth=1.25) for _, notes in chords for nm in notes}
    tension_pad = make_pad([NOTE_FREQ["B2"], NOTE_FREQ["D3"], NOTE_FREQ["F#3"]], dur=6.2)
    tension_bass = make_bass(NOTE_FREQ["B1"], dur=2.8)
    final_pad = make_pad([NOTE_FREQ["D3"], NOTE_FREQ["F#3"], NOTE_FREQ["A3"], NOTE_FREQ["D4"], NOTE_FREQ["E4"]], dur=5.8)

    kick = make_kick(soft=False)
    shaker = make_shaker(seed=23)
    snap = make_snap(seed=31)

    for bar in range(25):
        t_bar = bar * BAR
        if t_bar >= 52.0:
            break
        ci = bar % len(chords)
        root_nm, notes = chords[ci]

        # Crash test dip: bars 13, 14, 15, 16 -> local 28.4s..37.1s (global 59.4s..68.1s)
        if 13 <= bar <= 16:
            if bar == 13:
                mix_into(L, R, tension_pad, t_bar + 0.2, vol=0.26, pan=0.0)
                mix_into(L, R, tension_bass, t_bar + 0.2, vol=0.35, pan=0.0)
            if bar == 16:
                mix_into(L, R, plucks[notes[0]], t_bar + 2.0 * BEAT, vol=0.22, pan=-0.18)
                mix_into(L, R, plucks[notes[2]], t_bar + 2.5 * BEAT, vol=0.25, pan=0.18)
                mix_into(L, R, plucks[notes[4]], t_bar + 3.0 * BEAT, vol=0.28, pan=-0.12)
            continue

        # End resolve bars (bar 22..24 -> local 48.0s..54.0s -> global 79.0s..85.0s)
        if bar >= 22:
            if bar == 22:
                mix_into(L, R, final_pad, t_bar - 0.3, vol=0.38, pan=0.0)
                mix_into(L, R, basses["D2"], t_bar - 0.3, vol=0.40, pan=0.0)
                for k, idx in enumerate([0, 1, 2, 3, 4]):
                    mix_into(L, R, plucks[chords[0][1][idx]], t_bar - 0.2 + k * 0.22, vol=0.25, pan=(k - 2) * 0.14)
            continue

        energy = 0.82 if bar < 6 else (1.0 if bar < 13 else 1.08)
        mix_into(L, R, pads[ci], t_bar, vol=0.24 * energy, pan=0.0)
        mix_into(L, R, basses[root_nm], t_bar, vol=0.36 * energy, pan=0.0)
        mix_into(L, R, basses[root_nm], t_bar + 2.0 * BEAT, vol=0.30 * energy, pan=0.0)

        for b in (0.0, 2.0):
            mix_into(L, R, kick, t_bar + b * BEAT, vol=0.34 * energy, pan=0.0)
        if bar >= 2:
            for b in (1.0, 3.0):
                mix_into(L, R, snap, t_bar + b * BEAT, vol=0.20 * energy, pan=0.08 if b == 1.0 else -0.08)
        for step in range(8):
            bt = step * 0.5
            v = 0.11 if step % 2 == 1 else 0.06
            mix_into(L, R, shaker, t_bar + bt * BEAT, vol=v * energy, pan=-0.22 if step % 2 == 0 else 0.22)

        arp = [(0.0, 0), (0.5, 2), (1.0, 3), (1.5, 2), (2.0, 4), (2.5, 3), (3.0, 2), (3.5, 1)]
        for bt, ni in arp:
            pan = -0.28 + 0.14 * ni
            mix_into(L, R, plucks[notes[ni]], t_bar + bt * BEAT, vol=0.22 * energy, pan=pan)

    # Smooth fade-out over final 2.5s (51.5s to 54.0s)
    f0, f1 = int(51.5 * SR), int(54.0 * SR)
    for i in range(f0, min(n, f1)):
        k = 1.0 - (i - f0) / (f1 - f0)
        L[i] *= k * k
        R[i] *= k * k
    for i in range(f1, n):
        L[i] = 0.0
        R[i] = 0.0

    write_wav(os.path.join(AUDIO_DIR, "bright_mission.wav"), L, R, peak_target=0.82)


# ---------------------------------------------------------------- sound effects
def build_sfx():
    # 1. pop.wav (peak ~0.03s, dur 0.25s)
    n = int(0.25 * SR)
    s = array.array("f", [0.0]) * n
    ph = 0.0
    for i in range(n):
        t = i / SR
        f = 520.0 * math.exp(-t * 22.0) + 190.0
        ph += 2.0 * math.pi * f / SR
        env = min(1.0, t / 0.008) * math.exp(-t * 24.0)
        s[i] = math.sin(ph) * env
    write_wav(os.path.join(SFX_DIR, "pop.wav"), s, peak_target=0.72)

    # 2. whoosh.wav (peak ~0.16s, dur 0.45s)
    rng = random.Random(42)
    n = int(0.45 * SR)
    s = array.array("f", [0.0]) * n
    lp = 0.0
    lp2 = 0.0
    for i in range(n):
        t = i / SR
        u = t / 0.45
        env = math.sin(math.pi * u) ** 2
        x = rng.uniform(-1.0, 1.0)
        alpha = 0.04 + 0.16 * env
        lp += alpha * (x - lp)
        lp2 += 0.12 * (lp - lp2)
        s[i] = (lp - 0.5 * lp2) * env
    write_wav(os.path.join(SFX_DIR, "whoosh.wav"), s, peak_target=0.65)

    # 3. thud.wav (peak ~0.035s, dur 0.38s)
    n = int(0.38 * SR)
    s = array.array("f", [0.0]) * n
    ph = 0.0
    rng = random.Random(99)
    for i in range(n):
        t = i / SR
        f = 140.0 * math.exp(-t * 18.0) + 46.0
        ph += 2.0 * math.pi * f / SR
        env = min(1.0, t / 0.006) * math.exp(-t * 11.5)
        grit = rng.uniform(-1.0, 1.0) * math.exp(-t * 48.0) * 0.22
        s[i] = (math.sin(ph) + grit) * env
    write_wav(os.path.join(SFX_DIR, "thud.wav"), s, peak_target=0.82)

    # 4. chalk.wav (rhythmic light scribble bursts, peak ~0.06s, dur 0.48s)
    rng = random.Random(77)
    n = int(0.48 * SR)
    s = array.array("f", [0.0]) * n
    prev = 0.0
    for i in range(n):
        t = i / SR
        x = rng.uniform(-1.0, 1.0)
        hp = x - 0.78 * prev
        prev = x
        pulse = max(0.0, math.sin(2.0 * math.pi * 11.0 * t)) ** 2
        env = math.sin(math.pi * t / 0.48) * (0.25 + 0.75 * pulse)
        s[i] = hp * env * 0.6
    write_wav(os.path.join(SFX_DIR, "chalk.wav"), s, peak_target=0.58)

    # 5. dawn.wav (warm harmonic bloom for dark->light turn, peak ~0.28s, dur 1.35s)
    n = int(1.35 * SR)
    L = array.array("f", [0.0]) * n
    R = array.array("f", [0.0]) * n
    chord = [NOTE_FREQ["D4"], NOTE_FREQ["F#4"], NOTE_FREQ["A4"], NOTE_FREQ["D5"], NOTE_FREQ["E5"]]
    for idx, f in enumerate(chord):
        tone = make_pluck(f, dur=1.25, warmth=2.1)
        mix_into(L, R, tone, idx * 0.045, vol=0.32, pan=(idx - 2) * 0.22)
    write_wav(os.path.join(SFX_DIR, "dawn.wav"), L, R, peak_target=0.80)

    # 6. shock.wav (deep -70% / quantum scare impact, peak ~0.04s, dur 1.1s)
    n = int(1.1 * SR)
    s = array.array("f", [0.0]) * n
    ph = 0.0
    for i in range(n):
        t = i / SR
        f = 110.0 * math.exp(-t * 9.0) + 38.0
        ph += 2.0 * math.pi * f / SR
        sub = math.sin(ph) * math.exp(-t * 3.8)
        ping = math.sin(2.0 * math.pi * 293.66 * t) * math.exp(-t * 9.5) * 0.25
        att = min(1.0, t / 0.008)
        s[i] = (sub + ping) * att
    write_wav(os.path.join(SFX_DIR, "shock.wav"), s, peak_target=0.86)

    # 7. slash.wav (sharp crisp strike-through, peak ~0.04s, dur 0.28s)
    rng = random.Random(123)
    n = int(0.28 * SR)
    s = array.array("f", [0.0]) * n
    prev = 0.0
    for i in range(n):
        t = i / SR
        x = rng.uniform(-1.0, 1.0)
        hp = x - 0.88 * prev
        prev = x
        swoop = math.sin(2.0 * math.pi * (950.0 - 600.0 * (t / 0.28)) * t)
        env = min(1.0, t / 0.01) * math.exp(-t * 16.0)
        s[i] = (0.65 * hp + 0.45 * swoop) * env
    write_wav(os.path.join(SFX_DIR, "slash.wav"), s, peak_target=0.72)

    # 8. chime.wav (warm major-fifth resolve, peak ~0.04s, dur 1.1s)
    n = int(1.1 * SR)
    L = array.array("f", [0.0]) * n
    R = array.array("f", [0.0]) * n
    mix_into(L, R, make_pluck(NOTE_FREQ["D5"], dur=1.0, warmth=2.2), 0.0, vol=0.45, pan=-0.15)
    mix_into(L, R, make_pluck(NOTE_FREQ["A5"], dur=1.0, warmth=2.0), 0.055, vol=0.38, pan=0.18)
    mix_into(L, R, make_pluck(NOTE_FREQ["F#5"], dur=0.95, warmth=1.9), 0.11, vol=0.30, pan=0.0)
    write_wav(os.path.join(SFX_DIR, "chime.wav"), L, R, peak_target=0.78)

    # 9. thruster.wav (crisp cold-gas rocket burst + air hiss sweep for flying car jump, peak ~0.09s, dur 1.35s)
    rng = random.Random(2026)
    n = int(1.35 * SR)
    L = array.array("f", [0.0]) * n
    R = array.array("f", [0.0]) * n
    lp = 0.0
    ph = 0.0
    for i in range(n):
        t = i / SR
        u = t / 1.35
        x = rng.uniform(-1.0, 1.0)
        lp += (0.18 + 0.22 * math.exp(-t * 2.5)) * (x - lp)
        hiss = (x - 0.65 * lp)
        # Pitch-rising whoosh + deep cold-gas punch
        f = 75.0 + 55.0 * math.sin(math.pi * u)
        ph += 2.0 * math.pi * f / SR
        punch = math.sin(ph) * math.exp(-t * 3.0) * 0.45
        env = min(1.0, t / 0.06) * math.exp(-t * 1.9) * (1.0 - max(0.0, (u - 0.8) / 0.2))
        val = (0.75 * hiss + punch) * max(0.0, env)
        # Pan smoothly from left (-0.6) to right (+0.6) as the car leaps across!
        pan = -0.55 + 1.1 * u
        L[i] = val * math.cos((pan + 1.0) * math.pi / 4.0)
        R[i] = val * math.sin((pan + 1.0) * math.pi / 4.0)
    write_wav(os.path.join(SFX_DIR, "thruster.wav"), L, R, peak_target=0.78)


def main():
    build_dark_pulse()
    build_bright_mission()
    build_sfx()
    print("Generated 85s audio beds and 9 SFX in assets/audio and assets/sfx.")


if __name__ == "__main__":
    main()
