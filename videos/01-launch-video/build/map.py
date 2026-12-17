#!/usr/bin/env python3
"""Launch video generator: one transit-map world, sliced into scenes by one event list and one camera path.

Every scene file holds the whole world. An event before a scene's start is applied as its end state at
t=0, an event after the scene's end as its start state, and an event inside the scene animates at its
local time, so every seam shows the same frame on both sides. Run: python3 build/map.py
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 5760, 3240

INK = "#1b1b1f"
BTC = "#f7931a"
SIG = "#2c6bed"
RUST = "#c0392b"
GREY = "#e9e9eb"
WATER = "#e4f0fa"
PARK = "#e9f4e6"
DRAIN = ["#9aa5b1", "#7fb3d5", "#c39bd3", "#76d7c4", "#f5b7b1", "#f8c471", "#aed6f1", "#a9dfbf", "#d7bde2", "#f9e79f", "#abb2b9", "#85c1e9"]
HALO = 'stroke="#ffffff" stroke-width="12" stroke-linejoin="round" paint-order="stroke"'

STORY0 = 60.4  # the story scene starts
SEND = 60.75  # Alex's one message leaves on the riser's crest, where the bright track starts
BAR = 2.18  # the bright track's bar (110 bpm), measured
BAR_LINES = (0.035, 2.195, 4.375, 6.565, 8.745, 10.925, 13.105, 15.285)  # its bars 1 to 8 in the file (hyperframes audio --only beats, every fourth beat)
# the bright track plays to just before its bar 5 downbeat, then jumps back to just before its bar 3 downbeat, this many
# times: bars 3 and 4 play three times, so it runs four bars longer. The drum hits start 9 to 15 ms before those bar
# lines (bar 5's at 8.730 s, bar 3's at 4.366 s), so each join sits in the gap before the hit, two bars apart, where
# the waveform steps least (measured on the PCM); a join on the bar lines themselves lands inside both hits
SPLICE = (8.723, 4.36, 2)
LOOP = round(SPLICE[0] - SPLICE[1], 3)  # one repeat of bars 3 and 4: two bars
MANY0 = round(71.5 + (SPLICE[2] - 1) * LOOP, 3)  # the finale starts; the second repeat gives the story two bars for month ten
BRIGHT_END = SEND + 17.45 + SPLICE[2] * LOOP  # where its music stops (after the last jump, file time f plays at SEND + SPLICE[2] * LOOP + f)
TOTAL = round(BRIGHT_END + 1.0, 1)  # then its tail fades over the last second
SEND2 = round(SEND + SPLICE[2] * LOOP + BAR_LINES[2] - 0.035, 3)  # month ten's message leaves just before the last repeat's bar 3 downbeat, as the first does before the track's first
SCENES = [  # id, start, end
    ("why", 0.0, 16.0),
    ("friend", 16.0, 26.0),
    ("buy", 26.0, 48.0),
    ("crash", 48.0, STORY0),
    ("story", STORY0, MANY0),
    ("many", MANY0, TOTAL),
]

# ---------------------------------------------------------------- geometry
IX = (4450, 1450)  # the capture interchange
IX_W, IX_H = 1000, 240
LINES = [
    [(0, 300), (1300, 300), (1700, 700), (3300, 700), (4050, 1450), IX],
    [(0, 1000), (2400, 1000), (2850, 1450), IX],
    [(2400, 0), (2400, 500), (2800, 900), (3700, 900), (4250, 1450), IX],
    [(3900, 0), (3900, 800), (4450, 1350), IX],
    [(5000, 0), (5000, 800), (4600, 1200), (4450, 1350), IX],
    [(5760, 700), (5300, 700), (4900, 1100), (4900, 1450), IX],
    [(5760, 1450), IX],
    [(5760, 2300), (5400, 2300), (4900, 1800), (4900, 1450), IX],
    [(5000, 3240), (5000, 2600), (4450, 2050), IX],
    [(3700, 3240), (3700, 2400), (4450, 1650), IX],
    [(2600, 3240), (2600, 3000), (3150, 2450), (3600, 2450), (4450, 1600), IX],
    [(0, 3050), (2300, 3050), (2700, 2650), (3300, 2650), (4450, 1500), IX],
]
RIVER_D = "M 3150 0 C 3050 700, 3520 1100, 3320 1700 S 3480 2700, 3700 3240 L 3960 3240 C 3760 2700, 3640 2200, 3580 1700 S 3360 700, 3430 0 Z"
HUB = (1500, 2000)  # Alex's station
RING = 640
CAP_W, CAP_H = 480, 120  # Alex's station is a capsule, like the capture interchange
P2N = "Alex"  # the bitcoiner
P1S = ["Mum", "Jack", "Emma", "Dad", "Olivia", "Harry", "Sam", "Sophie", "Tom", "Grace", "Joe", "Lucy"]  # the normies
# the cypherpunk loop: a small tangle with 45/90-degree crossings, clear of every drain line
CY = [(330, 420), (930, 420), (1030, 520), (1030, 720), (930, 820), (530, 820), (430, 720), (430, 520), (330, 420)]
CY_CROSS = [([(430, 520), (530, 620), (1030, 620)], "#6c3483"), ([(530, 420), (530, 820)], "#922b5b")]  # RoboSats and CoinJoin are interchanges
CY_ST = [("Bisq", (330, 420), "left"), ("RoboSats", (1030, 620), "right"), ("CoinJoin", (530, 820), "left")]
# paper tickets: five in front, four bricked below, each slid out from under the interchange
TK = [(4090, 1700), (4180, 1810), (4270, 1700), (4360, 1810), (4450, 1700), (4540, 1810), (4630, 1700), (4720, 1810), (4810, 1700)]
TK_ROT = (-8, 6, -3, 9, -6, 4, -5, 7, -2)
TK_T = [4.5 + 0.5 * k for k in range(len(TK))]
TK_HIDE = 1460  # ticket centre y while it is still under the interchange
# the buy: three stops on Mum's line, then the car docks at Alex's capsule. Illustrative USD figures:
# spot $100,000, premium 5%, so price $105,000 per bitcoin and $100 buys 95,238 sats.
STOP_T = [29.0, 31.2, 33.4, 35.2]
STOPS = [2070, 1950, 1830]
CAR_DOCK = HUB[0] + CAP_W / 2 + 22
STOP_SIGNS = [  # x of the stop, lines, side, fill, text ink, font size, bubble shift
    (2070, ["buy"], "above", SIG, "#ffffff", 30, 0),
    (1950, ["$100 · premium 5%", "price $105,000", "per bitcoin", "95,238 sats"], "below", GREY, INK, 28, 0),
    (1830, [f"Pay {P2N} $100", "1. I've paid"], "above", GREY, INK, 30, 40),
    (HUB[0], ["1. Confirm fiat"], "below", INK, "#ffffff", 30, 0),
]
SATS = "95,238 sats"
# the primer: before her first buy, Alex's message waits at Mum's station, grey like the desk's screens. It sits inside
# the ring between Lucy's trunk and the ring, the only open ground there wide enough, with a 45-degree leader to her station.
PRIMER = ["Before you buy:", "Rule one: 50% drops happen."]
PRIMER_T = (26.07, 28.83)  # unfolds once the camera has landed (after the 26.0 seam's frames); folds away just before the "buy" sign
PRIMER_FS, PRIMER_PAD = 27, 22
PRIMER_XY = (1705, 1821.5)  # the bubble's top-left corner
# custody: a siding off Mum's line to Alex's keys, then a bridge to Mum's own keys
J = (1900, 2000)
KK = (2010, 2110)
MK = (2400, 2110)
# the crash starts at a -50% headline in open ground, not at the interchange
SHOCK = (2700, 1900)
SHOCK_R = 3700
# the mainstream headlines that pile up after the -50%, in screen space (their world, not ours)
MSM_T = [49.75, 50.3, 50.85]
MSM_OUT = 52.7
# every friend turns to Alex: four worries land one at a time, then the rest at once. Each bubble sits
# beside the friend's name: "left" or "right" of it, or "above" a name that is right of its station.
WORRY = [  # station, lines, side
    (0, ["What's happening", "to bitcoin?"], "above"),
    (6, ["Should we get out now?"], "left"),
    (7, ["Is this the dip", "you told us about?"], "left"),
    (5, ["Damn, I lost 50%", "overnight."], "left"),
]
WORRY_T = [54.3, 55.4, 56.5, 57.6]
FLOOD = [  # the rest at once; three of them only ask "?"
    (1, ["Going to zero?"], "right"),
    (4, ["Are you up?"], "left"),
    (2, ["Are you seeing this?"], "right"),
    (8, ["Sell?"], "left"),
    (11, ["Is my money gone?"], "above"),
    (3, None, None),
    (10, None, None),
    (9, None, None),
]
FLOOD_T0, FLOOD_STEP = 58.5, 0.13
WB_FS = 52  # bubble type in world units: 30 px at the circle framing
NAME_FS = 54
# the finale: eight of the many small circles carry their bitcoiner's name over a city (illustrative people, real
# cities), in a loose world order: the Americas west, Europe north-west, Africa south, Asia south-east and east.
# No city is in a country where buying or selling bitcoin is banned.
NAMED_CIRCLES = [  # bitcoiner, city, where to look for an open spot, the label's side of its circle
    ("Mateo", "Buenos Aires", (200, 2860), "right"),
    ("Lucas", "São Paulo", (280, 1800), "right"),
    ("Lena", "Berlin", (160, 1200), "right"),
    ("Tunde", "Lagos", (2860, 3000), "right"),
    ("Amina", "Nairobi", (3900, 2600), "right"),
    ("Priya", "Mumbai", (4000, 3000), "right"),
    ("Minji", "Seoul", (5600, 1200), "left"),
    ("Paolo", "Manila", (5600, 2560), "left"),
]
LAB_FS, CITY_FS, LAB_R = 116, 92, 62  # the name in Lato 800, the city under it in Lato 700, grey
NAME_BASE, CITY_BASE = -22, 88  # baselines below the circle's centre: the two lines sit centred on it
CITY_INK = "#5d6d7e"
SAFE_X = 252  # 84 px of the last frame: both sides keep the margin the east edge's lines leave its short names
TITLE_BOX = (300, 240, 4500, 760)  # under the finale's title sign
CARD_BOX = (2300, 950, 3950, 2450)  # under the end card


def text_w(t, fs, k=1.0):
    """A rough advance width for Lato, for laying out bubbles and labels; the frames are checked after."""
    w = 0.0
    for ch in t:
        if ch == " ":
            w += 0.26
        elif ch in "il.,:;'!|":
            w += 0.25
        elif ch in "frtj-()":
            w += 0.37
        elif ch in "mwMW%":
            w += 0.82
        elif ch.isupper():
            w += 0.66
        elif ch.isdigit() or ch == "$":
            w += 0.56
        elif ch == "?":
            w += 0.45
        else:
            w += 0.53
    return w * fs * k


def ring_pt(i, r=RING):
    a = math.radians(i * 30)  # Mum at 0 degrees = east, clockwise on screen
    return (HUB[0] + r * math.cos(a), HUB[1] + r * math.sin(a))


def spoke_pts(i):
    """Octilinear spoke: Mum, Dad, Sam and Grace run straight; each pair beside a diagonal shares a 45-degree
    trunk to half the ring radius, drawn as two lines 14 apart, then turns onto an axis leg to its station."""
    x, y = ring_pt(i)
    if i % 3 == 0:
        return [HUB, (x, y)]
    ang = math.radians(45 + 90 * (i // 3))
    sx, sy = (1 if math.cos(ang) > 0 else -1), (1 if math.sin(ang) > 0 else -1)
    e = (HUB[0] + RING / 2 * sx, HUB[1] + RING / 2 * sy)
    d = (sx / math.sqrt(2), sy / math.sqrt(2))
    n = (d[1], -d[0])
    if n[0] * (x - e[0]) + n[1] * (y - e[1]) < 0:
        n = (-n[0], -n[1])
    st = (HUB[0] + 7 * n[0], HUB[1] + 7 * n[1])
    t = (y - st[1]) / d[1] if abs(y - e[1]) < 1 else (x - st[0]) / d[0]
    return [st, (st[0] + t * d[0], st[1] + t * d[1]), (x, y)]


def bubble_pt(i):
    if i % 3 == 0:
        return ring_pt(i, RING - 120)
    a, b = spoke_pts(i)[-2:]
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def bubble_path(i):  # spoke i from the hub to its bubble
    return spoke_pts(i)[:-1] + [bubble_pt(i)]


def name_label(i):  # where a normie's name sits beside the station: x, baseline, anchor
    x, y = ring_pt(i)
    c = math.cos(math.radians(i * 30))
    if i == 9:  # Grace: above the station, off the ring
        return x, y - 44, "middle"
    if i == 3:  # Dad: inside the ring, between his spoke and Emma's leg
        return x + 30, y - 40, "start"
    if c > 0.3:
        return x + 44, y + 18, "start"
    return x - 44, y + 18, "end"


def name_box(i):
    lx, ly, anchor = name_label(i)
    w = text_w(P1S[i], NAME_FS, 1.04)
    x0 = {"start": lx, "end": lx - w, "middle": lx - w / 2}[anchor]
    return (x0, ly - 40, x0 + w, ly + 12)


def worry_box(i, lines, side):
    w = max(text_w(t, WB_FS, 1.07) for t in lines) + 64
    h = 36 + 64 * len(lines)
    x, y = ring_pt(i)
    nb = name_box(i)
    if side == "left":
        return (nb[0] - 26 - w, y - h / 2, nb[0] - 26, y + h / 2)
    if side == "right":
        return (nb[2] + 26, y - h / 2, nb[2] + 26 + w, y + h / 2)
    return (x + 30, nb[1] - 18 - h, x + 30 + w, nb[1] - 18)  # above the name, just right of the station


def primer_box():
    """The primer bubble (x, y, w, h) and its leader: from the edge of Mum's station, up-left at 45 degrees, into the bubble."""
    x, y = PRIMER_XY
    w = text_w(PRIMER[1], PRIMER_FS, 1.01) + 2 * PRIMER_PAD
    h = len(PRIMER) * PRIMER_FS * 1.25 + 34
    mx, my = ring_pt(0)
    s = my - (y + h)  # the leader meets the bubble's bottom edge s units left of the station
    return (x, y, w, h), ((mx - 18.4, my - 18.4), (mx - s - 8, y + h - 8))


def d_of(pts):
    return "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def plen(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def along(pts, dist):
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        if dist <= seg:
            f = dist / seg if seg else 0
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        dist -= seg
    return pts[-1]


def lcg(seed):
    s = seed
    while True:
        s = (1103515245 * s + 12345) % (2**31)
        yield s / (2**31)


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = 0 if l2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2))
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy))


def poly_dist(p, pts):
    return min(seg_dist(p, a, b) for a, b in zip(pts, pts[1:]))


def cubic(p0, p1, p2, p3, n=40):
    out = []
    for k in range(n + 1):
        t = k / n
        m = 1 - t
        out.append(tuple(m**3 * p0[j] + 3 * m * m * t * p1[j] + 3 * m * t * t * p2[j] + t**3 * p3[j] for j in range(2)))
    return out


BANK_L = cubic((3150, 0), (3050, 700), (3520, 1100), (3320, 1700)) + cubic((3320, 1700), (3120, 2300), (3480, 2700), (3700, 3240))[1:]
BANK_R = cubic((3430, 0), (3360, 700), (3520, 1200), (3580, 1700)) + cubic((3580, 1700), (3640, 2200), (3760, 2700), (3960, 3240))[1:]


def bank_x(bank, y):
    for a, b in zip(bank, bank[1:]):
        if a[1] <= y <= b[1] and b[1] != a[1]:
            return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
    return None


def box_dist(p, box):
    dx = max(box[0] - p[0], 0, p[0] - box[2])
    dy = max(box[1] - p[1], 0, p[1] - box[3])
    return math.hypot(dx, dy)


def primer_check():
    """The primer keeps 12 units clear of the ring, every spoke, Alex's station and Mum's line, and its leader meets its flat bottom edge."""
    (x, y, w, h), (_, end) = primer_box()
    rx = 24
    pts = []
    for cx, cy, a0 in ((x + w - rx, y + rx, -90), (x + w - rx, y + h - rx, 0), (x + rx, y + h - rx, 90), (x + rx, y + rx, 180)):
        pts += [(cx + rx * math.cos(math.radians(a0 + 7.5 * k)), cy + rx * math.sin(math.radians(a0 + 7.5 * k))) for k in range(13)]
    core = ((HUB[0] - CAP_W / 2 + CAP_H / 2, HUB[1]), (HUB[0] + CAP_W / 2 - CAP_H / 2, HUB[1]))  # the capsule is a stadium round this
    tab = (HUB[0] - 64, HUB[1] - 134, HUB[0] + 64, HUB[1] - 56)
    gaps = {
        "the ring": min(RING - 8 - math.hypot(px - HUB[0], py - HUB[1]) for px, py in pts),
        "a spoke": min(poly_dist(q, spoke_pts(i)) for q in pts for i in range(12)) - 5,
        "Alex's station": min(seg_dist(q, *core) for q in pts) - CAP_H / 2 - 6,
        "the BB tab": min(box_dist(q, tab) for q in pts),
        "Mum's line and its stops": HUB[1] - 18.5 - (y + h),
    }
    for k, v in gaps.items():
        if v < 12:
            raise ValueError(f"the primer comes within {v:.1f} units of {k}")
    if not x + rx < end[0] + 8 < x + w - rx:
        raise ValueError("the primer's leader misses the bubble's flat bottom edge")
    return gaps


PRIMER_GAPS = primer_check()
CY_BOX = (180, 360, 1420, 910)  # the loop, its names and its sign
TK_BOX = (3990, 1630, 4910, 1880)  # the IOU tickets


def circle_ok(x, y, r):
    """A small circle stays clear of Alex's circle, the interchange, the loop, the tickets, the river and the lines."""
    if math.hypot(x - HUB[0], y - HUB[1]) < RING + 260:
        return False
    if abs(x - IX[0]) < IX_W / 2 + 160 and abs(y - IX[1]) < IX_H / 2 + 160:
        return False
    if box_dist((x, y), CY_BOX) < r + 30 or box_dist((x, y), TK_BOX) < r + 30:
        return False
    lx, rx = bank_x(BANK_L, y), bank_x(BANK_R, y)
    if lx is not None and rx is not None and lx - r - 30 < x < rx + r + 30:
        return False
    if min(poly_dist((x, y), BANK_L), poly_dist((x, y), BANK_R)) < r + 30:
        return False
    return all(poly_dist((x, y), pts) >= r + 90 for pts in LINES)


def seg_cross(a, b, c, d):
    def orient(p, q, s):
        return (q[0] - p[0]) * (s[1] - p[1]) - (q[1] - p[1]) * (s[0] - p[0])

    return (orient(a, b, c) > 0) != (orient(a, b, d) > 0) and (orient(c, d, a) > 0) != (orient(c, d, b) > 0)


def seg_box_dist(a, b, box):
    x0, y0, x1, y1 = box
    if box_dist(a, box) == 0 or box_dist(b, box) == 0:
        return 0.0
    cs = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if any(seg_cross(a, b, c, d) for c, d in zip(cs, cs[1:] + cs[:1])):
        return 0.0
    return min([box_dist(a, box), box_dist(b, box)] + [seg_dist(c, a, b) for c in cs])


def poly_box_dist(pts, box):
    return min(seg_box_dist(a, b, box) for a, b in zip(pts, pts[1:]))


def boxes_gap(a, b):
    return math.hypot(max(a[0] - b[2], b[0] - a[2], 0), max(a[1] - b[3], b[1] - a[3], 0))


def in_river(p):
    lx, rx = bank_x(BANK_L, p[1]), bank_x(BANK_R, p[1])
    return lx is not None and rx is not None and lx < p[0] < rx


def label_ok(box):
    """A name label keeps the same margin from both side edges, off the title sign and the end card, clear of lines and water."""
    x0, y0, x1, y1 = box
    if x0 < SAFE_X or y0 < 60 or x1 > W - SAFE_X or y1 > H - 160:
        return False
    ix_box = (IX[0] - IX_W / 2, IX[1] - IX_H / 2, IX[0] + IX_W / 2, IX[1] + IX_H / 2)
    if any(boxes_gap(box, z) < 50 for z in (TITLE_BOX, CARD_BOX, CY_BOX, TK_BOX, ix_box)):
        return False
    if box_dist(HUB, box) < RING + 240:
        return False
    if any(poly_box_dist(pts, box) < 40 for pts in LINES):
        return False
    if poly_box_dist(BANK_L, box) < 30 or poly_box_dist(BANK_R, box) < 30:
        return False
    return not any(in_river((x0 + (x1 - x0) * u / 8, y)) for u in range(9) for y in (y0, y1))


def lab_box(x, y, r, w, side):
    top, bot = y + NAME_BASE - 0.75 * LAB_FS - 10, y + CITY_BASE + 0.21 * CITY_FS + 6  # the name's caps to the city's descenders
    if side == "right":
        return (x + r + 30, top, x + r + 30 + w, bot)
    return (x - r - 30 - w, top, x - r - 30, bot)


def place_named():
    """Each named circle gets the open spot nearest its target: a circle and its label, apart from the others."""
    out = []  # name, city, x, y, r, side, label box
    for name, city, (tx, ty), side in NAMED_CIRCLES:
        w = max(text_w(name, LAB_FS, 1.04), text_w(city, CITY_FS, 1.0))
        grid = sorted(((gx, gy) for gx in range(120, W - 119, 40) for gy in range(120, H - 119, 40)), key=lambda p: math.hypot(p[0] - tx, p[1] - ty))
        for gx, gy in grid:
            if not circle_ok(gx, gy, LAB_R):
                continue
            box = lab_box(gx, gy, LAB_R, w, side)
            if not label_ok(box):
                continue
            if any(math.hypot(gx - o[2], gy - o[3]) < 2 * LAB_R + 200 or boxes_gap(box, o[6]) < 120 or box_dist((gx, gy), o[6]) < LAB_R + 120 or box_dist((o[2], o[3]), box) < LAB_R + 120 for o in out):
                continue
            out.append((name, city, gx, gy, LAB_R, side, box))
            break
        else:
            raise ValueError(f"no open spot for {name}")
    return out


NAMED = place_named()


def far_end_gap(x, y, r, c):
    """How far a circle sits past the end of a name label away from its own circle, when in line with the text."""
    side, box = c[5], c[6]
    if not box[1] - r < y < box[3] + r:
        return math.inf
    if side == "right" and x > box[2]:
        return x - r - box[2]
    if side == "left" and x < box[0]:
        return box[0] - (x + r)
    return math.inf


def many_circles():
    """150 small circles, the eight named ones first; the rest stay clear of every circle and name label."""
    rnd = lcg(20261118)
    out = [(x, y, r, 2) for _, _, x, y, r, _, _ in NAMED]
    tries = 0
    while len(out) < 150 and tries < 200000:
        tries += 1
        x, y = 140 + next(rnd) * (W - 280), 140 + next(rnd) * (H - 280)
        r = 46 + next(rnd) * 30
        if not circle_ok(x, y, r):
            continue
        if any(math.hypot(x - ox, y - oy) < r + orr + 70 for ox, oy, orr, _ in out):
            continue
        if any(box_dist((x, y), c[6]) < r + 40 for c in NAMED):
            continue
        if any(far_end_gap(x, y, r, c) < 100 for c in NAMED):  # nothing just past a label's end, so it names only its own circle
            continue
        m = 1 + int(next(rnd) * 4)  # forked diagonal pairs beside the four axis spokes
        out.append((x, y, r, m))
    assert len(out) == 150, (len(out), tries)
    return out


MANY = many_circles()
MANY_ORDER = sorted(range(len(MANY)), key=lambda k: math.hypot(MANY[k][0] - HUB[0], MANY[k][1] - HUB[1]))
MANY_T = {k: MANY0 + 0.3 + rank * 0.028 for rank, k in enumerate(MANY_ORDER)}

DRAIN_ST = []
for _pts in LINES:
    _d = 260
    while _d < plen(_pts) - 620:
        DRAIN_ST.append(along(_pts, _d))
        _d += 560


def branch_path(s, c):
    """A new orange line from a drain-line station into a small circle: one 45-degree bend, ending on its ring."""
    (sx, sy), (cx, cy, r) = s, c
    dx, dy = cx - sx, cy - sy
    gx, gy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
    big, small = max(abs(dx), abs(dy)), min(abs(dx), abs(dy))
    if big - small >= r + 20:
        b = (sx + gx * small, sy + gy * small)
        end = (cx - gx * r, cy) if abs(dx) > abs(dy) else (cx, cy - gy * r)
        return [s, b, end]
    if small * math.sqrt(2) >= r + 20:
        b = (sx + gx * (big - small), sy) if abs(dx) > abs(dy) else (sx, sy + gy * (big - small))
        return [s, b, (cx - gx * r / math.sqrt(2), cy - gy * r / math.sqrt(2))]
    return None


def branches():
    pairs = []
    for s in DRAIN_ST:
        k = min(range(len(MANY)), key=lambda k: math.hypot(MANY[k][0] - s[0], MANY[k][1] - s[1]) - MANY[k][2])
        gap = math.hypot(MANY[k][0] - s[0], MANY[k][1] - s[1]) - MANY[k][2] - 13
        pts = branch_path(s, MANY[k][:3])
        if pts and gap > 40 and all(poly_box_dist(pts, c[6]) >= 30 for c in NAMED):
            pairs.append((gap, k, pts))
    out, used = [], set()
    for gap, k, pts in sorted(pairs):
        if k in used:
            continue
        used.add(k)
        out.append((pts, plen(pts), k))
        if len(out) == 24:
            break
    return out


BRANCHES = branches()

# ---------------------------------------------------------------- the world SVG


def world_svg(p):
    o = []
    o.append(f'<svg id="{p}-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">')
    o.append(f'<defs><clipPath id="{p}-bclip"><rect id="{p}-bcr" x="{KK[0]}" y="{KK[1] - 40}" width="0" height="80"/></clipPath></defs>')
    o.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    o.append(f'<path d="{RIVER_D}" fill="{WATER}"/>')
    o.append(f'<ellipse cx="880" cy="2760" rx="520" ry="250" fill="{PARK}"/><ellipse cx="5000" cy="560" rx="430" ry="210" fill="{PARK}"/>')
    # drain lines, their flow beads, the finale's branches, then the lines' small stations
    for i, pts in enumerate(LINES):
        o.append(f'<path d="{d_of(pts)}" fill="none" stroke="{DRAIN[i]}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>')
    for i, pts in enumerate(LINES):
        o.append(
            f'<path id="{p}-flow{i}" d="{d_of(pts)}" fill="none" stroke="#ffffff" stroke-opacity="0.95" stroke-width="12" stroke-linecap="round" stroke-dasharray="0 200"/>'
        )
    for j, (pts, L, _) in enumerate(BRANCHES):
        o.append(
            f'<path id="{p}-br{j}" d="{d_of(pts)}" fill="none" stroke="{BTC}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L:.1f} {L + 60:.1f}" stroke-dashoffset="{L + 30:.1f}"/>'
        )
    for x, y in DRAIN_ST:
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="#ffffff" stroke="{INK}" stroke-width="6"/>')
    # paper tickets, under the interchange so they slide out of it (the back row first)
    for k in sorted(range(len(TK)), key=lambda k: -TK[k][1]):
        tx, ty = TK[k]
        o.append(
            f'<g id="{p}-tk{k}"><g transform="translate({tx} {ty}) rotate({TK_ROT[k]})"><rect x="-70" y="-44" width="140" height="88" rx="6" fill="#ffffff" stroke="{INK}" stroke-width="5"/>'
            f'<text x="0" y="14" text-anchor="middle" font-family="Oswald" font-weight="600" font-size="40" fill="{INK}">IOU</text></g></g>'
        )
    # the capture interchange
    x0, y0 = IX[0] - IX_W / 2, IX[1] - IX_H / 2
    o.append(f'<g id="{p}-ix"><rect x="{x0}" y="{y0}" width="{IX_W}" height="{IX_H}" rx="{IX_H / 2}" fill="{INK}"/>')
    o.append(
        f'<text x="{IX[0]}" y="{IX[1] + 32}" text-anchor="middle" font-family="Lato" font-weight="900" font-size="92" fill="#ffffff">ETFs · custodians</text></g>'
    )
    # the cypherpunk loop, drawn on as the camera lands
    lcy = plen(CY)
    o.append(
        f'<path id="{p}-cy" d="{d_of(CY)}" fill="none" stroke="#0e6655" stroke-width="16" stroke-linejoin="round" stroke-dasharray="{lcy:.1f} {lcy + 60:.1f}" stroke-dashoffset="{lcy + 30:.1f}"/>'
    )
    for j, (pts, col) in enumerate(CY_CROSS):
        lc = plen(pts)
        o.append(
            f'<path id="{p}-cyx{j}" d="{d_of(pts)}" fill="none" stroke="{col}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{lc:.1f} {lc + 60:.1f}" stroke-dashoffset="{lc + 30:.1f}"/>'
        )
    for j, (name, (x, y), side) in enumerate(CY_ST):
        tx, ty, anchor = {"left": (x - 40, y + 14, "end"), "right": (x + 40, y + 14, "start"), "below": (x, y + 68, "middle")}[side]
        o.append(
            f'<g id="{p}-cys{j}" opacity="0"><circle cx="{x}" cy="{y}" r="16" fill="#ffffff" stroke="{INK}" stroke-width="6"/>'
            f'<text x="{tx}" y="{ty}" text-anchor="{anchor}" font-family="Lato" font-weight="800" font-size="42" fill="{INK}" {HALO}>{name}</text></g>'
        )
    o.append(
        f'<g id="{p}-cysign" opacity="0"><text x="1070" y="700" font-family="Lato" font-weight="800" font-size="34" fill="#0e6655" {HALO}>for cypherpunks</text><text x="1070" y="744" font-family="Lato" font-weight="800" font-size="34" fill="#0e6655" {HALO}>and advanced users</text></g>'
    )
    # the many small circles (the finale): each a copy of Alex's circle's construction
    o.append(f'<g id="{p}-many">')
    for k, (x, y, r, m) in enumerate(MANY):
        g = [f'<g id="{p}-m{k}" opacity="0">']
        g.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="none" stroke="{BTC}" stroke-width="7"/>')
        slots = [0, 3, 6, 9] + [s for q in range(m) for s in ((1, 2), (4, 5), (7, 8), (10, 11))[(q + k) % 4]]
        ends = []
        for s in slots:
            a = math.radians(30 * s)
            S = (x + r * math.cos(a), y + r * math.sin(a))
            if s % 3 == 0:
                pts = [(x, y), S]
            else:
                ad = math.radians(45 + 90 * (s // 3))
                pts = [(x, y), (x + r / 2 * (1 if math.cos(ad) > 0 else -1), y + r / 2 * (1 if math.sin(ad) > 0 else -1)), S]
            g.append(f'<path d="{d_of(pts)}" fill="none" stroke="{SIG}" stroke-width="3" stroke-linejoin="round"/>')
            ends.append(S)
        for sx, sy in ends:
            g.append(f'<circle cx="{sx:.0f}" cy="{sy:.0f}" r="7" fill="#ffffff" stroke="{INK}" stroke-width="3"/>')
        g.append(f'<rect x="{x - 15:.0f}" y="{y - 8:.0f}" width="30" height="16" rx="8" fill="#ffffff" stroke="{BTC}" stroke-width="4"/></g>')
        o.append("".join(g))
    o.append("</g>")
    # the bitcoiners some of them belong to: a name over a city
    halo = 'stroke="#ffffff" stroke-width="24" stroke-linejoin="round" paint-order="stroke"'
    for j, (name, city, x, y, r, side, box) in enumerate(NAMED):
        tx, anchor = (box[0], "start") if side == "right" else (box[2], "end")
        o.append(
            f'<g id="{p}-cl{j}" opacity="0"><text x="{tx:.0f}" y="{y + NAME_BASE:.0f}" text-anchor="{anchor}" font-family="Lato" font-weight="800" font-size="{LAB_FS}" fill="{INK}" {halo}>{name}</text>'
            f'<text x="{tx:.0f}" y="{y + CITY_BASE:.0f}" text-anchor="{anchor}" font-family="Lato" font-weight="700" font-size="{CITY_FS}" fill="{CITY_INK}" {halo}>{city}</text></g>'
        )
    # the circle: spokes (each with its story wipe), ring
    for i in range(12):
        sp = spoke_pts(i)
        L = plen(sp)
        o.append(
            f'<path id="{p}-sp{i}" d="{d_of(sp)}" fill="none" stroke="{SIG}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{L:.1f} {L + 60:.1f}" stroke-dashoffset="{L + 30:.1f}"/>'
        )
        bp = bubble_path(i)
        lb = plen(bp)
        o.append(
            f'<path id="{p}-sw{i}" d="{d_of(bp)}" fill="none" stroke="{SIG}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{lb:.1f} {lb + 60:.1f}" stroke-dashoffset="{lb + 30:.1f}"/>'
        )
    circ = 2 * math.pi * RING
    o.append(
        f'<circle id="{p}-ring" cx="{HUB[0]}" cy="{HUB[1]}" r="{RING}" fill="none" stroke="{BTC}" stroke-width="16" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}" transform="rotate(-90 {HUB[0]} {HUB[1]})"/>'
    )
    # custody: the siding to Alex's keys, the bridge to Mum's own keys
    ls = math.hypot(KK[0] - J[0], KK[1] - J[1])
    o.append(
        f'<path id="{p}-siding" d="M {J[0]} {J[1]} L {KK[0]} {KK[1]}" fill="none" stroke="{BTC}" stroke-width="10" stroke-linecap="round" stroke-dasharray="{ls:.1f} {ls + 60:.1f}" stroke-dashoffset="{ls + 30:.1f}"/>'
    )
    o.append(
        f'<path id="{p}-bridge" d="M {KK[0] + 24} {KK[1]} L {MK[0] - 28} {MK[1]}" fill="none" stroke="{BTC}" stroke-width="10" stroke-linecap="round" stroke-dasharray="26 22" clip-path="url(#{p}-bclip)"/>'
    )
    o.append(
        f'<g id="{p}-keys" opacity="0"><circle cx="{MK[0]}" cy="{MK[1]}" r="22" fill="#ffffff" stroke="{BTC}" stroke-width="8"/>'
        f'<text x="{MK[0] + 46}" y="{MK[1] + 15}" font-family="Lato" font-weight="800" font-size="44" fill="{INK}" {HALO}>Mum\'s own keys</text></g>'
    )
    o.append(
        f'<g id="{p}-keyswhen" opacity="0"><text x="{MK[0] + 46}" y="{MK[1] + 64}" font-family="Lato" font-weight="700" font-size="34" fill="#5d6d7e" {HALO}>when she\'s ready</text></g>'
    )
    # the 12 normies' stations
    for i, name in enumerate(P1S):
        x, y = ring_pt(i)
        lx, ly, anchor = name_label(i)
        o.append(
            f'<g id="{p}-st{i}" opacity="0"><circle cx="{x:.1f}" cy="{y:.1f}" r="22" fill="#ffffff" stroke="{INK}" stroke-width="8"/>'
            f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" font-family="Lato" font-weight="800" font-size="{NAME_FS}" fill="{INK}" {HALO}>{name}</text></g>'
        )
    # the buy: three stops on Mum's line and the blue message car
    for k, sx in enumerate(STOPS):
        o.append(f'<g id="{p}-stop{k}" opacity="0"><circle cx="{sx}" cy="{HUB[1]}" r="15" fill="#ffffff" stroke="{SIG}" stroke-width="7"/></g>')
    o.append(f'<g id="{p}-car" opacity="0"><circle cx="{ring_pt(0)[0]:.1f}" cy="{HUB[1]}" r="20" fill="{SIG}" stroke="#ffffff" stroke-width="6"/></g>')
    # messages riding the spokes: the crash's twelve questions in, the story's one answer out; the sats car
    for i in range(12):
        dp = d_of(spoke_pts(i))
        o.append(
            f'<g id="{p}-im{i}" opacity="0" fill="none" stroke-linecap="round" stroke-dasharray="1 99999" stroke-dashoffset="0"><path d="{dp}" stroke="#ffffff" stroke-width="48"/><path d="{dp}" stroke="{SIG}" stroke-width="36"/></g>'
        )
        o.append(
            f'<g id="{p}-pl{i}" opacity="0" fill="none" stroke-linecap="round" stroke-dasharray="1 99999" stroke-dashoffset="0"><path d="{dp}" stroke="#ffffff" stroke-width="72"/><path d="{dp}" stroke="{SIG}" stroke-width="60"/></g>'
        )
    o.append(f'<circle id="{p}-scar" cx="{HUB[0] + 160}" cy="{HUB[1]}" r="24" fill="{BTC}" stroke="#ffffff" stroke-width="6" opacity="0"/>')
    # the crash's questions and the story's calm replies
    for i in range(12):
        bx, by = bubble_pt(i)
        o.append(
            f'<g id="{p}-q{i}" opacity="0"><circle cx="{bx:.1f}" cy="{by:.1f}" r="50" fill="#ffffff" stroke="{RUST}" stroke-width="8"/>'
            f'<text x="{bx:.1f}" y="{by + 24:.1f}" text-anchor="middle" font-family="Lato" font-weight="900" font-size="68" fill="{RUST}">?</text></g>'
        )
        o.append(
            f'<g id="{p}-ok{i}" opacity="0"><rect x="{bx - 55:.1f}" y="{by - 38:.1f}" width="110" height="76" rx="28" fill="{SIG}"/>'
            f'<rect x="{bx - 33:.1f}" y="{by - 15:.1f}" width="66" height="9" rx="4" fill="#ffffff"/><rect x="{bx - 33:.1f}" y="{by + 6:.1f}" width="43" height="9" rx="4" fill="#ffffff"/></g>'
        )
    # the crash: each friend's worry beside their name, in a white bubble ringed in rust
    for i, lines_, side in WORRY + FLOOD:
        if not lines_:
            continue
        x0, y0, x1, y1 = worry_box(i, lines_, side)
        g = [f'<g id="{p}-wb{i}" opacity="0"><rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" rx="40" fill="#ffffff" stroke="{RUST}" stroke-width="6"/>']
        for j, t in enumerate(lines_):
            g.append(f'<text x="{x0 + 32:.1f}" y="{y0 + 64 + 64 * j:.1f}" font-family="Lato" font-weight="700" font-size="{WB_FS}" fill="{INK}">{t}</text>')
        g.append("</g>")
        o.append("".join(g))
    # Alex's station, its BB tab, and the crash badge
    o.append(
        f'<g id="{p}-hub" opacity="0"><rect x="{HUB[0] - CAP_W / 2}" y="{HUB[1] - CAP_H / 2}" width="{CAP_W}" height="{CAP_H}" rx="{CAP_H / 2}" fill="#ffffff" stroke="{BTC}" stroke-width="12"/>'
        f'<text x="{HUB[0]}" y="{HUB[1] + 17}" text-anchor="middle" font-family="Lato" font-weight="900" font-size="48" fill="{INK}">{P2N} · Bitcoiner</text></g>'
    )
    o.append(
        f'<g id="{p}-hubmark" opacity="0"><rect x="{HUB[0] - 60}" y="{HUB[1] - 130}" width="120" height="70" rx="18" fill="#ffffff" stroke="{BTC}" stroke-width="8"/>'
        f'<text id="{p}-tabmark" x="{HUB[0]}" y="{HUB[1] - 77}" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="50" fill="{BTC}">BB</text></g>'
    )
    bgx, bgy = HUB[0] + CAP_W / 2 - 20, HUB[1] - 70
    o.append(f'<g id="{p}-badge" opacity="0"><circle cx="{bgx}" cy="{bgy}" r="44" fill="{RUST}" stroke="#ffffff" stroke-width="6"/>')
    for n in range(1, 13):
        o.append(
            f'<text id="{p}-bn{n}" x="{bgx}" y="{bgy + 18}" text-anchor="middle" font-family="Lato" font-weight="900" font-size="50" fill="#ffffff" opacity="0">{n}</text>'
        )
    o.append("</g>")
    # Alex's keys: the stop where Mum's sats are held
    o.append(
        f'<g id="{p}-depot" opacity="0"><circle cx="{KK[0]}" cy="{KK[1]}" r="18" fill="#ffffff" stroke="{BTC}" stroke-width="8"/>'
        f'<text x="{KK[0] - 38}" y="{KK[1] + 14}" text-anchor="end" font-family="Lato" font-weight="800" font-size="40" fill="{INK}" {HALO}>{P2N}\'s keys</text>'
        f'<rect x="1732" y="2146" width="240" height="60" rx="30" fill="{BTC}"/>'
        f'<text x="1852" y="2188" text-anchor="middle" font-family="Lato" font-weight="900" font-size="34" fill="#ffffff">{SATS}</text>'
        f'<text x="1785" y="2252" font-family="Lato" font-weight="700" font-size="30" fill="{INK}" {HALO}>held for Mum, 1:1</text></g>'
    )
    # signs on Mum's line: her message, Bitcoin Buddy's screens, Alex's screen
    for k, (sx, lines_, side, fill, ink, fs, shift) in enumerate(STOP_SIGNS):
        wmax = max(len(t) for t in lines_) * fs * 0.54 + 52
        hgt = len(lines_) * fs * 1.25 + 34
        cx = sx + shift
        if side == "above":
            top = HUB[1] - 46 - hgt
            ly0, ly1 = HUB[1] - 46, HUB[1] - 18
        elif k == 3:
            top = HUB[1] + 96
            ly0, ly1 = HUB[1] + CAP_H / 2, top
        else:
            top = HUB[1] + 46
            ly0, ly1 = HUB[1] + 18, top
        g = [f'<g id="{p}-sign{k}" opacity="0">']
        g.append(f'<line x1="{sx}" y1="{ly0}" x2="{sx}" y2="{ly1}" stroke="{INK}" stroke-width="4"/>')
        g.append(f'<rect x="{cx - wmax / 2:.1f}" y="{top:.1f}" width="{wmax:.1f}" height="{hgt:.1f}" rx="24" fill="{fill}"/>')
        for j, t in enumerate(lines_):
            g.append(f'<text x="{cx:.1f}" y="{top + 17 + fs * 1.25 * (j + 0.78):.1f}" text-anchor="middle" font-family="Lato" font-weight="700" font-size="{fs}" fill="{ink}">{t}</text>')
        g.append("</g>")
        o.append("".join(g))
    # the primer: Alex's message at Mum's station before her first buy, left-aligned like a chat message
    (bx, by, bw, bh), (la, lb) = primer_box()
    g = [f'<g id="{p}-primer" opacity="0">']
    g.append(f'<line x1="{la[0]:.1f}" y1="{la[1]:.1f}" x2="{lb[0]:.1f}" y2="{lb[1]:.1f}" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>')
    g.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="24" fill="{GREY}"/>')
    for j, t in enumerate(PRIMER):
        g.append(f'<text x="{bx + PRIMER_PAD:.1f}" y="{by + 17 + PRIMER_FS * 1.25 * (j + 0.78):.1f}" font-family="Lato" font-weight="700" font-size="{PRIMER_FS}" fill="{INK}">{t}</text>')
    g.append("</g>")
    o.append("".join(g))
    # what a spoke is: a key beside the circle
    o.append(
        f'<g id="{p}-spokelabel" opacity="0"><text x="830" y="2112" text-anchor="end" font-family="Lato" font-weight="800" font-size="52" fill="{SIG}" {HALO}>each blue line:</text>'
        f'<text x="830" y="2176" text-anchor="end" font-family="Lato" font-weight="800" font-size="52" fill="{SIG}" {HALO}>a one-to-one Signal chat</text></g>'
    )
    # the crash: the -50% headline and the shock ring that rolls out of it
    o.append(f'<circle id="{p}-shock" cx="{SHOCK[0]}" cy="{SHOCK[1]}" r="10" fill="none" stroke="{RUST}" stroke-width="60" opacity="0"/>')
    mx, my = SHOCK
    o.append(
        f'<g id="{p}-minus50" opacity="0"><rect x="{mx - 260}" y="{my - 100}" width="520" height="200" rx="100" fill="{RUST}"/>'
        f'<text x="{mx}" y="{my + 53}" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="150" fill="#ffffff">-50%</text></g>'
    )
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- overlay signs (screen space)
SIGNS = [  # a main given as a list breaks onto lines; <o> marks the orange name
    dict(id="s1", tin=0.0, tout=3.1, main="Where is everyone's bitcoin going?", enter="type"),
    dict(id="s2", tin=4.3, tout=9.1, main="If capture wins, people only hold paper bitcoin.", hold=True),
    dict(id="s3", tin=10.7, tout=14.8, main="The tools that resist aren't built for normies."),
    dict(id="s4", tin=16.3, tout=20.55, main="Bitcoiners bring friends in one at a time.", sub=["Bitcoiner: the bitcoin friend.", "Normies: the friends and family they add."]),
    dict(id="s5", tin=20.85, tout=25.0, main=["<o>Bitcoin Buddy</o>", "helps them do it."], sub=["On your own Android phone, in Signal.", "No company in the middle."]),
    dict(id="s6", tin=29.0, tout=36.6, main=f"Mum buys from {P2N}, in their Signal chat."),  # after the primer, so it reads alone
    dict(id="s7", tin=38.7, tout=45.3, main="Custody is a bridge.", sub=[f"{P2N} holds Mum's exact sats until", "she's stacked enough for self-custody."]),
    dict(id="s8", tin=49.0, tout=52.6, main="Now bitcoin crashes.", enter="cut"),
    dict(id="s8b", tin=54.0, tout=60.0, main="Everyone turns to you at once."),
    dict(id="s9", tin=round(SEND + 1.25, 3), tout=round(SEND + 9.2, 3), main="You answer everyone at once.", sub=["Calm words, plain facts."]),
    dict(id="s10", tin=MANY0 + 1.0, tout=MANY0 + 5.9, main="Many small circles. No company in the middle."),
]
# the mainstream headlines: newsprint, a red chyron, an italic question
MSM = [
    ("Bitcoin is dead.", dict(left=820, top=140, rot=-2)),
    ("BITCOIN IS DEAD", dict(left=1050, top=700, rot=1.5)),
    ("Is this the end of bitcoin?", dict(left=980, top=860, rot=-1)),
]
# Alex's announcement, in screen space beside the circle, with a leader to his station
ANN = dict(
    tin=round(SEND + 1.9, 3),
    left=120,
    top=380,
    width=564,
    fs=42,
    lines=["Remember rule one:", "50% drops happen.", "An exchange got hacked,", "not bitcoin.", "Our sats were never paper.", "Good time to stack."],
)
# the winter: once the announcement has been read (21 words, 5.75 s from its last word), its words and the friends'
# replies clear, the box shrinks, and month ten's message takes its place in the same box; SEND2 sends it to everyone
WINTER = round(SEND + 9.85, 3)
ANN2 = dict(
    tin=round(WINTER + 0.55, 3),  # the shrunk box hands over; the marker blurs in
    words=round(WINTER + 0.95, 3),
    tout=round(MANY0 - 0.5, 3),
    marker="Month ten.",
    mk_lh=40,
    lines=["Still down. Same rules.", "I'm here."],
)
# the BB mark lands on the bright track's bar 7 (the repeats included), the name follows, the line two beats later
MARK_AT = round(SEND + SPLICE[2] * LOOP + BAR_LINES[6] - 0.035, 3)
TAG_AT = round(MARK_AT + BAR / 2, 3)
# the end card sits in the open channel between Alex's circle and the interchange, both still in view
CARD = dict(cx=1038, top=330, w=500, h=466, mark=210)
END_NAME = "Bitcoin Buddy"
END_LINES = ["Your bitcoin desk,", "in your Signal chats."]

# ---------------------------------------------------------------- the event list (absolute times)
E = []  # dict(t, dur, sel, frm, to, ease)
POP0 = {"opacity": 0, "scale": 0.4, "transformOrigin": "50% 50%"}
POP1 = {"opacity": 1, "scale": 1, "transformOrigin": "50% 50%"}


def ev(t, dur, sel, frm, to, ease="power3.out"):
    E.append(dict(t=round(t, 3), dur=dur, sel=sel, frm=frm, to=to, ease=ease))


def dash_draw(t, dur, sel, length, ease="power2.out"):
    ev(t, dur, sel, {"attr": {"stroke-dashoffset": round(length + 30, 1)}}, {"attr": {"stroke-dashoffset": 0}}, ease)


# why: the drain switches on line by line, the interchange swells, paper slides out of it
for i in range(len(LINES)):
    ev(0.4 + i * 0.13, 0.25, f"flow{i}", {"opacity": 0}, {"opacity": 1}, "power2.out")
ev(1.9, 0.5, "ix", {"scale": 1, "transformOrigin": "50% 50%"}, {"scale": 1.08, "transformOrigin": "50% 50%"}, "expo.out")
for k, (tx, ty) in enumerate(TK):
    ev(TK_T[k], 0.45, f"tk{k}", {"y": TK_HIDE - ty}, {"y": 0}, "expo.out")
ev(9.2, 1.3, "ix", {"scale": 1.08, "transformOrigin": "50% 50%"}, {"scale": 1, "transformOrigin": "50% 50%"}, "power2.inOut")
# the cypherpunk loop draws as the camera lands, then its stations, crossings and sign
dash_draw(10.2, 0.8, "cy", plen(CY))
for j in range(len(CY_ST)):
    ev(10.9 + 0.15 * j, 0.4, f"cys{j}", POP0, POP1, "expo.out")
for j, (pts, _) in enumerate(CY_CROSS):
    dash_draw(11.2 + 0.15 * j, 0.5, f"cyx{j}", plen(pts))
ev(12.0, 0.5, "cysign", {"opacity": 0}, {"opacity": 1}, "power2.out")
# friend: Alex's station pops on the drop; the ring draws; Mum first, then the rest on the kicks
ev(16.0, 0.45, "hub", {"opacity": 0, "scale": 0.3, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "transformOrigin": "50% 50%"}, "expo.out")
ev(18.45, 1.4, "ring", {"attr": {"stroke-dashoffset": round(2 * math.pi * RING, 1)}}, {"attr": {"stroke-dashoffset": 0}}, "power2.inOut")
ST_T = [19.0] + [20.0 + (i - 1) * 0.1 for i in range(1, 12)]
for i in range(12):
    ev(ST_T[i], 0.4, f"st{i}", POP0, POP1, "expo.out")
ev(21.2, 0.35, "hubmark", {"opacity": 0, "scale": 0.5, "transformOrigin": "50% 100%"}, {"opacity": 1, "scale": 1, "transformOrigin": "50% 100%"}, "expo.out")
for i in range(12):
    dash_draw(21.2 + i * 0.05, 0.5, f"sp{i}", plen(spoke_pts(i)))
ev(21.95, 0.4, "spokelabel", {"opacity": 0}, {"opacity": 1}, "power2.out")
ev(25.0, 0.3, "spokelabel", {"opacity": 1}, {"opacity": 0}, "power2.in")
# buy: Alex's primer unfolds from Mum's station and folds away before her first message
PRIMER_ORG = {"transformOrigin": "100% 100%"}  # the leader's foot on Mum's station
ev(PRIMER_T[0], 0.25, "primer", {"opacity": 0, "scaleY": 0, **PRIMER_ORG}, {"opacity": 1, "scaleY": 1, **PRIMER_ORG}, "expo.out")
ev(PRIMER_T[1], 0.16, "primer", {"opacity": 1, "scaleY": 1, **PRIMER_ORG}, {"opacity": 0, "scaleY": 0, **PRIMER_ORG}, "power2.in")
# the blue car carries Mum's replies down her line; each sign unfolds from its stop
for k in range(3):
    ev(27.4 + k * 0.15, 0.35, f"stop{k}", POP0, POP1, "expo.out")
ev(28.3, 0.3, "car", {"opacity": 0}, {"opacity": 1}, "power2.out")
car_x = STOPS + [CAR_DOCK]
prev = ring_pt(0)[0]
for k, t in enumerate(STOP_T):
    ev(t - 0.7, 0.7, "car", {"x": round(prev - ring_pt(0)[0], 1)}, {"x": round(car_x[k] - ring_pt(0)[0], 1)}, "power2.inOut")
    prev = car_x[k]
for k, t in enumerate(STOP_T):
    org = "50% 100%" if STOP_SIGNS[k][2] == "above" else "50% 0%"
    ev(t + 0.02, 0.3, f"sign{k}", {"opacity": 0, "scaleY": 0, "transformOrigin": org}, {"opacity": 1, "scaleY": 1, "transformOrigin": org}, "expo.out")
    if k:
        ev(t + 0.02, 0.25, f"sign{k - 1}", {"opacity": 1}, {"opacity": 0.5}, "power2.out")
ev(35.9, 0.25, "car", {"opacity": 1}, {"opacity": 0}, "power2.out")
for k in range(4):
    ev(36.45, 0.2, f"sign{k}", {"opacity": 0.5 if k < 3 else 1}, {"opacity": 0}, "power2.in")
for k in range(3):
    ev(36.45, 0.2, f"stop{k}", {"opacity": 1}, {"opacity": 0}, "power2.in")
# the sats leave Alex's station, take the siding and stop at Alex's keys
dash_draw(36.6, 0.4, "siding", math.hypot(KK[0] - J[0], KK[1] - J[1]))
SCAR0 = HUB[0] + 160
ev(36.6, 0.01, "scar", {"opacity": 0}, {"opacity": 1}, "none")
ev(36.6, 0.45, "scar", {"x": 0}, {"x": J[0] - SCAR0}, "power2.in")
ev(37.05, 0.35, "scar", {"x": J[0] - SCAR0, "y": 0}, {"x": KK[0] - SCAR0, "y": KK[1] - HUB[1]}, "power2.out")
ev(37.45, 0.12, "scar", {"opacity": 1}, {"opacity": 0}, "power2.in")
ev(37.4, 0.45, "depot", {"opacity": 0, "scale": 0.6, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "transformOrigin": "50% 50%"}, "expo.out")
# the bridge draws from Alex's keys to Mum's own keys; nothing crosses it yet
ev(39.2, 1.2, "bcr", {"attr": {"width": 0}}, {"attr": {"width": MK[0] - KK[0]}}, "power2.inOut")
ev(40.4, 0.45, "keys", {"opacity": 0, "scale": 0.5, "transformOrigin": "0% 50%"}, {"opacity": 1, "scale": 1, "transformOrigin": "0% 50%"}, "expo.out")
ev(41.0, 0.4, "keyswhen", {"opacity": 0}, {"opacity": 1}, "power2.out")
for nm in ["depot", "siding", "keys", "keyswhen", "bridge"]:
    ev(46.4, 0.4, nm, {"opacity": 1}, {"opacity": 0}, "power2.in")
# crash: the -50% headline lands with the impact and its shock ring reaches every friend
ev(48.98, 0.02, "shock", {"opacity": 0}, {"opacity": 0.95}, "none")
ev(49.0, 2.8, "shock", {"opacity": 0.95, "attr": {"r": 10, "stroke-width": 60}}, {"opacity": 0, "attr": {"r": SHOCK_R, "stroke-width": 8}}, "power1.out")
ev(49.0, 0.35, "minus50", {"opacity": 0, "scale": 1.6, "transformOrigin": "50% 50%"}, {"opacity": 1, "scale": 1, "transformOrigin": "50% 50%"}, "expo.out")
ev(MSM_OUT - 0.1, 0.3, "minus50", {"opacity": 1}, {"opacity": 0}, "power2.in")
for i in range(12):
    x, y = bubble_pt(i)
    dist = math.hypot(x - SHOCK[0], y - SHOCK[1])
    # power1.out radius: r(u) = 10 + (R - 10) * (1 - (1 - u)^2); solve for the arrival
    u = 1 - math.sqrt(max(0.0, 1 - (dist - 10) / (SHOCK_R - 10)))
    ev(49.0 + 2.8 * u, 0.35, f"q{i}", {"opacity": 0, "scale": 0.3, "transformOrigin": "50% 50%"}, POP1, "expo.out")
# every friend turns to Alex: four worries land one at a time, then the rest at once; the badge counts them
WB_ORIGIN = {"left": "100% 50%", "right": "0% 50%", "above": "0% 100%"}
ARRIVALS = []  # when each message reaches Alex's station


def ride_in(i, t0):
    s_b = round(plen(bubble_path(i)), 1)
    ev(t0, 0.01, f"im{i}", {"opacity": 0}, {"opacity": 1}, "none")
    ev(t0, 0.5, f"im{i}", {"attr": {"stroke-dashoffset": -s_b}}, {"attr": {"stroke-dashoffset": 0}}, "power2.in")
    ev(t0 + 0.5, 0.01, f"im{i}", {"opacity": 1}, {"opacity": 0}, "none")
    ARRIVALS.append(round(t0 + 0.5, 3))


for (i, lines_, side), t in zip(WORRY, WORRY_T):
    org = WB_ORIGIN[side]
    ev(t, 0.3, f"wb{i}", {"opacity": 0, "scale": 0.6, "transformOrigin": org}, {"opacity": 1, "scale": 1, "transformOrigin": org}, "expo.out")
    ride_in(i, t + 0.1)
for n, (i, lines_, side) in enumerate(FLOOD):
    t = FLOOD_T0 + n * FLOOD_STEP
    if lines_:
        org = WB_ORIGIN[side]
        ev(t, 0.25, f"wb{i}", {"opacity": 0, "scale": 0.6, "transformOrigin": org}, {"opacity": 1, "scale": 1, "transformOrigin": org}, "expo.out")
    ride_in(i, t + 0.05)
for n, t in enumerate(ARRIVALS):
    if n == 0:
        ev(t, 0.3, "badge", POP0, POP1, "expo.out")
    ev(t, 0.01, f"bn{n + 1}", {"opacity": 0}, {"opacity": 1}, "none")
    if n:
        ev(t, 0.01, f"bn{n}", {"opacity": 1}, {"opacity": 0}, "none")
# story: Alex sends one announcement down every spoke; each question and worry gives way to it
WORRIED = {i for i, lines_, _ in WORRY + FLOOD if lines_}
ev(SEND, 0.25, "badge", {"opacity": 1}, {"opacity": 0}, "power2.in")


def send_all(t, again=False):
    """Alex's station pulses and one message leaves it down all 12 spokes in order, thickening each spoke behind it;
    a reply pops as it reaches each friend. The first send also clears each question and worry."""
    ev(t, 0.1, "hub", {"scale": 1, "transformOrigin": "50% 50%"}, {"scale": 1.12, "transformOrigin": "50% 50%"}, "power2.out")
    ev(t + 0.1, 0.2, "hub", {"scale": 1.12, "transformOrigin": "50% 50%"}, {"scale": 1, "transformOrigin": "50% 50%"}, "power2.inOut")
    for i in range(12):
        t0 = t + i * 0.06
        s_b = round(plen(bubble_path(i)), 1)
        ev(t0, 0.01, f"pl{i}", {"opacity": 0}, {"opacity": 1}, "none")
        ev(t0, 0.5, f"pl{i}", {"attr": {"stroke-dashoffset": 0}}, {"attr": {"stroke-dashoffset": -s_b}}, "power2.out")
        ev(t0 + 0.55, 0.15, f"pl{i}", {"opacity": 1}, {"opacity": 0}, "power2.in")
        if again:  # the first send's wipe faded out: show it again before it redraws
            ev(t0, 0.01, f"sw{i}", {"opacity": 0}, {"opacity": 1}, "none")
        dash_draw(t0, 0.5, f"sw{i}", s_b)
        ev(t0 + 0.9, 0.3, f"sw{i}", {"opacity": 1}, {"opacity": 0}, "power2.in")
        if not again:
            ev(t0 + 0.5, 0.2, f"q{i}", {"opacity": 1}, {"opacity": 0}, "power2.in")
        ev(t0 + 0.55, 0.35, f"ok{i}", POP0, POP1, "expo.out")
        if i in WORRIED and not again:
            ev(t0 + 0.5, 0.25, f"wb{i}", {"opacity": 1}, {"opacity": 0}, "power2.in")


send_all(SEND)
# the winter: the replies clear with the announcement's words; month ten's message goes out the same way
for i in range(12):
    ev(WINTER, 0.25, f"ok{i}", {"opacity": 1}, {"opacity": 0}, "power2.in")
send_all(SEND2, again=True)
# many: the circles land in a wave outward from Alex's; new orange lines reach them from the old network
for k in MANY_ORDER:
    ev(MANY_T[k], 0.4, f"m{k}", {"opacity": 0, "scale": 0.3, "transformOrigin": "50% 50%"}, POP1, "expo.out")
for j, (pts, L, k) in enumerate(BRANCHES):
    dash_draw(MANY_T[k] + 0.3, 0.5, f"br{j}", L)
ev(MARK_AT - 0.7, 0.01, "tabmark", {"opacity": 1}, {"opacity": 0}, "none")  # the mark leaves the tab

# ---------------------------------------------------------------- the camera path (cx, cy, s)
CAM = [  # t0, t1, (cx, cy, s) at t1, ease[, mid key]; the state at t0 is the previous segment's end
    (0.0, 3.0, (3410, 1500, 0.45), "none"),
    (3.0, 4.2, (4450, 1560, 1.0), "power2.inOut"),
    (4.2, 9.2, (4450, 1560, 1.0), "none"),
    (9.2, 10.5, (700, 520, 1.18), "hop", dict(t=9.85, cy=1215, s=0.45)),  # out over both places, then in
    (10.5, 14.9, (700, 520, 1.18), "none"),
    (14.9, 16.0, (1700, 1900, 0.55), "power2.inOut"),  # Alex's station appears in a quiet district of the map
    (16.0, 18.4, (1700, 1900, 0.55), "none"),
    (18.4, 19.6, (1133, 1810, 0.58), "power2.inOut"),
    (19.6, 25.0, (1133, 1810, 0.58), "none"),
    (25.0, 26.0, (1720, 1990, 1.3), "power2.inOut"),
    (26.0, 37.6, (1720, 1990, 1.3), "none"),
    (37.6, 38.6, (2045, 2030, 1.1), "power2.inOut"),
    (38.6, 44.0, (2045, 2030, 1.1), "none"),
    (44.0, 48.0, (2756, 1800, 0.43), "power2.inOut"),
    (48.0, 52.9, (2756, 1800, 0.43), "none"),
    (52.9, 53.9, (1133, 1810, 0.58), "power2.inOut"),
    (53.9, MANY0, (1133, 1810, 0.58), "none"),
    (MANY0, MANY0 + 4.6, (2880, 1620, 0.3334), "power2.inOut"),
    (MANY0 + 4.6, TOTAL, (2880, 1620, 0.3334), "none"),
]
CAM0 = (3410, 1500, 0.45)


def cam_at(t):
    prev = CAM0
    for seg in CAM:
        t0, t1, st, ease = seg[:4]
        if t <= t0:
            return prev
        if t < t1:
            if ease != "none":
                raise ValueError(f"seam inside an eased camera move at {t}")
            u = (t - t0) / (t1 - t0)
            return tuple(prev[i] + (st[i] - prev[i]) * u for i in range(2)) + (math.exp(math.log(prev[2]) + (math.log(st[2]) - math.log(prev[2])) * u),)
        prev = st
    return prev


def to_screen(pt, cam):
    return (960 + (pt[0] - cam[0]) * cam[2], 540 + (pt[1] - cam[1]) * cam[2])


EASES = {"none": lambda u: u, "power2.inOut": lambda u: 4 * u**3 if u < 0.5 else 1 - (2 - 2 * u) ** 3 / 2}


def cam_eased(t):
    """The camera as the scene's GSAP tweens play it, eased moves included: cx, cy and ln(s) follow the ease."""
    prev = CAM0
    for seg in CAM:
        t0, t1, st, ease = seg[:4]
        if t <= t0:
            return prev
        if t < t1:
            u = EASES[ease]((t - t0) / (t1 - t0))
            return tuple(prev[i] + (st[i] - prev[i]) * u for i in range(2)) + (math.exp(math.log(prev[2]) + (math.log(st[2]) - math.log(prev[2])) * u),)
        prev = st
    return prev


S10 = next(s for s in SIGNS if s["id"] == "s10")
S10_SCREEN = (120, 96, 1500, 222)  # the finale's title sign on screen: left 120, top 96, one line; its right end measured from the frames


def label_in_frame(j):
    """The first frame time, from its circle's landing, when label j (ink and halo) is wholly on screen and 10 px clear of the title sign."""
    name, city, x, y, r, side, box = NAMED[j]
    desc = 0.21 * CITY_FS if any(ch in "gjpqy" for ch in city) else 0
    ink = (box[0] - 12, y + NAME_BASE - 0.75 * LAB_FS - 12, box[2] + 12, y + CITY_BASE + desc + 12)  # the name's caps to the city's descenders
    t = MANY_T[j] + 0.15
    while t < TOTAL:
        cam = cam_eased(t)
        (ax, ay), (bx, by) = to_screen(ink[:2], cam), to_screen(ink[2:], cam)
        clear_of_sign = not S10["tin"] <= t < S10["tout"] or boxes_gap((ax, ay, bx, by), S10_SCREEN) >= 10
        if ax >= 0 and ay >= 0 and bx <= 1920 and by <= 1080 and clear_of_sign:
            return round(t, 3)
        t = (math.floor(t * 30 + 1e-6) + 1) / 30
    raise ValueError(f"{name} is never wholly in frame")


LABEL_T = [label_in_frame(j) for j in range(len(NAMED))]
for j, c in enumerate(NAMED):  # many: each name and city land just after their circle, once wholly in frame
    dx = -30 if c[5] == "right" else 30
    ev(LABEL_T[j], 0.4, f"cl{j}", {"opacity": 0, "x": dx}, {"opacity": 1, "x": 0}, "power3.out")


# ---------------------------------------------------------------- flows: white beads streaming to the interchange
FLOW_SPEED = 150  # world units a second


def flow_offset(t):
    return round(-FLOW_SPEED * t, 1)


# ---------------------------------------------------------------- scene writer
CSS = """
#root { position: absolute; inset: 0; overflow: hidden; background: #ffffff; }
#P-world { position: absolute; left: 0; top: 0; width: 5760px; height: 3240px; transform-origin: 0 0; }
.P-sign { position: absolute; left: 120px; top: 96px; max-width: 1680px; background: #1b1b1f; border-radius: 14px; padding: 24px 38px 28px; }
.P-sign .main { font-family: "Oswald"; font-weight: 600; font-size: 66px; line-height: 1.12; color: #ffffff; letter-spacing: 0.005em; }
.P-sign .sub { margin-top: 12px; font-family: "Lato"; font-weight: 700; font-size: 36px; line-height: 1.25; color: #d5d8dc; }
.P-sign .w { display: inline-block; }
.P-sign .main .o { color: #f7931a; }
.P-msm { position: absolute; white-space: nowrap; }
#P-msm0 { background: #ffffff; border: 4px solid #111111; padding: 8px 34px 20px; font-family: "Playfair Display"; font-weight: 900; font-size: 104px; line-height: 1.05; color: #111111; }
#P-msm1 { background: #c8102e; padding: 14px 30px 16px; font-family: "Archivo Black"; font-size: 60px; line-height: 1; color: #ffffff; letter-spacing: 0.01em; }
#P-msm1k { position: absolute; left: 24px; top: -46px; padding: 6px 12px; background: #111111; font-family: "Archivo Black"; font-size: 28px; line-height: 1; color: #ffffff; letter-spacing: 0.04em; }
#P-msm2 { background: #ffffff; border: 4px solid #111111; padding: 8px 30px 16px; font-family: "Playfair Display"; font-style: italic; font-weight: 700; font-size: 66px; line-height: 1.1; color: #111111; }
#P-name { position: absolute; text-align: center; font-family: "Oswald"; font-weight: 600; font-size: 70px; line-height: 80px; color: #ffffff; white-space: nowrap; }
#P-name .w { display: inline-block; }
#P-ann, #P-ann2 { position: absolute; background: #e9e9eb; border-radius: 34px; padding: 20px 28px 24px; font-family: "Lato"; font-weight: 700; font-size: 42px; line-height: 1.25; color: #1b1b1f; white-space: nowrap; }
#P-ann .w, #P-ann2 .w { display: inline-block; }
#P-ann2 .mk { font-family: "Lato"; font-weight: 800; font-size: 30px; line-height: 40px; color: #5d6d7e; }
#P-lead { position: absolute; overflow: visible; }
#P-plate { position: absolute; background: #1b1b1f; border-radius: 28px; }
#P-mark { position: absolute; width: 400px; height: 220px; font-family: "Oswald"; font-weight: 700; font-size: 210px; line-height: 220px; text-align: center; color: #f7931a; }
#P-markline { position: absolute; text-align: center; font-family: "Lato"; font-weight: 800; font-size: 40px; line-height: 48px; color: #ffffff; white-space: nowrap; }
#P-markline .w { display: inline-block; }
"""


def js_obj(d):
    return json.dumps(d)


def flat(d):
    out = {}
    for k, v in d.items():
        if k == "attr":
            for ak, av in v.items():
                out[("attr", ak)] = av
        else:
            out[(k,)] = v
    return out


def unflat(f):
    d = {}
    for k, v in f.items():
        if k[0] == "attr" and len(k) == 2:
            d.setdefault("attr", {})[k[1]] = v
        else:
            d[k[0]] = v
    return d


def words(text):
    """One span a word; words inside <o>...</o> take the orange accent."""
    out, orange = [], False
    for w in text.split(" "):
        if w.startswith("<o>"):
            w, orange = w[3:], True
        end = w.endswith("</o>")
        if end:
            w = w[:-4]
        out.append(f'<span class="w{" o" if orange else ""}">{w}</span>')
        if end:
            orange = False
    return " ".join(out)


def scene_html(sid, s0, s1):
    svg = world_svg(sid)
    p = sid
    T = []  # timeline statements

    def local(t):
        return round(t - s0, 3)

    def tween(sel, frm, to, dur, ease, t):
        to = dict(to, duration=round(dur, 3), ease=ease, immediateRender=False)
        T.append(f"tl.fromTo({js_obj(sel)}, {js_obj(frm)}, {js_obj(to)}, {local(t)});")

    # events: one initial set per element, then the in-scene tweens
    init, first = {}, {}
    order = sorted(E, key=lambda e: e["t"])
    for e in order:
        t, t_end = e["t"], e["t"] + e["dur"]
        if t < s0 < t_end - 1e-9:
            raise ValueError(f"event {e['sel']} at {t} crosses the seam {s0}")
        if t < s1 < t_end - 1e-9:
            raise ValueError(f"event {e['sel']} at {t} crosses the seam {s1}")
        fr, to = flat(e["frm"]), flat(e["to"])
        if t_end <= s0 + 1e-9:
            init.setdefault(e["sel"], {}).update(to)
        else:
            for k, v in fr.items():
                if k not in init.get(e["sel"], {}) and k not in first.get(e["sel"], {}):
                    first.setdefault(e["sel"], {})[k] = v
    for sel_ in sorted(set(init) | set(first)):
        st = dict(first.get(sel_, {}))
        st.update(init.get(sel_, {}))
        T.append(f"gsap.set({js_obj('#' + p + '-' + sel_)}, {js_obj(unflat(st))});")
    for e in order:
        if s0 <= e["t"] < s1:
            tween("#" + p + "-" + e["sel"], e["frm"], e["to"], e["dur"], e["ease"], e["t"])
    # flows
    for i in range(len(LINES)):
        T.append(
            f'tl.fromTo("#{p}-flow{i}", {{attr: {{"stroke-dashoffset": {flow_offset(s0)}}}}}, {{attr: {{"stroke-dashoffset": {flow_offset(s1)}}}, duration: {round(s1 - s0, 3)}, ease: "none"}}, 0);'
        )
    # camera
    c0 = cam_at(s0)
    T.append(f"const cam = {{cx: {c0[0]:.2f}, cy: {c0[1]:.2f}, ls: {math.log(c0[2]):.6f}}};")
    T.append(
        f'const world = document.getElementById("{p}-world");\n'
        "function applyCam() { const s = Math.exp(cam.ls); world.style.transform = `translate(${(960 - cam.cx * s).toFixed(2)}px, ${(540 - cam.cy * s).toFixed(2)}px) scale(${s.toFixed(5)})`; }\n"
        "applyCam();"
    )

    def cam_tween(frm, to, t, dur, ease):
        fa = {k: (round(v, 2) if k != "ls" else round(v, 6)) for k, v in frm.items()}
        fb = {k: (round(v, 2) if k != "ls" else round(v, 6)) for k, v in to.items()}
        fb.update(duration=round(dur, 3), ease=ease, immediateRender=False)
        T.append(f"tl.fromTo(cam, {js_obj(fa)}, {js_obj(fb)[:-1]}, \"onUpdate\": applyCam}}, {local(t)});")

    prev = CAM0
    for seg in CAM:
        t0, t1, st, ease = seg[:4]
        a, b = max(t0, s0), min(t1, s1)
        if b > a:
            if ease != "none" and (t0 < s0 or t1 > s1):
                raise ValueError(f"eased camera move {t0}-{t1} crosses a seam")
            if ease == "hop":
                mid = seg[4]
                tm = mid["t"]
                cam_tween({"cx": prev[0]}, {"cx": st[0]}, t0, t1 - t0, "power2.inOut")
                cam_tween({"cy": prev[1]}, {"cy": mid["cy"]}, t0, tm - t0, "sine.inOut")
                cam_tween({"cy": mid["cy"]}, {"cy": st[1]}, tm, t1 - tm, "sine.inOut")
                cam_tween({"ls": math.log(prev[2])}, {"ls": math.log(mid["s"])}, t0, tm - t0, "sine.inOut")
                cam_tween({"ls": math.log(mid["s"])}, {"ls": math.log(st[2])}, tm, t1 - tm, "sine.inOut")
            else:
                fa = cam_at(a) if ease == "none" else prev
                fb = cam_at(b) if ease == "none" else st
                cam_tween({"cx": fa[0], "cy": fa[1], "ls": math.log(fa[2])}, {"cx": fb[0], "cy": fb[1], "ls": math.log(fb[2])}, a, b - a, ease)
        prev = st
    # signs
    html = []
    for sg in SIGNS:
        sid2, tin, tout = sg["id"], sg["tin"], sg["tout"]
        if tout <= s0 or tin >= s1:
            continue
        if tin < s0 or tout + 0.2 > s1:
            raise ValueError(f"sign {sid2} crosses a seam")
        sel = f"#{p}-{sid2}"
        subhtml = f'<div class="sub">{"<br>".join(sg["sub"])}</div>' if sg.get("sub") else ""
        hold = " data-hold" if sg.get("hold") else ""
        main = sg["main"] if isinstance(sg["main"], list) else [sg["main"]]
        html.append(f'<div id="{p}-{sid2}" class="{p}-sign"{hold}><div class="main">{"<br>".join(words(t) for t in main)}</div>{subhtml}</div>')
        enter = sg.get("enter", "blur")
        if enter == "type":  # the first word is on frame 0, the rest type in like a station sign
            T.append(f'gsap.set("{sel} .w:not(:first-child)", {{opacity: 0}});')
            T.append(f'tl.fromTo("{sel} .w:not(:first-child)", {{opacity: 0}}, {{opacity: 1, duration: 0.05, stagger: 0.25, ease: "none", immediateRender: false}}, {local(tin + 0.3)});')
        elif enter == "cut":  # cuts in on the impact with a small shake
            T.append(f'gsap.set("{sel}", {{opacity: 0}});')
            tween(sel, {"opacity": 0}, {"opacity": 1}, 0.01, "none", tin)
            tween(sel, {"x": -14}, {"x": 0}, 0.4, "elastic.out(1, 0.35)", tin)
        else:
            T.append(f'gsap.set("{sel}", {{opacity: 0}});')
            tween(sel, {"opacity": 0, "filter": "blur(8px)"}, {"opacity": 1, "filter": "blur(0px)"}, 0.2, "power2.out", tin)
            T.append(f'tl.fromTo("{sel} .main .w", {{opacity: 0.25}}, {{opacity: 1, duration: 0.12, stagger: 0.06, ease: "power1.out", immediateRender: false}}, {local(tin)});')
        if sg.get("sub"):
            T.append(f'gsap.set("{sel} .sub", {{opacity: 0}});')
            tween(f"{sel} .sub", {"opacity": 0}, {"opacity": 1}, 0.25, "power2.out", tin + 0.5)
        tween(sel, {"opacity": 1, "filter": "blur(0px)"}, {"opacity": 0, "filter": "blur(8px)"}, 0.2, "power3.in", tout)
    # the mainstream headlines pile up over the map after the -50%, then clear before the push in
    if s0 <= MSM_T[0] < s1:
        for k, (text, pos) in enumerate(MSM):
            inner = f'<div id="{p}-msm1k">BREAKING</div>{text}' if k == 1 else text
            html.append(f'<div id="{p}-msm{k}" class="{p}-msm" style="left: {pos["left"]}px; top: {pos["top"]}px;" data-hold>{inner}</div>')
            sel = f"#{p}-msm{k}"
            T.append(f'gsap.set("{sel}", {{opacity: 0, rotation: {pos["rot"]}}});')
            tween(sel, {"opacity": 0, "scale": 1.3, "rotation": pos["rot"]}, {"opacity": 1, "scale": 1, "rotation": pos["rot"]}, 0.22, "expo.out", MSM_T[k])
            tween(sel, {"opacity": 1, "filter": "blur(0px)"}, {"opacity": 0, "filter": "blur(8px)"}, 0.2, "power3.in", MSM_OUT)
    # Alex's announcement beside the circle, with a leader to his station; in the winter its words clear and the box
    # shrinks to month ten's message, which takes its place in the same frame
    if s0 <= ANN["tin"] < s1:
        if not ANN["tin"] < WINTER < ANN2["tin"] < ANN2["words"] < ANN2["tout"] or ANN2["tout"] + 0.3 > s1 - 0.1:
            raise ValueError("the announcement boxes run out of order or cross a seam")
        cam = cam_at(ANN["tin"])
        lh = ANN["fs"] * 1.25
        h = 20 + 24 + len(ANN["lines"]) * lh
        h2 = 20 + 24 + ANN2["mk_lh"] + len(ANN2["lines"]) * lh
        x0, y0 = ANN["left"] + ANN["width"], ANN["top"] + 20 + lh * 1.5
        if y0 > ANN["top"] + h2 - 34:
            raise ValueError("the leader would leave month ten's shorter box")
        cl = to_screen((HUB[0] - CAP_W / 2 + CAP_H / 2, HUB[1]), cam)
        rr = CAP_H / 2 * cam[2]
        x1, y1 = cl[0] - rr * 0.72, cl[1] - rr * 0.72
        lx, ly = x0 - 4, min(y0, y1) - 4
        lw, lh = x1 - x0 + 8, abs(y1 - y0) + 8
        html.append(
            f'<svg id="{p}-lead" width="{lw:.0f}" height="{lh:.0f}" viewBox="{lx:.1f} {ly:.1f} {lw:.1f} {lh:.1f}" style="left: {lx:.0f}px; top: {ly:.0f}px;" data-hold>'
            f'<path d="M {x0:.1f} {y0:.1f} L {x1:.1f} {y1:.1f}" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/></svg>'
        )
        lines_html = "".join(f"<div>{words(t)}</div>" for t in ANN["lines"])
        html.append(f'<div id="{p}-ann" style="left: {ANN["left"]}px; top: {ANN["top"]}px; width: {ANN["width"]}px; height: {h}px;" data-hold>{lines_html}</div>')
        lines_html = "".join(f"<div>{words(t)}</div>" for t in ANN2["lines"])
        html.append(
            f'<div id="{p}-ann2" style="left: {ANN["left"]}px; top: {ANN["top"]}px; width: {ANN["width"]}px; height: {h2}px;" data-hold><div class="mk">{ANN2["marker"]}</div>{lines_html}</div>'
        )
        for sel in (f"#{p}-ann", f"#{p}-lead"):
            T.append(f'gsap.set("{sel}", {{opacity: 0}});')
            tween(sel, {"opacity": 0}, {"opacity": 1}, 0.2, "power2.out", ANN["tin"])
        T.append(f'gsap.set("#{p}-ann .w", {{opacity: 0}});')
        T.append(
            f'tl.fromTo("#{p}-ann .w", {{opacity: 0, filter: "blur(6px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.18, stagger: 0.1, ease: "power2.out", immediateRender: false}}, {local(ANN["tin"])});'
        )
        # the winter: the words clear, the plate shrinks to the second box's height, and the second box (the same
        # plate) takes over; its marker blurs in, then its words
        tween(f"#{p}-ann .w", {"opacity": 1, "filter": "blur(0px)"}, {"opacity": 0, "filter": "blur(6px)"}, 0.25, "power2.in", WINTER)
        clip0, clip1 = "inset(0px 0px 0px 0px round 34px)", f"inset(0px 0px {num(h - h2)}px 0px round 34px)"  # GSAP steps on "170.0px"
        T.append(f'gsap.set("#{p}-ann", {{clipPath: "{clip0}"}});')
        tween(f"#{p}-ann", {"clipPath": clip0}, {"clipPath": clip1}, ANN2["tin"] - WINTER - 0.25, "power2.inOut", WINTER + 0.25)
        tween(f"#{p}-ann", {"opacity": 1}, {"opacity": 0}, 0.01, "none", ANN2["tin"])
        for sel in (f"#{p}-ann2", f"#{p}-ann2 .mk", f"#{p}-ann2 .w"):
            T.append(f'gsap.set("{sel}", {{opacity: 0}});')
        tween(f"#{p}-ann2", {"opacity": 0}, {"opacity": 1}, 0.01, "none", ANN2["tin"])
        tween(f"#{p}-ann2 .mk", {"opacity": 0, "filter": "blur(6px)"}, {"opacity": 1, "filter": "blur(0px)"}, 0.2, "power2.out", ANN2["tin"])
        T.append(
            f'tl.fromTo("#{p}-ann2 .w", {{opacity: 0, filter: "blur(6px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.18, stagger: 0.1, ease: "power2.out", immediateRender: false}}, {local(ANN2["words"])});'
        )
        for sel in (f"#{p}-ann2", f"#{p}-lead"):
            tween(sel, {"opacity": 1}, {"opacity": 0}, 0.3, "power2.in", ANN2["tout"])
    # the end card: the BB mark is carried out of Alex's tab onto an ink plate, then the name and the line
    if s0 <= MARK_AT < s1:
        cam = cam_at(MARK_AT - 0.7)
        tab = to_screen((HUB[0], HUB[1] - 95), cam)
        k0 = 50 * cam[2] / CARD["mark"]
        px, py = CARD["cx"] - CARD["w"] / 2, CARD["top"]
        mc = (CARD["cx"], py + 26 + 110)  # the mark's centre
        html.append(f'<div id="{p}-plate" style="left: {px:.0f}px; top: {py:.0f}px; width: {CARD["w"]}px; height: {CARD["h"]}px;" data-hold></div>')
        html.append(f'<div id="{p}-mark" style="left: {mc[0] - 200:.0f}px; top: {mc[1] - 110:.0f}px;" data-hold>BB</div>')
        html.append(f'<div id="{p}-name" style="left: {px:.0f}px; top: {mc[1] + 116:.0f}px; width: {CARD["w"]}px;" data-hold>{words(END_NAME)}</div>')
        lines_html = "".join(f"<div>{words(t)}</div>" for t in END_LINES)
        html.append(f'<div id="{p}-markline" style="left: {px:.0f}px; top: {mc[1] + 208:.0f}px; width: {CARD["w"]}px;" data-hold>{lines_html}</div>')
        for sel in (f"#{p}-plate", f"#{p}-mark", f"#{p}-name .w", f"#{p}-markline .w"):
            T.append(f'gsap.set("{sel}", {{opacity: 0}});')
        T.append(
            f'tl.fromTo("#{p}-name .w", {{opacity: 0, filter: "blur(6px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.2, stagger: 0.1, ease: "power2.out", immediateRender: false}}, {local(MARK_AT + 0.1)});'
        )
        tween(f"#{p}-mark", {"opacity": 0}, {"opacity": 1}, 0.01, "none", MARK_AT - 0.7)
        tween(
            f"#{p}-mark",
            {"x": round(tab[0] - mc[0], 1), "y": round(tab[1] - mc[1], 1), "scale": round(k0, 4), "transformOrigin": "50% 50%"},
            {"x": 0, "y": 0, "scale": 1, "transformOrigin": "50% 50%"},
            0.7,
            "power3.inOut",
            MARK_AT - 0.7,
        )
        tween(f"#{p}-plate", {"opacity": 0}, {"opacity": 1}, 0.2, "power2.out", MARK_AT - 0.2)
        T.append(
            f'tl.fromTo("#{p}-markline .w", {{opacity: 0, filter: "blur(6px)"}}, {{opacity: 1, filter: "blur(0px)", duration: 0.18, stagger: 0.08, ease: "power2.out", immediateRender: false}}, {local(TAG_AT)});'
        )
    css = CSS.replace("P-", f"{p}-")
    body = "\n".join(T)
    return f"""<!doctype html>
<html>
  <head>
    <meta charset="UTF-8" />
  </head>
  <body>
    <template>
      <style>{css}</style>
      <div id="root" data-composition-id="{p}" data-width="1920" data-height="1080">
        <div id="{p}-world" data-layout-ignore>
{svg}
        </div>
        {''.join(html)}
      </div>
      <script>
        (function () {{
          const tl = gsap.timeline({{ paused: true }});
{body}
          window.__timelines["{p}"] = tl;
        }})();
      </script>
    </template>
  </body>
</html>
"""


# ---------------------------------------------------------------- sound: music beds and effects, written into index.html
MUSIC = [  # id, file, start, duration, media start, volume, fade in, fade out
    ("pulse-a", "pulse.wav", 0, 30, 0, 0.8, None, None),
    ("pulse-b", "pulse.wav", 30, 14, 16.005, 0.8, None, None),
    ("pulse-c", "pulse.wav", 44, 4.2, 16.005, 0.8, None, 0.8),
    ("tension", "tension.wav", 47.8, STORY0 + 0.4 - 47.8, 11.3, 0.5, 0.4, 0.5),
    ("bright-a", "bright.wav", SEND, SPLICE[0], 0, 0.7, None, None),
] + [  # each repeat starts just before the bar 3 downbeat; the last one plays on to the end and fades over the last second
    (f"bright-{'bcdefgh'[r]}", "bright.wav", SEND + SPLICE[0] + r * LOOP, LOOP if r < SPLICE[2] - 1 else TOTAL - SEND - SPLICE[0] - r * LOOP, SPLICE[1], 0.7, None, None if r < SPLICE[2] - 1 else 1.0)
    for r in range(SPLICE[2])
]
MUSIC_TRACK = {"tension": 11}
FX = {  # file, peak (measured), clip length, volume
    "air": ("whoosh-air.mp3", 0.613, 1.423, 0.65),
    "pop": ("pop.mp3", 0.12, 0.72, 0.7),
    "click": ("click-soft.mp3", 0.073, 0.366, 1.0),
    "whoosh": ("whoosh.mp3", 0.162, 0.575, 0.55),
    "impact": ("impact.mp3", 0.073, 2.116, 0.6),
    "ping": ("notification.mp3", 0.229, 2.4, 0.45),
    "riser": ("riser.mp3", 3.472, 4.6, 0.42),
}
FRAME = 1 / 30
# (effect, start) where the cue was already placed by hand, or (effect, picture time) to place it so its
# peak lands one frame after its picture: start = picture + 1/30 - peak
CUES = [
    ("air", dict(start=3.020)), ("pop", dict(start=4.413)), ("pop", dict(start=6.413)), ("pop", dict(start=8.413)),
    ("air", dict(start=9.270)), ("click", dict(start=10.860)), ("whoosh", dict(start=15.321)), ("pop", dict(start=15.913)),
    ("pop", dict(start=18.913)), ("pop", dict(start=19.913)), ("pop", dict(start=20.413)), ("pop", dict(start=28.933)),
    ("pop", dict(start=31.133)), ("pop", dict(start=33.333)), ("click", dict(start=35.180)), ("pop", dict(start=37.313)),
    ("pop", dict(start=40.313)), ("air", dict(start=45.420)), ("impact", dict(start=48.960)),
    ("whoosh", dict(pic=MSM_T[0], vol=0.5)), ("click", dict(pic=MSM_T[1])), ("click", dict(pic=MSM_T[2])),  # the headlines
    ("whoosh", dict(pic=53.4)),  # the push into the circle
    *[("pop", dict(pic=t + 0.02)) for t in WORRY_T],  # each worry lands
    ("ping", dict(pic=ARRIVALS[0])),  # the first one reaches Alex
    ("riser", dict(pic=SEND)),  # crests on the send
    ("pop", dict(pic=SEND + 0.55)), ("pop", dict(pic=SEND + 0.85)), ("pop", dict(pic=SEND + 1.21)),  # the replies land
    ("pop", dict(pic=PRIMER_T[0])),  # the primer unfolds at Mum's station
    ("air", dict(pic=SEND2, vol=0.5)),  # a soft swell into month ten's send, where the first send has the riser
    ("pop", dict(pic=SEND2 + 0.55)), ("pop", dict(pic=SEND2 + 0.85)), ("pop", dict(pic=SEND2 + 1.21)),  # month ten's replies land
    ("whoosh", dict(pic=MARK_AT - 0.35, vol=0.45)),  # the mark in flight
]


def num(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def index_html():
    rows = []
    for sid, s0, s1 in SCENES:
        rows.append(
            f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{num(s0)}" data-duration="{num(s1 - s0)}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>'
        )
    rows.append("")
    rows.append(f"      <!-- music: the pulse drops at 16.0 s on {P2N}'s station; tension under the crash; bright from the send, bars 3 and 4 repeated twice, fading out to the last frame -->")
    for mid, src, st, dur, ms, vol, fi, fo in MUSIC:
        fades = (f' data-fade-in="{num(fi)}"' if fi else "") + (f' data-fade-out="{num(fo)}"' if fo else "")
        rows.append(
            f'      <audio id="{mid}" class="clip" src="assets/audio/{src}" data-start="{num(st)}" data-duration="{num(dur)}" data-media-start="{num(ms)}" data-volume="{num(vol)}"{fades} data-track-index="{MUSIC_TRACK.get(mid, 10)}"></audio>'
        )
    rows.append("")
    rows.append("      <!-- effects: each starts so its peak lands one frame after its picture (start = picture + 1/30 - peak) -->")
    lanes = {}  # track -> end of its last clip
    placed = []
    for name, spec in CUES:
        src, peak, dur, vol = FX[name]
        st = spec["start"] if "start" in spec else round(spec["pic"] + FRAME - peak, 3)
        placed.append((st, name, src, dur, spec.get("vol", vol)))
    for k, (st, name, src, dur, vol) in enumerate(sorted(placed)):
        track = next(t for t in range(12, 40) if lanes.get(t, -1) <= st)
        lanes[track] = st + dur
        rows.append(
            f'      <audio id="sfx-{k:02d}-{name}" class="clip" src="assets/sfx/{src}" data-start="{st:.3f}" data-duration="{num(dur)}" data-volume="{num(vol)}" data-track-index="{track}"></audio>'
        )
    body = "\n".join(rows)
    return f"""<!doctype html>
<html lang="en" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #ffffff; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{num(TOTAL)}" data-width="1920" data-height="1080">
      <!-- scenes: one transit-map world sliced by build/map.py; edit the generator, not these files -->
{body}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


def main():
    for sid, s0, s1 in SCENES:
        html = scene_html(sid, s0, s1)
        open(os.path.join(ROOT, "compositions", f"{sid}.html"), "w").write(html)
        print(sid, len(html))
    open(os.path.join(ROOT, "index.html"), "w").write(index_html())
    print("index.html", TOTAL)


if __name__ == "__main__":
    main()
