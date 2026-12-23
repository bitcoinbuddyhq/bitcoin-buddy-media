"""The music: 42 bars at 112 beats a minute, 90 seconds, written to the picture."""

from snd import *

M, W, D = Bus(), Bus(), Bus()  # melodic parts, their reverb send, drums
R = rnd(3)


def play(x, t, g=0.3, pan=0.0, send=0.22, loose=0.004, bus=None):
    t = t + R.uniform(-loose, loose)
    g = g * R.uniform(0.93, 1.05)
    (bus or M).add(x, t, g, pan)
    W.add(x, t, g * send, pan)


CH = {
    "C": ("C2", "G3 C4 E4 G4"),
    "C69": ("C2", "E3 A3 D4 G4"),
    "C/E": ("E2", "G3 C4 D4 G4"),
    "Am7": ("A1", "G3 C4 E4 A4"),
    "Dm7": ("D2", "F3 A3 C4 F4"),
    "G7": ("G1", "F3 B3 D4 G4"),
    "G": ("G1", "G3 B3 D4 G4"),
    "F": ("F2", "A3 C4 F4 A4"),
    "Fmaj7": ("F2", "A3 C4 E4 A4"),
    "A7": ("A1", "G3 C#4 E4 A4"),
    "D7": ("D2", "F#3 A3 C4 F#4"),
    "Cm": ("C2", "G3 C4 Eb4 G4"),
    "Ab": ("Ab1", "Ab3 C4 Eb4 Ab4"),
    "Fm": ("F2", "Ab3 C4 F4 Ab4"),
    "Bdim": ("G1", "B3 D4 F4 Ab4"),
    "Gsus": ("G1", "G3 C4 D4 G4"),
}
root = lambda c: nn(CH[c][0])
tones = lambda c: [nn(q) for q in CH[c][1].split()]


def chord(fn, c, t, g, d=None, up=0, send=0.25, strum=0.0, wide=0.5):
    v = tones(c)
    for i, m in enumerate(v):
        play(fn(m + up, d) if d else fn(m + up), t + i * strum, g, (i / (len(v) - 1) - 0.5) * 2 * wide, send)


def line(fn, notes, g, pan=0.0, send=0.25, d=None, up=0):
    for t, m in notes:
        play(fn(nn(m) + up, d) if d else fn(nn(m) + up), t, g, pan, send)


def pad(kind, c, t, d, g, a=0.35, r=0.5, up=0, send=0.35, low=True):
    for m in tones(c) + ([root(c) + 12] if low else []):
        x = ens(kind, m + up, d, a, r)
        M.add(x, t, g)
        W.add(x, t, g * send)


def drum(x, t, g, pan=0.0, send=0.08):
    t = t + R.uniform(-0.002, 0.002)
    g = g * R.uniform(0.92, 1.06)
    D.add(x, t, g, pan)
    W.add(x, t, g * send, pan)


def groove(bar, a=1.0, z=4.99, kicks=(1, 2.5, 3), snaps=(2, 4), sh=0.10, g=1.0):
    for q in kicks:
        if a <= q <= z:
            drum(kick(), at(bar, q), 0.50 * g)
    for q in snaps:
        if a <= q <= z:
            drum(snap(int(q)), at(bar, q), 0.34 * g, 0.12, 0.25)
    for i in range(8):
        q = 1 + i * 0.5
        if a <= q <= z:
            drum(shaker(i % 3), at(bar, q) + (0.012 if i % 2 else 0), sh * (1.25 if i % 2 else 0.8) * g, -0.35)


TUNE = [
    ("C69", [(1, "G4"), (1.5, "C5"), (2, "E5"), (2.75, "D5"), (3.5, "C5"), (4, "E5"), (4.5, "G5")]),
    ("Am7", [(1, "A4"), (1.5, "C5"), (2, "E5"), (2.75, "G5"), (3.5, "E5"), (4, "D5"), (4.5, "C5")]),
]


def tune(b, k):  # the two bars the whole piece grows from
    c, mel = TUNE[k]
    line(kalimba, [(at(b, q), m) for q, m in mel], 0.26, 0.25, 0.35)
    groove(b, g=0.75, sh=0.09)
    for q in (1.5, 2.5, 3.5, 4.5):
        chord(pizz, c, at(b, q), 0.13, send=0.2)
    line(
        bass,
        [
            (at(b, q), root(c) + (12 if k else 0) + n)
            for q, n in [(1, 0), (2.5, 3 if k else 7), (3, 0), (4.5, -2 if k else 7)]
        ],
        0.42,
        0,
        0.05,
    )


def question(b):  # the chords under "should I get some bitcoin?"
    chord(epiano, "Dm7", at(b), 0.13, 2.0, strum=0.018)
    play(bass(nn("D2"), 1.2), at(b), 0.42, 0, 0.05)
    chord(pizz, "G7", at(b, 3.5), 0.16)
    play(bass(nn("G1")), at(b, 3.5), 0.42, 0, 0.05)


# ---- 1. somebody asks (bars 1-4) ----
tune(1, 0)
tune(2, 1)
question(3)
line(glock, [(5.65 + i * 0.055, m) for i, m in enumerate("G5 C6 E6 G6 C7".split())], 0.15, 0.1, 0.5)
groove(4, 1, 2.4, kicks=(1, 2), snaps=(2,), g=0.75)
chord(pizz, "C", at(4), 0.17)
chord(pizz, "C", at(4, 1.5), 0.12)
chord(pizz, "C", at(4, 2), 0.12)
play(bass(nn("C2")), at(4), 0.45, 0, 0.05)
for i, m in enumerate("G3 B3 D4 F4 Ab4 B4".split()):
    x = ens("saw", nn(m), 1.56 - i * 0.13, 1.2 - i * 0.1, 0.03, 14, 5, 22)
    M.add(x, 6.98 + i * 0.13, 0.17)
    W.add(x, 6.98 + i * 0.13, 0.06)  # the long breath in
D.add(swell(1.5, 3), 7.04, 0.32)
for i in range(16):
    D.add(timpani(nn("G2"), 0.5), 7.35 + 1.12 * (i / 16) ** 0.86, 0.05 + 0.20 * (i / 16) ** 2, 0.2)


# ---- 2. the sermon (bars 5-9): far too grand for a coffee ----
def org(ms, t, d, g=0.13):
    for i, m in enumerate(ms if isinstance(ms, list) else ms.split()):
        x = organ(nn(m), d)
        M.add(x, t, g, (i % 3 - 1) * 0.3)
        W.add(x, t, g * 0.55)


def boom(m, t, g=0.5):
    x = timpani(nn(m))
    D.add(x, t, g, 0.15)
    W.add(x, t, g * 0.3)


for o in ("4", "5"):  # a wink at the famous organ toccata (Bach, about 1705)
    for m, t, d in [
        ("G", 8.571, 0.10),
        ("F", 8.665, 0.10),
        ("G", 8.760, 0.86),
        ("F", 9.64, 0.13),
        ("Eb", 9.77, 0.13),
        ("D", 9.90, 0.13),
        ("C", 10.03, 0.13),
        ("B" if o == "5" else "B", 10.16, 0.22),
        ("C", 10.39, 0.30),
    ]:
        mm = (m + str(int(o) - 1)) if m == "B" else m + o
        org(mm, t, d + 0.03, 0.14)
org("C2 C3 G3 C4 Eb4", 8.571, 1.02, 0.10)
boom("C2", 8.571, 0.55)
D.add(cymbal(2.0, 5), 8.571, 0.20)
org("Ab1 Ab2 Ab3 C4 Eb4 Ab4 C5", CUE["rome"], 0.98, 0.095)
boom("Ab1", CUE["rome"], 0.5)
D.add(cymbal(1.6, 6), CUE["rome"], 0.16)
org("F1 F2 F3 Ab3 C4 F4 C5", CUE["au"], 0.98, 0.095)
boom("F2", CUE["au"], 0.42)
for i, ms in enumerate(["G1 G2 G3 B3 D4 G4", "Ab1 Ab2 Ab3 C4 Eb4 Ab4", "B1 B2 B3 D4 F4 Ab4 B4"]):
    t = CUE["books"][i]
    org(ms, t, 0.26 if i < 2 else 1.10, 0.095)
    boom(["G1", "Ab1", "B1"][i], t, 0.5)
for c in "C4 Eb4 G4".split():
    x = ens("ah", nn(c), 2.0, 0.15, 0.5)
    M.add(x, 8.62, 0.14)
    W.add(x, 8.62, 0.09)
for c in "C4 Eb4 Ab4".split():
    x = ens("ah", nn(c), 1.9, 0.06, 0.5)
    M.add(x, CUE["rome"], 0.17)
    W.add(x, CUE["rome"], 0.10)
for q in range(4):  # a hundred hours, at speed: up a step every beat
    for i in range(4):
        m = [[60, 63, 67, 72], [62, 65, 68, 74], [63, 67, 70, 75], [64, 67, 70, 73]][q][i]
        t = at(8, 1 + q + i * 0.25)
        play(guitar(m + 12, 0.5), t, 0.20, -0.3, 0.2)
        play(pizz(m), t, 0.17, 0.3, 0.2)
    org([[36, 48, 55], [38, 50, 56], [39, 51, 58], [40, 52, 58]][q], at(8, 1 + q), 0.50, 0.10)
    boom(36 + [0, 2, 3, 4][q], at(8, 1 + q), 0.30 + 0.08 * q)
for i in range(4):
    play(guitar(72 + [0, 3, 7, 12][i], 0.4), at(7, 4.02 + i * 0.25), 0.15, -0.3, 0.2)
org("F1 F2 B3 D4 F4 Ab4 B4", at(9), 0.30, 0.15)
boom("F2", at(9), 0.5)
D.add(cymbal(1.3, 7), at(9), 0.18)
for m in ("F3", "B3", "D4", "Ab4"):
    x = brass(nn(m), 0.95, 0.03, 14, -900.0)
    play(x, at(9, 1.62), 0.10, 0, 0.25, 0)  # and all the air goes out
for t, m in [
    (18.42, "C4"),
    (18.80, "Eb4"),
    (19.72, "G4"),
    (20.08, "F#4"),
    (20.44, "F4"),
    (20.80, "Eb4"),
    (21.16, "C4"),
]:
    play(pizz(nn(m)), t, 0.22, clip := min(0.8, (t - 18) * 0.27), 0.25, 0)
    play(pizz(nn(m) - 12), t, 0.16, clip, 0.2, 0)

# ---- 3. the big exchange (bars 11-14): cold, mechanical ----
for m, g in [("C1", 0.5), ("C2", 0.42), ("G2", 0.20)]:
    x = ens("soft", nn(m), 7.4, 1.4, 0.10, 12, 5, 6)
    M.add(x, 20.92, g * 0.55)
    W.add(x, 20.92, g * 0.1)
for m, t, d in [("F#3", 24.0, 4.30), ("Db4", 25.7, 2.6)]:
    x = ens("saw", nn(m), d, 1.6, 0.06, 16, 6, 18)
    M.add(x, t, 0.075)
    W.add(x, t, 0.05)
for i in range(26):
    t = at(11, 1 + i * 0.5)
    if t < 28.28:
        x = osc("soft", float(hz([36, 36, 36, 36, 36, 36, 37, 37][i % 8] - (4 if 16 <= i < 24 else 0))), 0.19) * env(
            0.19, 0.004, 0.12
        )
        M.add(x, t, 0.16 + 0.05 * (i % 2 == 0))
        drum(hat(i % 3), t, 0.10 if i % 2 else 0.16, 0.4)
        drum(block(96 if i % 4 else 91), t, 0.035, -0.4)
for i in range(48):
    t = at(12, 1 + i * 0.25)
    if t < 28.26:
        play(
            marimba([60, 63, 66, 63, 61, 64, 67, 64][(i // 1) % 8] + (0 if i < 24 else 1)),
            t,
            0.055 + 0.0016 * i,
            -0.25 if i % 2 else 0.25,
            0.3,
            0,
        )
for m, t, d, g in [
    ("C2", 21.95, 1.15, 0.30),
    ("G2", 21.95, 1.15, 0.18),
    ("Db2", 23.0, 0.80, 0.34),
    ("Ab2", 23.0, 0.80, 0.2),
    ("G1", 25.71, 0.60, 0.22),
    ("C2", 28.30, 0.5, 0.22),
]:
    play(brass(nn(m), d, 0.10), t, g, 0, 0.35, 0)
D.add(swell(0.62, 9), 28.30, 0.26)

# ---- 4. person to person (bars 14.5-18): it opens up ----
pad("saw", "Fmaj7", at(14, 3), 2 * BAR * 0.77, 0.13, 0.10, 0.5)
chord(epiano, "Fmaj7", at(14, 3), 0.13, 2.6, strum=0.02)
play(bass(nn("F2"), 1.8), at(14, 3), 0.48, 0, 0.05)
line(glock, [(at(14, 3), "C6"), (at(14, 3) + 0.09, "E6"), (at(14, 3) + 0.18, "A6")], 0.16, 0.1, 0.5)
for b, a, z, c in [(15, 1, 5, "Fmaj7"), (16, 1, 3, "G"), (16, 3, 5, "Am7"), (17, 1, 2.9, "G7")]:
    v = tones(c)
    arp = [v[0] + 12, v[1] + 12, v[2] + 12, v[3] + 12, v[2] + 12, v[1] + 24, v[3] + 12, v[2] + 12]
    q = a
    i = 0
    while q < z:
        play(kalimba(arp[i % 8]), at(b, q), 0.19 + 0.03 * (i % 2 == 0) + 0.02 * (b - 15), 0.35 * (-1) ** i, 0.35)
        q += 0.5 if b == 15 else 0.25
        i += 1
    play(bass(root(c) + (12 if c in ("Am7", "G", "G7") else 0), 1.0), at(b, a), 0.46, 0, 0.05)
    play(bass(root(c) + 7 + (0 if c not in ("Am7", "G") else 0), 0.5), at(b, min(a + 1.5, z - 0.5)), 0.36, 0, 0.05)
    pad("saw", c, at(b, a), (z - a) * B + 0.25, 0.12 + 0.035 * (b - 15), 0.18, 0.28)
groove(15, kicks=(1, 3), snaps=(), sh=0.08, g=0.8)
groove(16, kicks=(1, 2.5, 3), snaps=(2, 4), sh=0.11, g=0.95)
groove(17, 1, 2.9, kicks=(1, 2.5), snaps=(2,), g=1.0)
for t, up, g in [(35.29, 0, 1), (35.60, 5, 1.05)]:  # two things
    chord(pizz, "C" if not up else "F", t, 0.24 * g)
    chord(marimba, "C" if not up else "F", t, 0.14 * g, up=12)
    drum(kick(), t, 0.60)
    drum(clap(), t, 0.26, 0, 0.25)
    play(bass(nn("C2") + up, 0.35), t, 0.5, 0, 0.05)

# ---- 5. the bot (bars 18-25) ----
line(bass, [(at(18, 1.25), "C2"), (at(18, 3.5), "G1"), (at(18, 4), "A1"), (at(18, 4.5), "B1")], 0.46, 0, 0.05, 0.35)
line(beep, [(36.98, "C5"), (37.08, "G5")], 0.20, 0.1, 0.3)
seq = [
    (19, 1, "C"),
    (19, 2, "C"),
    (19, 3, "G7"),
    (19, 4, "G7"),
    (20, 1, "C"),
    (20, 2, "D7"),
    (20, 3, "G7"),
]  # the juggling: a little circus, everything by hand
for i, (b, q, c) in enumerate(seq):
    t = at(b, q)
    play(
        brass(
            root(c)
            + (12 if root(c) < 33 else 0)
            + (7 if i % 2 and c != "D7" else 0)
            - (12 if i % 2 and c == "C" else 0),
            0.20,
            0.015,
            0,
        ),
        t,
        0.40,
        -0.1,
        0.1,
    )
    if t + B / 2 < 41.84:
        for m in tones(c):
            play(accordion(m + 12, 0.13), t + B / 2, 0.075 + 0.004 * i, 0.3, 0.15)
    drum(kick(), t, 0.34)
    drum(brush(i % 3), t + B / 2, 0.26, 0.1)
line(
    accordion,
    [
        (at(19, q), m)
        for q, m in [(1, "E5"), (1.5, "G5"), (2, "E5"), (2.5, "C5"), (3, "D5"), (3.5, "F5"), (4, "D5"), (4.5, "B4")]
    ]
    + [(at(20, q), m) for q, m in [(1, "C5"), (1.5, "E5"), (2, "F#5"), (2.5, "A5"), (3, "B5")]],
    0.10,
    -0.25,
    0.2,
    0.19,
)
x = osc("reed", float(hz(83)), 0.55, 0, 0, 30, 9, lambda q: -2600 * (q / 0.55) ** 1.6) * env(0.55, 0.01, 0.2)
play(x, 41.88, 0.055, 0, 0.3, 0)  # it all comes down
RIFF = {"C": [36, 36, 43, 45], "Am7": [33, 33, 40, 43], "Dm7": [38, 38, 45, 43], "G7": [31, 31, 38, 41]}
for b, c in [(21, "C"), (22, "Am7"), (23, "Dm7"), (24, "G7")]:
    end = 4.35 if b == 24 else 4.99
    groove(b, 1, end, kicks=(1, 2.5, 3, 4.5) if b % 2 else (1, 2.5, 3), sh=0.10)
    for q, m in zip((1, 2.5, 3, 4.5), RIFF[c]):
        if q <= end:
            play(bass(m, 0.42), at(b, q), 0.50, 0, 0.04)
            play(osc("square", float(hz(m + 12)), 0.13) * env(0.13, 0.003, 0.06), at(b, q), 0.055, 0, 0.05)
    v = tones(c)
    pat = [v[0] + 12, v[2] + 12, v[3] + 12, v[1] + 24, v[3] + 12, v[2] + 12, v[1] + 12, v[2] + 12]
    for i in range(16):
        q = 1 + i * 0.25
        if q <= end and i % 8 not in (3, 6):
            play(beep(pat[i % 8], 0.12), at(b, q), 0.078 if i % 4 else 0.10, 0.45 * (-1) ** i, 0.22, 0.001)
    for q in (2, 3.5, 4):
        if q <= end:
            chord(pizz, c, at(b, q), 0.11)
    chord(epiano, c, at(b), 0.065, 1.9)
for m in ("C2", "F#2", "B2"):
    play(brass(nn(m), 0.60, 0.02), CUE["tower"], 0.13, 0, 0.3, 0)
line(
    beep,
    [(CUE["bonk"] + 0.04 + i * 0.067, m) for i, m in enumerate("G4 B4 D5 F5 G5 B5 D6".split())],
    0.15,
    0.2,
    0.3,
    0.10,
)
t = at(25, 2.5)
groove(25, 2.5, 4.6, kicks=(2.5, 4), snaps=(3,), g=0.95)
chord(pizz, "C", t, 0.24)
chord(kalimba, "C", t, 0.17, up=12, strum=0.02)
play(bass(36, 0.9), t, 0.52, 0, 0.05)
line(whistle, [], 0.1)
for q, m, d in [(3.0, "E5", 0.20), (3.375, "G5", 0.20), (3.75, "A5", 0.20), (4.125, "G5", 0.42)]:
    play(whistle(nn(m) + 12, d), at(25, q), 0.10, 0.1, 0.35, 0)


# ---- 6. the playbook (bars 26-30): warm, a guitar on the sofa ----
def pick(b, a, z, c, g=1.0):
    v = tones(c)
    r = root(c) + (12 if root(c) < 36 else 0)
    order = [r, v[1], v[3], v[2], r + (7 if c != "C/E" else 3), v[1], v[3], v[2]]
    q = a
    i = int(round((a - 1) * 2))
    while q < z - 0.01:
        play(guitar(order[i % 8]), at(b, q), (0.30 if i % 4 == 0 else 0.20) * g, 0.18 * (-1) ** i, 0.22, 0.006)
        q += 0.5
        i += 1


chord(guitar, "Fmaj7", CUE["land"], 0.20, 2.2, strum=0.022, send=0.3)
play(guitar(41, 2.2), CUE["land"], 0.34, 0, 0.15)
for b, a, z, c in [
    (26, 1.5, 5, "Fmaj7"),
    (27, 1, 5, "C/E"),
    (28, 1, 5, "Dm7"),
    (29, 1, 3, "G7"),
    (29, 3, 5, "C"),
    (30, 1, 3, "Am7"),
]:
    pick(b, a, z, c, 1.0 if b < 28 else 1.1)
    play(bass(root(c) + (12 if root(c) < 34 else 0), 1.3), at(b, max(1, a if a > 2 else 1)), 0.36, 0, 0.04)
    chord(epiano, c, at(b, a if a > 2 else 1), 0.055, 2.0)
    pad("soft", c, at(b, a if a > 2 else 1), (z - (a if a > 2 else 1)) * B + 0.3, 0.10, 0.4, 0.4, low=False)
groove(28, kicks=(1, 3), snaps=(2, 4), sh=0.08, g=0.65)
groove(29, kicks=(1, 2.5, 3, 4.5), snaps=(2,), sh=0.10, g=0.85)
groove(30, 1, 2.9, kicks=(1, 2.5), snaps=(), sh=0.10, g=0.85)
for q in (4, 5, 6):
    drum(clap(int(q)), at(29, q), 0.24, -0.1, 0.3)
for m in "C4 E4 G4 C5".split():
    x = ens("ah", nn(m), 2.1, 0.22, 0.8, 12)
    M.add(x, at(29, 3), 0.17)
    W.add(x, at(29, 3), 0.11)  # forty friends

line(glock, [(CUE["coins"][4][0] + i * 0.05, m) for i, m in enumerate("C6 E6 G6 C7".split())], 0.13, 0.1, 0.5)

# ---- 7. the headline (bars 30-33): three stabs, as in an old film, then everybody on tiptoe ----
P, X = CUE["paper"], CUE["scare"]
for i in range(14):  # the strings climb while the front page spins up
    t = 63.36 + i * (P - 63.36) / 14
    x = ens("saw", 56 + i, 0.11, 0.01, 0.05, 9, 5, 4)
    M.add(x, t, 0.05 + 0.007 * i)
    W.add(x, t, 0.02)
D.add(swell(0.9, 12), P - 0.9, 0.20)


def stab(t, up, low, d, g):
    for m in up.split():
        x = ens("saw", nn(m), d, 0.008, min(0.4, d / 2), 10, 6, 8)
        M.add(x, t, g)
        W.add(x, t, g * 0.5)
    for m in low.split():
        play(brass(nn(m), d, 0.02), t, g * 1.2, 0, 0.3, 0)
    boom(low.split()[0], t, g * 2.2)


stab(P, "G3 C4 Eb4 G4", "C2 C3", 0.36, 0.15)
stab(at(31, 2), "G3 C4 Eb4 G4", "C2 C3", 0.36, 0.13)
stab(X, "A3 C4 Eb4 Gb4", "Gb1 Gb2", 1.7, 0.22)
x = ens("soft", nn("C1"), 3.4, 0.02, 1.2, 6, 4, 0)
M.add(x, X, 0.40)
for i in range(11):
    play(pizz(nn(("C3", "G3", "Eb3", "Gb3")[i % 4])), at(31, 4 + i * 0.5), 0.17, -0.2 + 0.2 * (i % 3), 0.3)


def theremin(pts, g):  # one gliding voice, the sound of old science fiction
    t0, d = pts[0][0], pts[-1][0] - pts[0][0]
    t = T(d)
    m = np.interp(t + t0, [q[0] for q in pts], [nn(q[1]) for q in pts])
    p = TAU * np.cumsum(hz(m + 0.32 * np.sin(TAU * 6.2 * t) * np.clip(t / 0.4, 0, 1))) / SR
    play((np.sin(p) + 0.22 * np.sin(2 * p) + 0.05 * np.sin(3 * p)) * env(d, 0.25, 0.4), t0, g, 0.15, 0.7, 0)


GLIDE = (
    "65.85 Eb5 66.30 Eb5 66.45 D5 66.85 D5 67.00 Ab5 67.40 Ab5 67.55 G5 67.95 G5 68.10 Gb5 68.55 Gb5 69.05 C5".split()
)
theremin([(float(t), m) for t, m in zip(GLIDE[::2], GLIDE[1::2])], 0.075)

# ---- 8. nobody runs (bars 33-35): the guitar from the sofa, and then everyone ----
Y = CUE["warm"]
chord(guitar, "Fmaj7", Y, 0.19, 2.2, strum=0.022, send=0.3)
play(guitar(41, 2.2), Y, 0.28, 0, 0.15)
boom("F2", Y, 0.26)
for m in "F3 A3 C4 E4 A4".split():
    x = ens("ah", nn(m), 2.4, 0.9, 0.9, 12)
    M.add(x, Y, 0.13)
    W.add(x, Y, 0.09)
RUN = "F4 A4 C5 E5 F5 A5 C6 E6 F6 A6".split()  # up through the crowd with the coins
line(kalimba, [(Y + 0.24 + i * 0.07, m) for i, m in enumerate(RUN)], 0.20, 0.2, 0.4)
for b, a, z, c in [(33, 2.5, 5, "Fmaj7"), (34, 1, 3, "C/E"), (34, 3, 5, "Am7"), (35, 1, 2, "Dm7")]:
    pick(b, a, z, c, 1.1)
    play(bass(root(c) + (12 if root(c) < 34 else 0), 1.0), at(b, a), 0.40, 0, 0.04)
    chord(epiano, c, at(b, a), 0.06, 1.6, strum=0.02)
    pad("soft", c, at(b, a), (z - a) * B + 0.3, 0.10, 0.3, 0.4, low=False)
groove(34, kicks=(1, 2.5, 3), snaps=(2, 4), sh=0.10, g=0.95)
drum(kick(), at(35), 0.5)
drum(clap(2), at(35), 0.24, 0, 0.3)
for i in range(3):  # hold still for the camera: only a tick under each beep
    drum(hat(i % 2), at(35, 2 + i), 0.14, -0.2)
    chord(pizz, "G7", at(35, 2 + i), 0.10 + 0.02 * i)
pad("soft", "G7", at(35, 2), 3 * B, 0.13, 1.3, 0.04)
D.add(swell(1.2, 14), at(36) - 1.2, 0.26)

# ---- 9. the playbook, and the same question (bars 36-39): the first tune again ----
line(glock, [(at(36) + i * 0.05, m) for i, m in enumerate("C6 E6 G6 C7".split())], 0.16, 0.1, 0.5)
D.add(cymbal(2.0, 12), at(36), 0.15)
tune(36, 0)
tune(37, 1)
question(38)
A = CUE["asked"]
for i, m in enumerate("G3 B3 D4 F4 Ab4 B4".split()):  # the same long breath in as before the lecture...
    t = A - 0.06 + i * 0.05
    d = A + 0.50 - t
    x = ens("saw", nn(m), d, d * 0.9, 0.02, 14, 5, 22)
    M.add(x, t, 0.17)
    W.add(x, t, 0.05)
D.add(swell(0.55, 3) * env(0.55, 0.01, 0.03), A - 0.05, 0.09)
chord(guitar, "C/E", CUE["ans"], 0.20, 2.0, strum=0.025, send=0.3)  # ...and no lecture
play(guitar(40, 2.0), CUE["ans"], 0.30, 0, 0.15)
chord(epiano, "C/E", CUE["ans"], 0.06, 1.4)
pad("saw", "F", 83.05, 0.95, 0.13, 0.55, 0.25)
pad("saw", "G", 83.90, 0.78, 0.17, 0.25, 0.05)
line(kalimba, [(83.66 + i * 0.134, m) for i, m in enumerate("G4 B4 D5 G5 B5 D6 G6".split())], 0.20, 0.1, 0.4)
D.add(swell(1.2, 14), 83.46, 0.30)
for i in range(12):
    D.add(timpani(nn("G1"), 0.4), 83.75 + 0.85 * (i / 12) ** 0.9, 0.06 + 0.2 * (i / 12) ** 2, 0.15)

# ---- 10. the logo (bars 40-42): everyone plays ----
H = at(40, 3)
for m in "C3 G3 C4 E4 G4 C5".split():
    x = ens("saw", nn(m), 1.4, 0.02, 0.35, 10, 6, 8)
    M.add(x, H, 0.16)
    W.add(x, H, 0.07)
for m in "C4 E4 G4 C5".split():
    x = ens("ah", nn(m), 1.4, 0.04, 0.4, 12)
    M.add(x, H, 0.15)
    W.add(x, H, 0.09)
play(brass(nn("C3"), 0.9, 0.03), H, 0.22, 0, 0.3, 0)
play(brass(nn("G3"), 0.9, 0.03), H, 0.16, 0, 0.3, 0)
boom("C2", H, 0.60)
D.add(cymbal(2.6, 20), H, 0.24)
drum(clap(3), H, 0.32, 0, 0.3)
line(glock, [(H, "C6"), (H + 0.067, "E6"), (H + 0.134, "G6"), (H + 0.20, "C7")], 0.20, 0.1, 0.5)
play(bass(36, 1.2), H, 0.55, 0, 0.05)
groove(40, 3, 4.99, kicks=(3, 4.5), snaps=(4,), g=0.95)
groove(41, kicks=(1, 2.5, 3, 4.5), snaps=(2, 4), g=0.95)
groove(42, 1, 2.9, kicks=(1, 2.5), snaps=(2,), g=0.95)
for b, a, z, c in [(40, 3, 5, "C"), (41, 1, 3, "F"), (41, 3, 5, "G"), (42, 1, 3, "C")]:
    for q in np.arange(a + 0.5, z, 1):
        chord(pizz, c, at(b, q), 0.15)
    v = tones(c)
    line(
        kalimba, [(at(b, a + i * 0.5), v[[0, 2, 3, 2][i % 4]] + 12) for i in range(int((z - a) * 2))], 0.19, 0.25, 0.35
    )
    r = root(c) + (12 if root(c) < 34 else 0)
    if b > 40:
        play(bass(r, 0.7), at(b, a), 0.48, 0, 0.05)
        pad("saw", c, at(b, a), (z - a) * B + 0.2, 0.08, 0.12, 0.3)
    play(bass(r + 7, 0.4), at(b, a + 1.5), 0.36, 0, 0.05)
for b, q, m, d in [
    (41, 1, "C6", 0.24),
    (41, 1.5, "A5", 0.24),
    (41, 2, "C6", 0.45),
    (41, 3, "B5", 0.24),
    (41, 3.5, "D6", 0.24),
    (41, 4, "B5", 0.45),
    (42, 1, "C6", 0.24),
    (42, 1.5, "D6", 0.24),
    (42, 2, "E6", 0.48),
]:
    play(whistle(nn(m), d), at(b, q), 0.055, 0.1, 0.35, 0)
E = at(42, 3)  # full stop
for t, c, up, g in [(E, "C", 0, 1.0), (E + B / 2, "C", 12, 0.75)]:
    chord(pizz, c, t, 0.28 * g, up=up)
    chord(marimba, c, t, 0.18 * g, up=up + 12)
    drum(kick(), t, 0.6 * g)
    play(bass(36, 0.5 if up else 0.3), t, 0.55 * g, 0, 0.05)
    drum(clap(1), t, 0.26 * g, 0, 0.3)
line(glock, [(E + B / 2, "C6"), (E + B / 2, "G6")], 0.15, 0.1, 0.55)

wet = reverb(W.b, room(1.5, 6000, 0.016))
drums = D.b
out = M.b + wet * 0.95 + drums
np.save("music.npy", out[:N].astype(np.float32))
L, s = lufs(out[:N])
print("music: loudness %.1f LUFS, peak %.2f, silence %.1f%%" % (L, np.abs(out).max(), 100 * (s < -55).mean()))
