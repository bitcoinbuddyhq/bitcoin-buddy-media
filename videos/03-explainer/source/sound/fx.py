"""Sound effects, each pinned to the moment the animation makes it happen."""

from snd import *

F, W = Bus(), Bus()
C = CUE
R = rnd(8)


def fx(x, t, g=0.3, pan=0.0, send=0.15):
    F.add(x, t, g, pan)
    W.add(x, t, g * send, pan)


def hop(t, m=55, g=0.20, pan=0.0):
    fx(blip(hz(m), hz(m + 7), 0.13, 0.7, 0.1), t - 0.30, g * 0.55, pan, 0.1)
    fx(thud(150, 0.16, 30, 0.5, 700, int(m)), t, g, pan, 0.1)


def land(t, g=0.4, f=62, pan=0.0, slap=0.35, sf=800, seed=2, d=0.5):
    fx(thud(f, d, 9, slap, sf, seed), t, g, pan, 0.22)


def pop(t, m=74, g=0.24, pan=0.0):
    fx(pop_(m), t, g, pan, 0.18)


def ding(t, m=84, g=0.20, pan=0.0):
    fx(glock(nn(m), 1.6), t, g, pan, 0.4)
    fx(metal(hz(nn(m)) * 2.02, 0.18, (1, 1.51, 2.3), 22, 4), t, g * 0.22, pan, 0.2)


def flick(t, d=0.5, g=0.12, pan=0.0, a=600, b=2600):
    fx(whoosh(d, lambda u: a * (b / a) ** np.sin(np.pi * u), 0.7, None, 3), t, g, pan, 0.15)


def ticks(ts, g, m=100, pan=0.0):
    for i, t in enumerate(ts):
        fx(block(m + (i % 2) * 2), t, g * R.uniform(0.8, 1.1), pan, 0.12)


def paper(t, d=0.28, g=0.16, pan=0.0, s=1):
    u = T(d) / d
    x = (
        noise(d, 200 + s, mul(bp(3300, 0.6), hp(900)))
        * (np.sin(np.pi * u) ** 0.8)
        * (0.55 + 0.45 * np.sign(np.sin(TAU * (26 + 9 * s % 5) * T(d))))
    )
    fx(norm(shape(x, lp(9000)), 0.6), t, g, pan, 0.12)


# 1. somebody asks
for i, t in enumerate((2.62, 3.02, 3.42, 3.80)):
    hop(t, 60 + i * 2, 0.20, 0.75 - i * 0.15)
pop(4.40, 72, 0.26, 0.4)
fx(whoosh(1.05, lambda u: 260 * 7**u, 0.8, lambda u: u**1.6, 5), 7.05, 0.13, -0.3)
for i in range(3):
    t = 5.65 + 0.42 * (i + 1)
    land(t, 0.16, 95, -0.3, 0.3, 700, 3, 0.25)
# 2. the sermon: the tape shoots out, and things begin to land
fx(whoosh(0.55, lambda u: 500 * 8**u, 0.9, lambda u: (1 - u) ** 0.7 * np.clip(u / 0.05, 0, 1), 6), 8.50, 0.30, -0.1)
ticks(8.52 + np.cumsum(np.linspace(0.024, 0.060, 34)), 0.05, 96, 0)
t = C["rome"]
land(t, 0.60, 44, 0.55, 0.35, 380, 7, 0.95)
fx(whoosh(0.8, lambda u: 900 * 0.25**u, 1.1, lambda u: (1 - u) ** 2, 8), t + 0.02, 0.22, 0.5, 0.3)
for i, p in enumerate((0.1, 0.4, 0.25)):
    t = C["au"] + i * 0.09
    land(t, 0.26, 70, p, 0.2, 700, 9 + i, 0.3)
    fx(metal([1180, 1320, 1490][i], 0.9, (1, 1.52, 2.42, 3.1, 4.6), 5.5, i), t, 0.11, p, 0.35)
for i, t in enumerate(C["books"]):
    g = 0.30 if i < 3 else 0.15 + 0.006 * i
    land(
        t,
        g,
        92 + 9 * (i % 4),
        [0.35, 0.3, 0.4][i] if i < 3 else [0.65, 0.05, 0.35][i % 3],
        0.75,
        640 + 60 * (i % 5),
        20 + i,
        0.30,
    )
for k in range(3):
    fx(
        whoosh(0.86, lambda u: 350 * 6 ** np.sin(np.pi * u), 0.9, None, 10 + k),
        14.72 + k * 0.84,
        0.085,
        [-0.6, 0.6, -0.6][k],
    )
ticks([14.85 + 2.5 * (i / 34) ** 0.82 for i in range(34)], 0.055, 103, -0.5)
for i, t in enumerate((18.42, 18.80, 19.72, 20.08, 20.44, 20.80, 21.16)):
    fx(thud(190, 0.10, 45, 0.4, 900, 60 + i), t, 0.10, min(0.85, 0.2 + i * 0.13), 0.1)
ts = 19.05 + 0.34 * (np.arange(26) / 26) ** 0.7
ticks(ts, 0.085, 98, 0)
fx(whoosh(0.36, lambda u: 700 * 5**u, 0.8, lambda u: u**1.4, 12), 19.04, 0.20, -0.1)
fx(thud(210, 0.16, 34, 0.9, 1700, 71), 19.39, 0.42, -0.3)
fx(metal(2300, 0.12, (1, 1.7, 2.6), 40, 3), 19.39, 0.09, -0.3)
for b in (19.98, 20.52):  # crickets
    for k in range(4):
        d = 0.034
        fx(np.sin(TAU * 4550 * T(d)) * env(d, 0.008, 0.012), b + k * 0.052, 0.030, 0.7, 0.5)
fx(
    whoosh(1.55, lambda u: 190 * 4 ** np.sin(np.pi * u), 1.0, lambda u: np.sin(np.pi * u) ** 1.2, 13),
    20.05,
    0.22,
    0.2,
    0.25,
)
# 3. the big exchange
servo = lambda d, a, b, s=1: norm(
    osc("square", 1.0 * a, d, 0, 0, 0, 5, lambda q: 1200 * np.log2(b / a) * (q / d)) * env(d, 0.02, 0.05)
    + 0.25 * noise(d, s, bp(2400, 1.5)) * env(d, 0.02, 0.05),
    0.5,
)
fx(servo(0.34, 95, 190, 2), 21.93, 0.13, 0.4, 0.3)
land(22.28, 0.34, 55, 0.4, 0.6, 1300, 30, 0.5)
fx(servo(0.26, 160, 120, 3), 22.74, 0.11, 0.4, 0.3)
fx(metal(310, 0.7, (1, 1.41, 2.2, 2.9), 7, 5), 23.0, 0.16, 0.4, 0.4)
fx(servo(0.16, 2200, 6400, 4), 24.72, 0.05, 0)
fx(noise(0.05, 31, hp(1500)) * env(0.05, 0.001, 0.04) * 0.35, 24.97, 0.55, 0, 0.2)
fx(noise(0.04, 32, bp(3400, 1)) * env(0.04, 0.001, 0.03) * 0.35, 25.05, 0.45, 0, 0.2)
fx(whoosh(0.30, lambda u: 1400 * 2.4**u, 0.6, None, 14), 25.43, 0.16, 0.3)
fx(beep(91, 0.09), 25.72, 0.16, 0.4)
fx(beep(91, 0.09), 25.84, 0.16, 0.4)
for i in range(5):
    t = 25.64 + i * 0.06
    pop(t, 62 + i * 2, 0.15, -0.7 + i * 0.3)
    fx(servo(0.20, 420 + 60 * i, 300 + 40 * i, 40 + i), t + 0.20 + 0.05 * i, 0.045, -0.7 + i * 0.3, 0.2)
ding(26.81, "E6", 0.16, -0.4)
fx(whoosh(0.42, lambda u: 380 * 7**u, 0.6, lambda u: u**1.2 * np.clip((1 - u) / 0.05, 0, 1), 15), 27.42, 0.17, 0.1)
fx(blip(330, 1500, 0.36, 1.3, 0.3), 27.45, 0.07, 0.2)
land(28.30, 0.62, 48, 0.45, 0.7, 520, 33, 0.9)
fx(metal(196, 1.4, (1, 1.36, 1.93, 2.71, 3.6, 5.1), 3.6, 9), 28.30, 0.19, 0.45, 0.5)
fx(metal(1850, 0.10, (1, 1.6), 50, 6), 28.40, 0.16, 0.5)
fx(whoosh(0.62, lambda u: 240 * 14**u, 0.9, lambda u: u**2.2 * np.clip((1 - u) / 0.04, 0, 1), 16), 28.33, 0.42, 0, 0.2)
# 4. person to person: every coin that lands plays a note of the chord
fx(whoosh(0.5, lambda u: 2600 * 0.3**u, 0.9, lambda u: (1 - u) ** 1.6, 17), 28.95, 0.20)
ding(29.95, "C6", 0.22, -0.3)
land(29.95, 0.12, 160, -0.3, 0.3, 900, 34, 0.2)
flick(30.31, 0.5, 0.11, 0)
ding(30.87, "A6", 0.22, 0.3)
for t, m, p in [
    (32.49, "G5", 0.5),
    (32.54, "B5", 0),
    (33.01, "D6", -0.6),
    (33.06, "E6", 0.7),
    (33.11, "G6", 0.35),
    (33.16, "B6", -0.1),
    (33.53, "C6", 0.9),
    (33.58, "E6", -0.8),
    (33.63, "A6", 0.4),
    (33.68, "C7", 0.1),
]:
    ding(t, m, 0.12, p)
for t, p in ((32.10, 0.2), (32.62, -0.2), (33.14, 0.5)):
    flick(t, 0.42, 0.07, p)
fx(blip(180, 420, 0.20, 0.6, 0.3), 35.28, 0.16, -0.3)
land(35.28, 0.34, 85, -0.3, 0.3, 900, 35, 0.4)
land(35.60, 0.40, 66, 0.3, 0.7, 620, 36, 0.5)
# 5. the bot
fx(blip(260, 760, 0.16, 0.6, 0.2), 36.78, 0.16, -0.3)
land(37.05, 0.26, 90, -0.3, 0.2, 800, 37, 0.35)
fx(whoosh(0.75, lambda u: 500 * 5**u, 0.8, lambda u: (1 - u) * np.clip(u / 0.1, 0, 1), 18), 37.05, 0.15, 0, 0.3)
for i, t in enumerate((37.85, 37.93, 38.02, 38.11)):
    fx(blip(230 + 50 * i, 560 + 110 * i, 0.17, 0.8, 0.12), t, 0.09, -0.6 + i * 0.4)
for t, m, p in ((39.15, 70, -0.5), (39.95, 74, 0.5), (40.86, 77, 0.55), (41.45, 72, -0.5)):
    pop(t, m, 0.22, p)
for i in range(9):
    flick(39.2 + i * 0.30, 0.26, 0.040, 0.5 * (-1) ** i, 700, 1900)
for i, (t, k) in enumerate([(42.20, 0), (42.27, 1), (42.33, 0), (42.41, 2), (42.48, 0), (42.56, 1)]):
    p = -0.5 + 0.2 * i
    land(t, 0.22, 120 + 20 * i, p, 0.8, 1200, 80 + i, 0.18)
    if k == 1:
        fx(metal(2350 + 210 * i, 0.5, (1, 1.5, 2.4), 8, i), t, 0.09, p, 0.3)
    if k == 2:
        fx(noise(0.12, 90, bp(2100, 1.2)) * env(0.12, 0.001, 0.1) * 0.4, t, 0.3, p)
fx(blip(150, 420, 0.34, 0.8, 0.1), 42.66, 0.15, 0)
fx(whoosh(0.42, lambda u: 400 * 4**u, 0.7, None, 19), 42.62, 0.15)
land(42.98, 0.18, 110, 0, 0.4, 1000, 39, 0.25)
for t, me in ((43.42, 1), (43.86, 0), (44.52, 1), (44.86, 0), (45.36, 1)):
    if me:
        pop(t, 81, 0.22, 0.25)
    else:
        fx(marimba(79), t, 0.20, -0.1, 0.25)
        fx(marimba(84), t + 0.075, 0.20, -0.1, 0.25)
fx(whoosh(0.40, lambda u: 1500 * 0.3**u, 0.7, None, 20), 45.38, 0.12)
land(45.68, 0.26, 130, 0.1, 0.8, 900, 41, 0.25)
for i, t in enumerate((46.47, 46.69, 46.91)):
    fx(noise(0.07, 100 + i, bp(3000, 1.1)) * env(0.07, 0.004, 0.05) * 0.3, t - 0.05, 0.34, 0.2)
    fx(marimba([76, 79, 84][i]), t, 0.20, 0.2, 0.3)
for i, t in enumerate((47.21, 47.45, 47.69)):
    ding(t, ["C6", "E6", "G6"][i], 0.15, 0.2)
flick(48.12, 0.4, 0.10)
land(48.45, 0.34, 84, 0.1, 0.6, 800, 42, 0.35)
fx(metal(1450, 0.10, (1, 1.7, 2.6), 45, 18), 48.62, 0.13, 0)  # the charger clicks in, the old phone wakes
for i, m in enumerate((60, 67, 72, 76)):
    fx(epiano(m, 1.3), 48.72 + i * 0.055, 0.085, 0.1, 0.4)
fx(whoosh(0.34, lambda u: 900 * 0.3**u, 0.9, lambda u: u**1.6, 21), C["tower"] - 0.35, 0.22)
land(C["tower"], 0.55, 42, 0, 0.40, 420, 43, 0.95)
fx(metal(150, 0.9, (1, 1.4, 2.1, 3.3), 5, 11), C["tower"], 0.09, 0, 0.4)
fx(whoosh(0.22, lambda u: 600 * 3**u, 0.7, None, 22), C["bonk"] - 0.18, 0.15, 0.3)
fx(thud(260, 0.22, 20, 0.8, 1500, 44), C["bonk"], 0.36, 0.1)
fx(blip(700, 190, 0.24, 0.7, 0.4), C["bonk"], 0.13, 0.1)
fx(blip(420, 2300, 0.52, 0.7, 0.1) * np.linspace(1, 0.15, int(0.52 * SR)), C["bonk"] + 0.02, 0.10, 0.5, 0.4)
fx(glock(nn("E7"), 1.4), C["bonk"] + 0.68, 0.10, 0.5, 0.6)
flick(C["catch"] - 0.44, 0.46, 0.09)
ding(C["catch"], "G6", 0.20, 0.55)
# 6. the playbook
fx(whoosh(0.36, lambda u: 1200 * 0.35**u, 0.8, lambda u: u**1.5, 23), C["land"] - 0.36, 0.15, -0.1)
land(C["land"], 0.46, 58, -0.1, 0.85, 560, 45, 0.6)
paper(C["land"] + 0.02, 0.30, 0.16, -0.1, 2)
fx(
    whoosh(0.8, lambda u: 500 * 5**u, 0.8, lambda u: (1 - u) * np.clip(u / 0.1, 0, 1), 24),
    C["land"] + 0.04,
    0.13,
    0,
    0.3,
)
for t, m, p in ((53.90, 57, -0.6), (53.94, 63, 0.65)):
    fx(thud(150, 0.14, 32, 0.4, 700, 46), t, 0.13, p)
pop(54.55, 73, 0.24, 0.6)
fx(marimba(79), 55.40, 0.20, 0.3, 0.25)
fx(marimba(84), 55.475, 0.20, 0.3, 0.25)
for i, m in enumerate((64, 63, 62)):
    fx(
        osc("reed", float(hz(m)), 0.20 if i < 2 else 0.5, 0, 0, 30 if i == 2 else 0, 6)
        * env(0.20 if i < 2 else 0.5, 0.02, 0.08 if i < 2 else 0.3),
        56.06 + i * 0.22,
        0.070,
        0.3,
        0.3,
    )
fx(whoosh(0.36, lambda u: 1300 * 0.3**u, 0.8, None, 25), 56.98, 0.13)
for i in range(4):
    fx(blip(200 + 30 * i, 480 + 60 * i, 0.17, 0.8, 0.12), 57.03 + i * 0.09, 0.10, (-0.8, -0.5, 0.5, 0.8)[i])
paper(57.36, 0.42, 0.17, 0, 3)
for i in range(6):
    t = C["gath"] + 0.42 + i * 0.27
    p = (-0.75, -0.45, 0.45, 0.75)[i % 4]
    paper(t, 0.42, 0.115, p, i)
    fx(thud(330, 0.07, 60, 0.9, 2000, 50 + i), t + 0.5, 0.15, 0.15)
    fx(marimba([65, 69, 72, 74, 77, 81][i] + 12), t + 0.5, 0.11, 0.15, 0.3)
land(60.02, 0.52, 80, 0, 0.95, 700, 57, 0.4)
hop(60.45, 57, 0.20, -0.4)
hop(60.85, 57, 0.24, 0)
fx(whoosh(0.3, lambda u: 1300 * 0.3**u, 0.8, None, 26), 60.12, 0.10)
PENT = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81]
for i, (t, p) in enumerate(sorted(C["crowd"])):
    fx(pop_(PENT[(i * 7) % 10] + 12, 0.09), t, 0.095, p, 0.25)
for i, (t, p) in enumerate(sorted(C["coins"])):  # a coin for each of them
    fx(glock(PENT[(i * 3) % 10] + 24, 0.6), t, 0.034, p, 0.4)
# 7. the headline spins up to the lens, and the machine comes down
P, H = C["paper"], C["scare"]
for i, u in enumerate((0.0, 0.10, 0.216, 0.356, 0.56)):  # one swish for every half turn
    t = 63.36 + u * (P - 63.36)
    fx(whoosh(0.24, lambda u: 700 * 3 ** np.sin(np.pi * u), 0.8, None, 50 + i), t, 0.08 + 0.025 * i, 0)
fx(thud(210, 0.16, 34, 0.9, 1700, 71), P - 0.02, 0.34, 0)
paper(P + 0.01, 0.24, 0.13, 0, 6)
fx(whoosh(0.42, lambda u: 1500 * 0.2**u, 0.9, None, 33), 64.98, 0.17)
fx(servo(1.45, 72, 60, 51), H - 1.47, 0.10, 0, 0.3)
for i in range(16):
    fx(metal(520 if i % 2 else 460, 0.07, (1, 1.7, 2.6), 50, 12), H - 1.44 + i * 0.09, 0.035 + 0.004 * i, 0.05, 0.2)
land(H, 0.52, 46, 0, 0.5, 480, 72, 0.9)
fx(metal(118, 2.0, (1, 1.38, 2.05, 2.77, 3.6, 4.9), 2.4, 19), H, 0.24, 0, 0.5)
fx(metal(655, 0.6, (1, 1.41, 2.2, 3.1), 8, 20), H, 0.13, 0.1, 0.4)
for i in range(24):  # forty coins jump on forty heads
    fx(metal(2100 + 140 * (i * 7 % 11), 0.09, (1, 1.6), 42, i), H + 0.34 + 0.007 * i, 0.028, R.uniform(-0.8, 0.8), 0.2)
d = C["warm"] - H + 0.6
u = T(d)  # it hums, it thinks, and the crowd's teeth chatter
hum = sum(np.sin(TAU * 50 * k * u) / k**1.3 for k in (1, 2, 3, 5)) * (1 + 0.25 * np.sin(TAU * 1.7 * u))
fx(hum * env(d, 0.3, 0.8), H, 0.045, 0, 0.1)
for i in range(17):
    t = H + 0.45 + i * 0.19
    fx(
        np.sin(TAU * hz(PENT[(i * 7 + 3) % 10] + 24) * T(0.07)) * env(0.07, 0.004, 0.05),
        t,
        0.028,
        0.35 * (-1) ** i,
        0.4,
    )
for i, t in enumerate(np.arange(H + 0.5, C["warm"] - 0.35, 0.058)):
    fx(block(97 + (i * 5) % 9), t + R.uniform(0, 0.02), 0.020, R.uniform(-0.8, 0.8), 0.1)
for i, (t, p) in enumerate(C["sheets"]):
    paper(t - 0.7, 0.6, 0.040, p, i)
    fx(thud(420, 0.05, 70, 0.9, 2600, i), t, 0.05, p)
hop(66.04, 64, 0.18, -0.3)
pop(C["broken"] - 0.05, 73, 0.20, -0.35)
for t, m, p in ((67.98, 70, -0.7), (68.20, 66, 0.7), (68.42, 63, 0.4)):
    pop(t, m, 0.19, p)
# 8. one calm stamp, and the warmth runs out through the crowd: every coin flies up and comes back down
Y = C["warm"]
fx(blip(120, 330, 0.22, 0.8, 0.12), Y - 0.46, 0.13)
land(Y, 0.40, 52, 0, 0.5, 520, 73, 0.6)
fx(whoosh(1.6, lambda u: 260 * 9**u, 0.9, lambda u: np.sin(np.pi * u**0.6) ** 1.2, 52), Y, 0.12, 0, 0.3)
for i, (t, p) in enumerate(sorted(C["flips"])):
    m = PENT[i // 4]
    fx(pop_(m + 12, 0.09), t, 0.062, p, 0.25)
    fx(glock(m + 24, 0.8), t + 0.60, 0.036, p, 0.4)
fx(servo(1.0, 60, 128, 53), 69.95, 0.08, 0, 0.3)
for i in range(12):
    fx(metal(520 if i % 2 else 460, 0.07, (1, 1.7, 2.6), 50, 12), 69.95 + (i / 12) ** 0.6, 0.040 - 0.002 * i, 0.05, 0.2)
land(at(34), 0.32, 96, 0, 0.7, 700, 74, 0.3)  # and they all jump
for i in range(16):
    fx(metal(2100 + 140 * (i * 7 % 11), 0.09, (1, 1.6), 42, i), at(34) + 0.012 * i, 0.022, R.uniform(-0.8, 0.8), 0.2)
# the class photo
for i, (t, p) in enumerate(C["gather"]):
    for k in (0.36, 0.72):
        fx(thud(165 + 30 * (i % 5), 0.07, 48, 0.5, 900, i % 9), t + k, 0.057, p, 0.1)
for r in range(1, 5):  # the four steps rise
    fx(blip(170 + 55 * r, 380 + 110 * r, 0.32, 0.8, 0.12), 72.28 + 0.05 * r, 0.080, 0.1 * (-1) ** r)
fx(whoosh(0.7, lambda u: 240 * 3.2**u, 0.9, None, 54), 72.24, 0.12)
fx(metal(3100, 0.05, (1, 1.6), 70, 4), 73.08, 0.05)
for i, t in enumerate(C["beeps"]):
    d = 0.10 if i < 2 else 0.34
    fx(np.sin(TAU * 1174.7 * T(d)) * env(d, 0.003, 0.03), t, 0.080, 0.45, 0.2)
fx(blip(980, 440, 0.32, 0.8, 0.1), 73.68, 0.065, 0)  # look who else wants to be in it
pop(74.0, 78, 0.12)
fx(blip(440, 1080, 0.26, 1.2, 0.1), 74.54, 0.060, 0)
S = C["shot"]
u = T(0.5)
fx(np.sin(TAU * np.cumsum(2300 + 5600 * u) / SR) * (u / 0.5) ** 2 * env(0.5, 0.05, 0.01), S - 0.5, 0.012, 0.3)
fx(noise(0.04, 81, hp(1500)) * env(0.04, 0.001, 0.03) * 0.35, S - 0.01, 0.60, 0, 0.2)
fx(noise(0.05, 82, bp(2600, 1)) * env(0.05, 0.001, 0.04) * 0.35, S + 0.07, 0.50, 0, 0.2)
fx(whoosh(0.8, lambda u: 5200 * 0.12**u, 1.0, lambda u: np.clip(u / 0.02, 0, 1) * (1 - u) ** 2.2, 55), S, 0.30, 0, 0.3)
# 9. it was a page in the playbook, and a pencil is still writing
fx(whoosh(1.6, lambda u: 900 * 0.28**u, 0.9, lambda u: np.sin(np.pi * u**0.7), 56), S + 0.12, 0.13, -0.1, 0.25)
pop(75.68, 80, 0.12, -0.6)
for i, (a, b) in enumerate(C["lines"]):
    d = b - a
    x = noise(d, 300 + i, mul(bp(2900, 0.9), hp(900)))
    fx(norm(x * np.abs(np.cos(74 * (a + T(d)))) ** 0.7 * env(d, 0.01, 0.03), 0.6), a, 0.125, -0.45, 0.1)
fx(blip(520, 940, 0.14, 0.8, 0.1), 78.56, 0.06, -0.5)
hop(C["too"] + 0.28, 58, 0.15, -0.25)
for i in range(4):
    hop(C["friend"] - 0.81 + i * 0.27, 60 + i * 2, 0.20, 0.8 - i * 0.18)
fx(whoosh(0.7, lambda u: 500 * 4**u, 0.8, lambda u: (1 - u) * np.clip(u / 0.1, 0, 1), 57), C["friend"], 0.11, 0.2, 0.3)
paper(C["shut"] - 0.34, 0.32, 0.17, -0.5, 4)
for i in range(8):  # the little crowd folds away
    fx(pop_(86 - 3 * i, 0.06), C["shut"] - 0.22 + i * 0.02, 0.045, -0.5)
land(C["shut"], 0.44, 84, -0.45, 0.85, 620, 45, 0.4)
pop(C["question"] - 0.05, 72, 0.24, 0.4)
A = C["asked"]  # a big breath in for the lecture... and out again
fx(
    whoosh(0.46, lambda u: 650 * 3.2**u, 0.6, lambda u: u**1.1 * np.clip((1 - u) / 0.06, 0, 1), 5),
    A - 0.05,
    0.17,
    -0.25,
)
fx(whoosh(0.24, lambda u: 1500 * 0.4**u, 0.7, lambda u: (1 - u) ** 1.2, 58), A + 0.51, 0.13, -0.25)
fx(blip(420, 230, 0.16, 0.8, 0.1), A + 0.51, 0.06, -0.25)
pop(C["ans"] - 0.06, 66, 0.20, -0.05)
hop(C["ans"] + 0.86, 62, 0.11, 0.2)
fx(whoosh(0.55, lambda u: 1100 * 0.2**u, 1.0, None, 40), 82.62, 0.16, -0.4, 0.2)
fx(blip(260, 520, 0.22, 0.7, 0.1), 83.27, 0.10, 0.3)
fx(thud(210, 0.16, 26, 0.35, 800, 68), 83.68, 0.28, 0, 0.2)
for t in (88.75, 88.82):
    pop(t, 79 if t < 88.8 else 84, 0.16, -0.4)
fx(glock(nn("C8"), 1.2), 89.45, 0.10, -0.2, 0.6)
fx(glock(nn("G7"), 1.2), 89.45, 0.08, -0.2, 0.6)

out = F.b + reverb(W.b, room(0.9, 6500, 0.008, 21)) * 0.9
np.save("fx.npy", out[:N].astype(np.float32))
L, s = lufs(out[:N])
print("fx: loudness %.1f LUFS, peak %.2f" % (L, np.abs(out).max()))
