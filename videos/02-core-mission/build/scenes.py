#!/usr/bin/env python3
"""Scene generator for Bitcoin Buddy 02-core-mission (85.0s, 1080x1080 square).

Hybrid aesthetic:
  - Scenes 01-02 (0..31s): dark charcoal ground (#141417), bold white + orange typography
  - Scene 03 (31..45s): radial orange-to-white dawn wipe into editorial white (#ffffff)
  - Scenes 04-05 (45..68.2s): bright editorial white — playbook, growing understanding, and -70% crash test
  - Scene 06 (68.2..78.7s): editorial white manifesto -> dark ink honey badger rally slide
  - Scene 07 (78.7..85.0s): bright editorial white with dark ink BB end card

Edit this script, not index.html or compositions/*.html.
Run: python3 build/scenes.py
"""
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMP_DIR = os.path.join(ROOT, "compositions")

SIZE = 1080
TOTAL = 85.0
FRAME = 1.0 / 30.0

# Palette
DARK = "#141417"
DARK_CARD = "#1d1d22"
DARK_BORDER = "#2e2e36"
WHITE = "#ffffff"
INK = "#1b1b1f"
BTC = "#f7931a"
BTC_LIGHT_BG = "#c76800"  # >= 3.8:1 contrast on white for WCAG AA large text
BTC_DEEP = "#b85d00"
SIG = "#2c6bed"
RED = "#d93829"
RED_BRIGHT = "#e8534a"
GREEN = "#1e8755"
SLATE_LIGHT = "#b8c0cc"
SLATE_DARK = "#4b5563"
GREY_FILL = "#ededf0"

SCENES = [
    ("gap", 0.0, 10.5),
    ("pitch", 10.5, 31.0),
    ("proof", 31.0, 45.0),
    ("playbook", 45.0, 59.8),
    ("test", 59.8, 68.2),
    ("rally", 68.2, 78.7),
    ("end", 78.7, 85.0),
]


def num(v):
    return f"{v:.3f}".rstrip("0").rstrip(".")


def wrap_scene(cid, css, body_html, js_lines):
    js = "\n          ".join(js_lines)
    return f"""<!doctype html>
<html>
  <head>
    <meta charset="UTF-8" />
  </head>
  <body>
    <template>
      <style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
#root {{ position: absolute; inset: 0; width: 1080px; height: 1080px; overflow: hidden; font-family: "Lato", sans-serif; }}
.stage {{ position: absolute; inset: 0; width: 1080px; height: 1080px; }}
.hdr {{ position: absolute; left: 68px; right: 68px; top: 68px; }}
.h1 {{ font-family: "Oswald", sans-serif; font-weight: 700; font-size: 62px; line-height: 1.1; letter-spacing: 0.005em; }}
.sub {{ margin-top: 14px; font-family: "Lato", sans-serif; font-weight: 700; font-size: 32px; line-height: 1.28; }}
.o {{ color: {BTC}; }}
.ol {{ color: {BTC_LIGHT_BG}; }}
.r {{ color: {RED_BRIGHT}; }}
{css}
      </style>
      <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1080">
{body_html}
      </div>
      <script>
        (function () {{
          const tl = gsap.timeline({{ paused: true }});
          {js}
          window.__timelines["{cid}"] = tl;
        }})();
      </script>
    </template>
  </body>
</html>
"""


def dot_grid_svg(color, spacing=48, r=1.8, pid="dots"):
    return (
        f'<defs><pattern id="{pid}" width="{spacing}" height="{spacing}" patternUnits="userSpaceOnUse">'
        f'<circle cx="{spacing/2}" cy="{spacing/2}" r="{r}" fill="{color}"/>'
        f'</pattern></defs>'
        f'<rect width="1080" height="1080" fill="url(#{pid})"/>'
    )


def person_svg(gid, cx, cy, scale=1.0, shirt=BTC, head="#4b5059", opacity=1.0):
    """Minimalist editorial shoulder+head silhouette inspired by assets/post-01-pitch.jpg."""
    return (
        f'<g id="{gid}" transform="translate({cx},{cy}) scale({scale})" opacity="{opacity}">'
        f'<circle cx="0" cy="-42" r="24" fill="{head}"/>'
        f'<path d="M -44 38 C -44 -2, -26 -14, 0 -14 C 26 -14, 44 -2, 44 38 Z" fill="{shirt}"/>'
        f'</g>'
    )


# ---------------------------------------------------------------- Scene 01: The gap (0..10.5s, Dark)
def build_01_gap():
    p = "g"
    ex_cx, ex_cy = 540, 610
    funnel_starts = [
        (60, 360), (240, 320), (840, 320), (1020, 360),
        (60, 860), (240, 960), (840, 960), (1020, 860),
    ]
    funnels_svg = []
    for k, (sx, sy) in enumerate(funnel_starts):
        L = math.hypot(ex_cx - sx, ex_cy - sy)
        funnels_svg.append(
            f'<line id="{p}-fl{k}" x1="{sx}" y1="{sy}" x2="{ex_cx}" y2="{ex_cy}" '
            f'stroke="#3d424d" stroke-width="6" stroke-dasharray="{L:.1f}" stroke-dashoffset="{L:.1f}" stroke-linecap="round"/>'
        )
        funnels_svg.append(
            f'<circle id="{p}-fd{k}" cx="{sx}" cy="{sy}" r="11" fill="{BTC}" opacity="0"/>'
        )

    svg = f"""        <svg class="stage" data-layout-ignore viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
          <rect width="1080" height="1080" fill="{DARK}"/>
          {dot_grid_svg("#23232a", 44, 1.7)}

          <!-- Part A: Peer-to-peer person-to-person spread (0..4.6s) -->
          <g id="{p}-p2p">
            <path id="{p}-arc1" d="M 270 610 Q 540 430 810 610" fill="none" stroke="{BTC}" stroke-width="6" stroke-dasharray="14 14" stroke-linecap="round" opacity="0"/>
            <path id="{p}-arc2" d="M 270 610 Q 405 790 540 830" fill="none" stroke="{BTC}" stroke-width="5" stroke-dasharray="12 12" stroke-linecap="round" opacity="0"/>
            <path id="{p}-arc3" d="M 810 610 Q 675 790 540 830" fill="none" stroke="{BTC}" stroke-width="5" stroke-dasharray="12 12" stroke-linecap="round" opacity="0"/>
            <circle id="{p}-halo1" cx="270" cy="610" r="88" fill="none" stroke="{BTC}" stroke-width="4" opacity="0.35"/>
            <circle id="{p}-halo2" cx="810" cy="610" r="88" fill="none" stroke="{BTC}" stroke-width="4" opacity="0"/>
            <circle id="{p}-halo3" cx="540" cy="830" r="76" fill="none" stroke="{BTC}" stroke-width="4" opacity="0"/>
            <circle cx="270" cy="610" r="72" fill="{DARK_CARD}" stroke="{BTC}" stroke-width="5"/>
            <circle id="{p}-c2" cx="810" cy="610" r="72" fill="{DARK_CARD}" stroke="#3e424c" stroke-width="5"/>
            <circle id="{p}-c3" cx="540" cy="830" r="62" fill="{DARK_CARD}" stroke="#3e424c" stroke-width="5"/>
            {person_svg(f"{p}-p1", 270, 616, 0.92, BTC, "#9aa5b1")}
            {person_svg(f"{p}-p2", 810, 616, 0.92, "#555c68", "#808996")}
            {person_svg(f"{p}-p2o", 810, 616, 0.92, BTC, "#9aa5b1", opacity=0.0)}
            {person_svg(f"{p}-p3", 540, 836, 0.78, "#555c68", "#808996")}
            {person_svg(f"{p}-p3o", 540, 836, 0.78, BTC, "#9aa5b1", opacity=0.0)}
            <text x="270" y="726" text-anchor="middle" font-family="Lato" font-weight="700" font-size="26" fill="{SLATE_LIGHT}">You</text>
            <text x="810" y="726" text-anchor="middle" font-family="Lato" font-weight="700" font-size="26" fill="{SLATE_LIGHT}">A friend</text>
            <text id="{p}-lbl3" x="540" y="932" text-anchor="middle" font-family="Lato" font-weight="700" font-size="24" fill="{SLATE_LIGHT}" opacity="0">Their friend</text>
            <g transform="translate(270,610)">
              <g id="{p}-coin" opacity="0">
                <circle r="30" fill="{BTC}"/>
                <text x="0" y="12" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="36" fill="{DARK}">₿</text>
              </g>
            </g>
          </g>

          <!-- Part B: Exchange fortress capture (4.6..10.5s) -->
          <g id="{p}-exwrap" opacity="0">
            {''.join(funnels_svg)}
            <g id="{p}-exbox">
              <rect x="270" y="450" width="540" height="320" rx="22" fill="#1d1f26" stroke="#5b6270" stroke-width="6"/>
              <rect x="270" y="450" width="540" height="72" rx="22" fill="#2a2d37"/>
              <rect x="270" y="498" width="540" height="24" fill="#2a2d37"/>
              <text x="540" y="500" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="34" letter-spacing="4" fill="#d0d6e0">BIG EXCHANGE</text>
              <g id="{p}-st0" opacity="0">
                <rect x="312" y="548" width="456" height="58" rx="12" fill="#2b1b1d" stroke="{RED_BRIGHT}" stroke-width="2.5"/>
                <circle cx="348" cy="577" r="12" fill="none" stroke="{RED_BRIGHT}" stroke-width="3"/>
                <rect x="342" y="573" width="12" height="8" rx="2" fill="{RED_BRIGHT}"/>
                <text x="380" y="587" font-family="Lato" font-weight="800" font-size="25" fill="#ffffff">ASKS FOR YOUR ID</text>
              </g>
              <g id="{p}-st1" opacity="0">
                <rect x="312" y="620" width="456" height="58" rx="12" fill="#2b1b1d" stroke="{RED_BRIGHT}" stroke-width="2.5"/>
                <ellipse cx="348" cy="649" rx="14" ry="9" fill="none" stroke="{RED_BRIGHT}" stroke-width="3"/>
                <circle cx="348" cy="649" r="4" fill="{RED_BRIGHT}"/>
                <text x="380" y="659" font-family="Lato" font-weight="800" font-size="25" fill="#ffffff">WATCHES EVERY TRADE</text>
              </g>
              <g id="{p}-st2" opacity="0">
                <rect x="312" y="692" width="456" height="58" rx="12" fill="#2b1b1d" stroke="{RED_BRIGHT}" stroke-width="2.5"/>
                <rect x="338" y="718" width="20" height="16" rx="3" fill="{RED_BRIGHT}"/>
                <path d="M 342 718 L 342 711 A 6 6 0 0 1 354 711 L 354 718" fill="none" stroke="{RED_BRIGHT}" stroke-width="3"/>
                <text x="380" y="731" font-family="Lato" font-weight="800" font-size="25" fill="#ffffff">HOLDS THE COINS</text>
              </g>
            </g>
          </g>
        </svg>

        <div id="{p}-h1" class="hdr" data-hold>
          <div class="h1" style="color: #ffffff;">Bitcoin is peer-to-peer cash.</div>
          <div class="sub o">It should spread person to person.</div>
        </div>
        <div id="{p}-h2" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: #ffffff;">Instead, most people meet it</div>
          <div class="h1 o">through big exchanges.</div>
        </div>"""

    js = [
        f'gsap.set("#{p}-h1", {{opacity: 0, y: 18}});',
        f'gsap.set("#{p}-exbox", {{opacity: 0}});',
        f'tl.fromTo("#{p}-h1", {{opacity: 0, y: 18}}, {{opacity: 1, y: 0, duration: 0.45, ease: "power3.out", immediateRender: false}}, 0.1);',
        f'tl.fromTo("#{p}-arc1", {{opacity: 0}}, {{opacity: 0.85, duration: 0.4, ease: "power2.out", immediateRender: false}}, 0.9);',
        f'tl.fromTo("#{p}-coin", {{opacity: 0, scale: 0.4}}, {{opacity: 1, scale: 1, duration: 0.25, ease: "back.out(1.7)", immediateRender: false}}, 1.15);',
        f'tl.to("#{p}-coin", {{x: 270, y: -95, duration: 0.52, ease: "power1.out"}}, 1.4);',
        f'tl.to("#{p}-coin", {{x: 540, y: 0, duration: 0.52, ease: "power1.in"}}, 1.92);',
        f'tl.to("#{p}-coin", {{opacity: 0, scale: 0.5, duration: 0.2}}, 2.42);',
        f'tl.fromTo("#{p}-p2o", {{opacity: 0}}, {{opacity: 1, duration: 0.3, immediateRender: false}}, 2.4);',
        f'tl.fromTo("#{p}-halo2", {{opacity: 0, scale: 0.8, transformOrigin: "810px 610px"}}, {{opacity: 0.45, scale: 1, duration: 0.45, ease: "power2.out", immediateRender: false}}, 2.4);',
        f'tl.to("#{p}-c2", {{attr: {{stroke: "{BTC}"}}, duration: 0.3}}, 2.4);',
        f'tl.fromTo(["#{p}-arc2", "#{p}-arc3"], {{opacity: 0}}, {{opacity: 0.75, duration: 0.4, immediateRender: false}}, 2.95);',
        f'tl.fromTo(["#{p}-p3o", "#{p}-lbl3"], {{opacity: 0}}, {{opacity: 1, duration: 0.35, immediateRender: false}}, 3.25);',
        f'tl.fromTo("#{p}-halo3", {{opacity: 0, scale: 0.8, transformOrigin: "540px 830px"}}, {{opacity: 0.45, scale: 1, duration: 0.4, immediateRender: false}}, 3.25);',
        f'tl.to("#{p}-c3", {{attr: {{stroke: "{BTC}"}}, duration: 0.3}}, 3.25);',
        # Swap to Part B at 4.6s
        f'tl.to(["#{p}-h1", "#{p}-p2p"], {{opacity: 0, y: -16, duration: 0.35, ease: "power2.in"}}, 4.55);',
        f'tl.fromTo("#{p}-h2", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.45, ease: "power3.out", immediateRender: false}}, 4.9);',
        f'tl.fromTo("#{p}-exwrap", {{opacity: 0}}, {{opacity: 1, duration: 0.25, immediateRender: false}}, 4.9);',
        f'tl.fromTo("#{p}-exbox", {{scale: 0.86, opacity: 0, transformOrigin: "540px 610px"}}, {{scale: 1, opacity: 1, duration: 0.45, ease: "expo.out", immediateRender: false}}, 5.0);',
    ]
    for k, (sx, sy) in enumerate(funnel_starts):
        js.append(f'tl.to("#{p}-fl{k}", {{attr: {{"stroke-dashoffset": 0}}, duration: 0.65, ease: "power2.out"}}, {5.05 + k * 0.05:.2f});')
        js.append(
            f'tl.fromTo("#{p}-fd{k}", {{opacity: 0, x: 0, y: 0}}, '
            f'{{opacity: 0.9, duration: 0.15, immediateRender: false}}, {5.4 + k * 0.08:.2f});'
        )
        js.append(
            f'tl.to("#{p}-fd{k}", {{x: {ex_cx - sx}, y: {ex_cy - sy}, opacity: 0, duration: 1.4, ease: "power1.in"}}, {5.55 + k * 0.08:.2f});'
        )
    for idx, t_st in enumerate([5.95, 6.85, 7.75]):
        js.append(
            f'tl.fromTo("#{p}-st{idx}", {{opacity: 0, x: -24}}, '
            f'{{opacity: 1, x: 0, duration: 0.32, ease: "expo.out", immediateRender: false}}, {t_st});'
        )
    return wrap_scene("gap", "", svg, js)


# ---------------------------------------------------------------- Scene 02: The bad pitch (10.5..31.0s = 20.5s, Dark)
def build_02_pitch():
    p = "p"
    books = [
        ("MONETARY HISTORY", 900, 450, "#2b3240", "#d8dee9", 54),
        ("YAP ISLAND STONE MONEY", 842, 490, "#243b3c", "#cfe8e8", 54),
        ("BRETTON WOODS", 784, 420, "#2b2f4a", "#d9ddf7", 54),
        ("WTF HAPPENED IN 1971", 726, 470, "#4a331f", "#ffe1b8", 54),
        ("FALL OF EMPIRES", 668, 430, "#3d2835", "#f2d7e2", 54),
        ("AUSTRIAN ECONOMICS", 610, 460, "#243547", "#d6eaf8", 54),
        ("CANTILLON EFFECT", 552, 435, "#332c45", "#e2daf7", 54),
        ("JEKYLL ISLAND", 494, 410, "#233a33", "#ccebe0", 54),
        ("FRACTIONAL RESERVE", 436, 465, "#3f3224", "#f5e3c8", 54),
        ("BYZANTINE GENERALS", 378, 455, "#283542", "#d6e4f2", 54),
        ("100 HOURS OF STUDY", 314, 445, "#592020", "#ffd0c7", 60),
    ]
    books_svg = []
    for k, (label, y, w, bg, fg, h) in enumerate(books):
        x = 588 - w / 2
        is_cap = (k == len(books) - 1)
        stroke = RED_BRIGHT if is_cap else "#6c7585"
        fs = 29 if is_cap else 26
        books_svg.append(
            f'<g id="{p}-bk{k}" opacity="0">'
            f'<rect x="{x:.0f}" y="{y}" width="{w}" height="{h}" rx="9" fill="{bg}" stroke="{stroke}" stroke-width="{3 if is_cap else 2.2}"/>'
            f'<rect x="{x + 12:.0f}" y="{y + 8}" width="9" height="{h - 16}" rx="3" fill="{RED_BRIGHT if is_cap else BTC}" opacity="0.85"/>'
            f'<text x="588" y="{y + h * 0.67:.0f}" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="{fs}" letter-spacing="1.2" fill="{fg}">{label}</text>'
            f'</g>'
        )

    # Low-slung Roadster-style sports car path (centered at 0,0, tires at y=+26)
    sports_car_body = (
        '<path d="M -92 10 L -86 -8 C -66 -15, -40 -17, -20 -30 C 0 -42, 34 -42, 54 -24 L 84 -10 C 96 -4, 98 8, 92 16 L -84 16 C -92 16, -95 13, -92 10 Z" '
        'fill="#262b36" stroke="#ffffff" stroke-width="3.5" stroke-linejoin="round"/>'
        '<path d="M -22 -28 C -2 -37, 28 -37, 46 -22 L 56 -12 L -28 -12 Z" fill="#3e4b63" stroke="#9aa5b1" stroke-width="2"/>'
        '<path d="M -78 4 L 86 4" stroke="#f7931a" stroke-width="3.5" stroke-linecap="round"/>'
        '<circle cx="-54" cy="18" r="14" fill="#141417" stroke="#c8d0dc" stroke-width="3.5"/>'
        '<circle cx="56" cy="18" r="14" fill="#141417" stroke="#c8d0dc" stroke-width="3.5"/>'
        '<circle cx="-54" cy="18" r="5" fill="#f7931a"/>'
        '<circle cx="56" cy="18" r="5" fill="#f7931a"/>'
    )

    svg = f"""        <svg class="stage" data-layout-ignore viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
          <rect width="1080" height="1080" fill="{DARK}"/>
          {dot_grid_svg("#23232a", 44, 1.7)}

          <!-- Part A (0..3.8s): Bitcoiner vs friend intro -->
          <g id="{p}-intro">
            <circle cx="330" cy="640" r="106" fill="{DARK_CARD}" stroke="{BTC}" stroke-width="5"/>
            {person_svg(f"{p}-bi", 330, 650, 1.35, BTC, "#9aa5b1")}
            <g id="{p}-spb" opacity="0">
              <rect x="445" y="470" width="190" height="96" rx="48" fill="{DARK_CARD}" stroke="{BTC}" stroke-width="4"/>
              <text x="540" y="534" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="48" fill="{BTC}">₿</text>
            </g>
            <circle cx="750" cy="640" r="106" fill="{DARK_CARD}" stroke="#3e424c" stroke-width="5"/>
            {person_svg(f"{p}-fr0", 750, 650, 1.35, "#59606d", "#8d96a3")}
            <text x="330" y="790" text-anchor="middle" font-family="Lato" font-weight="700" font-size="28" fill="{BTC}">Bitcoiner</text>
            <text x="750" y="790" text-anchor="middle" font-family="Lato" font-weight="700" font-size="28" fill="{SLATE_LIGHT}">Friend</text>
          </g>

          <!-- Part B (3.8..8.0s): Roadster-style thruster jump over parked lineup -->
          <g id="{p}-demo" opacity="0">
            <!-- Runway & subtle distance markers -->
            <line x1="64" y1="848" x2="1016" y2="848" stroke="#3c414e" stroke-width="5" stroke-linecap="round"/>
            <line x1="88" y1="864" x2="992" y2="864" stroke="#252830" stroke-width="3" stroke-dasharray="28 24"/>

            <!-- Dashed flight arc traced across the jump -->
            <path id="{p}-jumparc" d="M 180 814 Q 540 420 900 814" fill="none" stroke="{BTC}" stroke-width="5" stroke-dasharray="14 14" opacity="0"/>

            <!-- Lineup of 3 parked vehicles cleared by the jump (sedan, angular pickup, taller cab) -->
            <g id="{p}-lineup">
              <!-- Vehicle 1: parked sedan -->
              <g transform="translate(390, 816)">
                <path d="M -56 16 L -50 -2 L -28 -22 L 22 -22 L 42 -2 L 56 6 L 56 16 Z" fill="#23262f" stroke="#535a6b" stroke-width="3"/>
                <circle cx="-32" cy="18" r="11" fill="#141417" stroke="#535a6b" stroke-width="3"/>
                <circle cx="32" cy="18" r="11" fill="#141417" stroke="#535a6b" stroke-width="3"/>
              </g>
              <!-- Vehicle 2: angular wedge pickup -->
              <g transform="translate(540, 816)">
                <path d="M -64 16 L -64 -4 L -4 -34 L 64 -8 L 64 16 Z" fill="#272b35" stroke="#5b6375" stroke-width="3"/>
                <circle cx="-36" cy="18" r="12" fill="#141417" stroke="#5b6375" stroke-width="3"/>
                <circle cx="36" cy="18" r="12" fill="#141417" stroke="#5b6375" stroke-width="3"/>
              </g>
              <!-- Vehicle 3: taller semi/van cab -->
              <g transform="translate(694, 816)">
                <path d="M -56 16 L -56 -42 C -56 -48, -48 -52, -38 -52 L 18 -52 L 44 -20 L 58 -12 L 58 16 Z" fill="#23262f" stroke="#535a6b" stroke-width="3"/>
                <circle cx="-30" cy="18" r="12" fill="#141417" stroke="#535a6b" stroke-width="3"/>
                <circle cx="32" cy="18" r="12" fill="#141417" stroke="#535a6b" stroke-width="3"/>
              </g>
            </g>

            <!-- Touchdown puff on right -->
            <g transform="translate(900, 842)">
              <g id="{p}-puff" opacity="0">
                <ellipse cx="0" cy="0" rx="68" ry="12" fill="#d8ecff" opacity="0.55"/>
                <ellipse cx="0" cy="-4" rx="42" ry="7" fill="{BTC}" opacity="0.6"/>
              </g>
            </g>

            <!-- Jumping Roadster with cold-gas thruster jets (outer wrapper preserves start coords) -->
            <g transform="translate(180, 814)">
              <g id="{p}-roadster">
                <!-- Rear & underbody cold-gas thruster plumes (white-cyan core + orange glow) -->
                <g id="{p}-jets" opacity="0">
                  <!-- Rear rocket plume -->
                  <polygon points="-92,4 -168,-4 -154,14 -92,14" fill="#d8f0ff" opacity="0.88"/>
                  <polygon points="-92,6 -138,2 -130,13 -92,12" fill="{BTC}" opacity="0.9"/>
                  <!-- Downward lift thruster jets -->
                  <polygon points="-44,24 -60,84 -28,84" fill="#d8f0ff" opacity="0.82"/>
                  <polygon points="-44,24 -52,62 -36,62" fill="{BTC}" opacity="0.9"/>
                  <polygon points="44,24 28,84 60,84" fill="#d8f0ff" opacity="0.82"/>
                  <polygon points="44,24 36,62 52,62" fill="{BTC}" opacity="0.9"/>
                </g>
                {sports_car_body}
              </g>
            </g>

            <!-- Clean demo badge -->
            <g id="{p}-demotag" opacity="0">
              <rect x="355" y="906" width="370" height="52" rx="26" fill="{DARK_CARD}" stroke="{BTC}" stroke-width="2.5"/>
              <text x="540" y="941" text-anchor="middle" font-family="Lato" font-weight="800" font-size="24" fill="#ffffff">COLD-GAS THRUSTER DEMO</text>
            </g>
          </g>

          <!-- Part C (8.0..13.5s): Grounded under tarp + aerodynamics chalkboard + listener walks away -->
          <g id="{p}-lecture" opacity="0">
            <line x1="88" y1="860" x2="992" y2="860" stroke="#353944" stroke-width="4" stroke-linecap="round"/>

            <!-- Chalkboard behind covered car -->
            <g id="{p}-board" opacity="0">
              <rect x="76" y="332" width="660" height="330" rx="16" fill="#1b2622" stroke="#5c6b64" stroke-width="5"/>
              <text x="108" y="380" font-family="Lato" font-weight="800" font-size="22" letter-spacing="2" fill="#88a89a">AERODYNAMICS &amp; THRUSTER MATH 101</text>
              <line x1="108" y1="394" x2="704" y2="394" stroke="#394d44" stroke-width="2"/>
              <g id="{p}-eq1" opacity="0">
                <text x="108" y="446" font-family="Lato" font-weight="700" font-size="30" fill="#d7ebe2">F = ṁ · v_e + (p_e − p_0) A_e</text>
                <text x="108" y="490" font-family="Lato" font-weight="700" font-size="26" fill="#a8c7ba">L = ½ · ρ · v² · S · C_L</text>
              </g>
              <g id="{p}-eq2" opacity="0">
                <text x="108" y="540" font-family="Lato" font-weight="700" font-size="26" fill="#a8c7ba">Re = (ρ · v · L) / μ  →  turbulent</text>
                <text x="108" y="588" font-family="Lato" font-weight="700" font-size="24" fill="#f7c873">Nozzle expansion ratio · 300 bar N₂</text>
              </g>
              <g id="{p}-foil" opacity="0">
                <path d="M 488 480 C 526 438, 610 446, 675 476 C 610 488, 526 494, 488 480 Z" fill="none" stroke="#d7ebe2" stroke-width="3"/>
                <line x1="568" y1="450" x2="568" y2="408" stroke="{BTC}" stroke-width="3.5"/>
                <polygon points="568,400 561,414 575,414" fill="{BTC}"/>
                <text x="583" y="420" font-family="Lato" font-weight="800" font-size="20" fill="{BTC}">LIFT</text>
                <line x1="620" y1="474" x2="682" y2="474" stroke="{RED_BRIGHT}" stroke-width="3"/>
                <text x="622" y="506" font-family="Lato" font-weight="800" font-size="18" fill="{RED_BRIGHT}">DRAG</text>
              </g>
              <g transform="translate(662, 596)">
                <g id="{p}-clk" opacity="0">
                  <circle r="36" fill="#141c19" stroke="{BTC}" stroke-width="4"/>
                  <line x1="0" y1="0" x2="0" y2="-20" stroke="#ffffff" stroke-width="3.5" stroke-linecap="round"/>
                  <line id="{p}-hand" x1="0" y1="0" x2="16" y2="0" stroke="{BTC}" stroke-width="3.5" stroke-linecap="round"/>
                  <text x="-48" y="10" text-anchor="end" font-family="Oswald" font-weight="700" font-size="28" fill="{BTC}">3 HRS</text>
                </g>
              </g>
            </g>

            <!-- Grounded car under tarp -->
            <g transform="translate(405, 816)">
              <g id="{p}-parked">
                <g transform="scale(1.45)">
                  {sports_car_body}
                </g>
                <path id="{p}-tarp" d="M -175 44 L -158 -16 C -118 -46, -54 -72, 4 -76 C 68 -72, 130 -44, 166 -12 L 178 44 Z" fill="#464b57" stroke="#6c7382" stroke-width="3.5" opacity="0"/>
                <text id="{p}-tarptxt" x="0" y="6" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="28" letter-spacing="3" fill="#d0d6e0" opacity="0">NEVER FLOWN</text>
              </g>
            </g>

            <!-- Listener on right who walks off frame -->
            <g transform="translate(885, 760)">
              <g id="{p}-walker" opacity="0">
                {person_svg(f"{p}-wk", 0, 0, 1.08, "#59606d", "#8d96a3")}
                <text x="0" y="72" text-anchor="middle" font-family="Lato" font-weight="700" font-size="24" fill="{SLATE_LIGHT}">Listener</text>
              </g>
            </g>
          </g>

          <!-- Part D (13.5..17.6s): 100 hours study stack -->
          <g id="{p}-books" opacity="0">
            <line x1="110" y1="958" x2="970" y2="958" stroke="#353944" stroke-width="4" stroke-linecap="round"/>
            {''.join(books_svg)}
            <g transform="translate(205, 896)">
              <g id="{p}-squish">
                {person_svg(f"{p}-sqp", 0, 0, 0.92, "#59606d", "#8d96a3")}
                <circle cx="48" cy="-64" r="22" fill="{RED_BRIGHT}"/>
                <text x="48" y="-56" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="28" fill="#ffffff">?</text>
              </g>
            </g>
          </g>
        </svg>

        <!-- Beat headlines -->
        <div id="{p}-h1" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: #ffffff;">Thousands of bitcoiners know sound money.</div>
          <div class="sub" style="color: {SLATE_LIGHT};">Most of us pitch it badly.</div>
        </div>
        <div id="{p}-h2" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: #ffffff;">Suppose you built a <span class="o">flying car</span>.</div>
          <div class="sub" style="color: {SLATE_LIGHT};">You would show it fly.</div>
        </div>
        <div id="{p}-h3" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: #ffffff; font-size: 54px;">You wouldn't lecture for hours on aerodynamics</div>
          <div class="sub o">and keep it under a tarp.</div>
        </div>
        <div id="{p}-h4" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: #ffffff; font-size: 49px;">Yet we require friends to study for 100 hours</div>
          <div class="sub" style="color: {SLATE_LIGHT};">before their first buy.</div>
        </div>

        <!-- Part E (17.6..20.5s): Signature punchline -->
        <div id="{p}-punch" style="position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 80px; text-align: center; opacity: 0;" data-hold>
          <div id="{p}-pu1" style="font-family: Oswald; font-weight: 700; font-size: 98px; line-height: 1.08; color: #ffffff;">Normies aren't dumb.</div>
          <div id="{p}-pu2" style="font-family: Oswald; font-weight: 700; font-size: 98px; line-height: 1.08; color: {BTC}; margin-top: 12px;">Our pitch is.</div>
          <div id="{p}-puline" style="width: 340px; height: 8px; border-radius: 4px; background: {BTC}; margin-top: 34px; transform-origin: 50% 50%;"></div>
        </div>"""

    js = [
        # Hidden until their tweens start, so nothing shows early and blinks
        f'gsap.set(["#{p}-intro", "#{p}-pu1", "#{p}-pu2"], {{opacity: 0}});',
        f'gsap.set("#{p}-puline", {{scaleX: 0}});',
        # Part A (0..3.8s)
        f'tl.fromTo("#{p}-h1", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.4, ease: "power3.out", immediateRender: false}}, 0.1);',
        f'tl.fromTo("#{p}-intro", {{opacity: 0, scale: 0.94, transformOrigin: "540px 640px"}}, {{opacity: 1, scale: 1, duration: 0.45, ease: "power2.out", immediateRender: false}}, 0.15);',
        f'tl.fromTo("#{p}-spb", {{opacity: 0, scale: 0.5, transformOrigin: "540px 518px"}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.7)", immediateRender: false}}, 1.0);',
        f'tl.to(["#{p}-h1", "#{p}-intro"], {{opacity: 0, y: -14, duration: 0.3, ease: "power2.in"}}, 3.5);',

        # Part B: Roadster-style cold-gas thruster jump over parked lineup (3.8..8.0s)
        f'tl.fromTo("#{p}-h2", {{opacity: 0, y: 18}}, {{opacity: 1, y: 0, duration: 0.4, ease: "power3.out", immediateRender: false}}, 3.8);',
        f'tl.fromTo("#{p}-demo", {{opacity: 0}}, {{opacity: 1, duration: 0.3, immediateRender: false}}, 3.85);',
        f'tl.fromTo("#{p}-demotag", {{opacity: 0, y: 10}}, {{opacity: 1, y: 0, duration: 0.35, immediateRender: false}}, 4.15);',
        # Cold-gas thruster ignition + launch arc over the 3 parked vehicles!
        f'tl.fromTo("#{p}-jets", {{opacity: 0, scale: 0.5, transformOrigin: "0px 10px"}}, {{opacity: 1, scale: 1.15, duration: 0.18, ease: "power2.out", immediateRender: false}}, 4.45);',
        f'tl.fromTo("#{p}-jumparc", {{opacity: 0}}, {{opacity: 0.65, duration: 0.9, ease: "power1.out", immediateRender: false}}, 4.55);',
        # Phase 1: Explosive upward launch + nose-up pitch (-19 deg)
        f'tl.to("#{p}-roadster", {{x: 230, y: -215, rotation: -19, transformOrigin: "0px 0px", duration: 0.68, ease: "power2.out"}}, 4.48);',
        # Phase 2: Mid-air crest soaring cleanly above all 3 parked cars (x: 230 -> 500, y: -215 -> -240 -> -185, pitch levels out)
        f'tl.to("#{p}-roadster", {{x: 495, y: -205, rotation: 5, transformOrigin: "0px 0px", duration: 0.72, ease: "none"}}, 5.16);',
        # Phase 3: Controlled descent + braking thrusters onto runway right (x: 720, y: 0, rot: 0)
        f'tl.to("#{p}-roadster", {{x: 720, y: 0, rotation: 0, transformOrigin: "0px 0px", duration: 0.62, ease: "power2.in"}}, 5.88);',
        f'tl.to("#{p}-jets", {{opacity: 0, duration: 0.18}}, 6.45);',
        # Touchdown dust/gas puff
        f'tl.fromTo("#{p}-puff", {{opacity: 0, scale: 0.5, transformOrigin: "0px 0px"}}, {{opacity: 1, scale: 1.15, duration: 0.22, ease: "power2.out", immediateRender: false}}, 6.48);',
        f'tl.to("#{p}-puff", {{opacity: 0, scale: 1.4, duration: 0.45, ease: "power1.out"}}, 6.72);',

        # Part C: Lecture on aerodynamics & keep it under a tarp (8.0..13.5s)
        f'tl.to(["#{p}-h2", "#{p}-demo"], {{opacity: 0, duration: 0.3}}, 7.7);',
        f'tl.fromTo("#{p}-h3", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.38, ease: "power3.out", immediateRender: false}}, 8.0);',
        f'tl.fromTo("#{p}-lecture", {{opacity: 0}}, {{opacity: 1, duration: 0.3, immediateRender: false}}, 8.05);',
        f'tl.fromTo("#{p}-tarp", {{opacity: 0, scaleY: 0, transformOrigin: "0px -76px"}}, {{opacity: 1, scaleY: 1, duration: 0.38, ease: "power2.out", immediateRender: false}}, 8.45);',
        f'tl.fromTo("#{p}-tarptxt", {{opacity: 0}}, {{opacity: 1, duration: 0.25, immediateRender: false}}, 8.8);',
        f'tl.fromTo("#{p}-board", {{opacity: 0, x: -30}}, {{opacity: 1, x: 0, duration: 0.4, ease: "power3.out", immediateRender: false}}, 8.65);',
        f'tl.fromTo("#{p}-eq1", {{opacity: 0}}, {{opacity: 1, duration: 0.32, immediateRender: false}}, 9.15);',
        f'tl.fromTo("#{p}-foil", {{opacity: 0, scale: 0.8, transformOrigin: "580px 470px"}}, {{opacity: 1, scale: 1, duration: 0.35, immediateRender: false}}, 9.6);',
        f'tl.fromTo("#{p}-eq2", {{opacity: 0}}, {{opacity: 1, duration: 0.32, immediateRender: false}}, 10.05);',
        f'tl.fromTo("#{p}-clk", {{opacity: 0, scale: 0.6, transformOrigin: "0px 0px"}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.5)", immediateRender: false}}, 10.45);',
        f'tl.to("#{p}-hand", {{rotation: 720, transformOrigin: "0px 0px", duration: 2.0, ease: "power1.inOut"}}, 10.6);',
        f'tl.fromTo("#{p}-walker", {{opacity: 0}}, {{opacity: 1, duration: 0.28, immediateRender: false}}, 8.9);',
        f'tl.to("#{p}-walker", {{x: 240, opacity: 0, duration: 1.5, ease: "power2.in"}}, 11.4);',

        # Part D: 100 hours of study (13.5..17.6s -> 4.1s hold)
        f'tl.to(["#{p}-h3", "#{p}-lecture"], {{opacity: 0, duration: 0.3}}, 13.2);',
        f'tl.fromTo("#{p}-h4", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.38, ease: "power3.out", immediateRender: false}}, 13.5);',
        f'tl.fromTo("#{p}-books", {{opacity: 0}}, {{opacity: 1, duration: 0.2, immediateRender: false}}, 13.55);',
    ]
    for k in range(len(books)):
        t_drop = 13.72 + k * 0.18
        js.append(
            f'tl.fromTo("#{p}-bk{k}", {{opacity: 0, y: -70}}, '
            f'{{opacity: 1, y: 0, duration: 0.2, ease: "expo.in", immediateRender: false}}, {t_drop:.2f});'
        )
    js.extend([
        f'tl.to("#{p}-squish", {{scaleY: 0.80, y: 14, transformOrigin: "0px 38px", duration: 0.35}}, 15.65);',
        # Part E: Normies aren't dumb. Our pitch is. (17.6..20.5s -> 2.9s hold!)
        f'tl.to(["#{p}-h4", "#{p}-books"], {{opacity: 0, duration: 0.25}}, 17.35);',
        f'tl.fromTo("#{p}-punch", {{opacity: 0}}, {{opacity: 1, duration: 0.05, immediateRender: false}}, 17.6);',
        f'tl.fromTo("#{p}-pu1", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.35, ease: "expo.out", immediateRender: false}}, 17.65);',
        f'tl.fromTo("#{p}-pu2", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.38, ease: "expo.out", immediateRender: false}}, 18.25);',
        f'tl.fromTo("#{p}-puline", {{scaleX: 0}}, {{scaleX: 1, duration: 0.4, ease: "power3.out", immediateRender: false}}, 18.6);',
    ])
    return wrap_scene("pitch", "", svg, js)


# ---------------------------------------------------------------- Scene 03: Proof it works (31.0..45.0s = 14.0s, Dawn -> White)
def build_03_proof():
    p = "pr"
    cx, cy = 540, 655
    ring_specs = [(10, 118), (18, 192), (24, 266)]
    nodes50 = []
    idx50 = 0
    for count, rad in ring_specs:
        for j in range(count):
            ang = 2.0 * math.pi * j / count - math.pi / 2
            nx = cx + rad * math.cos(ang)
            ny = cy + rad * math.sin(ang)
            nodes50.append(
                f'<line id="{p}-l50-{idx50}" x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#f3d6b0" stroke-width="2" opacity="0"/>'
                f'<circle id="{p}-n50-{idx50}" cx="{nx:.1f}" cy="{ny:.1f}" r="11" fill="{BTC}" stroke="{WHITE}" stroke-width="2.5" opacity="0"/>'
            )
            idx50 += 1

    c2x, c2y = 540, 635
    r20 = 232
    nodes20 = []
    for j in range(20):
        ang = 2.0 * math.pi * j / 20 - math.pi / 2
        nx = c2x + r20 * math.cos(ang)
        ny = c2y + r20 * math.sin(ang)
        nodes20.append(
            f'<line id="{p}-sp{j}" x1="{c2x}" y1="{c2y}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#cbd5e1" stroke-width="4" opacity="0"/>'
            f'<line id="{p}-spg{j}" x1="{c2x}" y1="{c2y}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{GREEN}" stroke-width="5" stroke-dasharray="{r20:.1f}" stroke-dashoffset="{r20:.1f}"/>'
            f'<circle id="{p}-f20-{j}" cx="{nx:.1f}" cy="{ny:.1f}" r="18" fill="{WHITE}" stroke="{INK}" stroke-width="4.5" opacity="0"/>'
            f'<circle id="{p}-f20g-{j}" cx="{nx:.1f}" cy="{ny:.1f}" r="9" fill="{BTC}" opacity="0"/>'
        )

    svg = f"""        <svg class="stage" data-layout-ignore viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
          <rect width="1080" height="1080" fill="{DARK}"/>
          <circle id="{p}-dawn-o" cx="540" cy="540" r="0" fill="{BTC}"/>
          <circle id="{p}-dawn-w" cx="540" cy="540" r="0" fill="{WHITE}"/>
          <g id="{p}-grid" opacity="0">
            {dot_grid_svg("#e4e6eb", 44, 1.8)}
          </g>

          <g id="{p}-pair" opacity="0">
            <circle cx="315" cy="640" r="145" fill="none" stroke="{BTC}" stroke-width="6" stroke-dasharray="12 10"/>
            <circle cx="315" cy="640" r="38" fill="{BTC}"/>
            <text x="315" y="652" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="34" fill="{WHITE}">50+</text>
            <circle cx="765" cy="640" r="145" fill="none" stroke="{INK}" stroke-width="6" stroke-dasharray="12 10"/>
            <circle cx="765" cy="640" r="38" fill="{INK}"/>
            <text x="765" y="652" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="34" fill="{WHITE}">20</text>
          </g>

          <g id="{p}-g50" opacity="0">
            {''.join(nodes50)}
            <circle cx="{cx}" cy="{cy}" r="54" fill="{INK}"/>
            <text x="{cx}" y="{cy + 14}" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="42" fill="{BTC}">50+</text>
          </g>

          <g id="{p}-g20" opacity="0">
            <circle cx="{c2x}" cy="{c2y}" r="{r20}" fill="none" stroke="#e5e7eb" stroke-width="4"/>
            {''.join(nodes20)}
            <circle cx="{c2x}" cy="{c2y}" r="52" fill="{INK}"/>
            <text x="{c2x}" y="{c2y + 13}" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="40" fill="{BTC}">20</text>
            <circle id="{p}-qring" cx="{c2x}" cy="{c2y}" r="40" fill="none" stroke="{RED}" stroke-width="22" opacity="0"/>
            <g id="{p}-qbadge" opacity="0">
              <rect x="330" y="296" width="420" height="62" rx="31" fill="{RED}"/>
              <text x="540" y="338" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="33" letter-spacing="2" fill="{WHITE}">QUANTUM SCARE</text>
            </g>
            <g id="{p}-calm" opacity="0">
              <rect x="210" y="926" width="660" height="68" rx="34" fill="{INK}"/>
              <text x="540" y="970" text-anchor="middle" font-family="Lato" font-weight="800" font-size="30" fill="{WHITE}">Kept buying. <tspan fill="{BTC}">Still friends.</tspan></text>
            </g>
          </g>
        </svg>

        <div id="{p}-h1" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: {INK};">A few bitcoiners</div>
          <div class="h1 ol">do it differently.</div>
        </div>
        <div id="{p}-h2" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: {INK};">One helped <span class="ol">50+ people</span> start.</div>
          <div class="sub" style="color: {SLATE_DARK};">Over the years. Never as a job.</div>
        </div>
        <div id="{p}-h3" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: {INK};">Another helped <span class="ol">20 friends</span>.</div>
          <div class="sub" style="color: {SLATE_DARK};">Through the headlines, they stayed calm.</div>
        </div>"""

    js = [
        f'tl.to("#{p}-dawn-o", {{attr: {{r: 820}}, duration: 0.65, ease: "expo.inOut"}}, 0.05);',
        f'tl.to("#{p}-dawn-w", {{attr: {{r: 820}}, duration: 0.72, ease: "expo.inOut"}}, 0.18);',
        f'tl.fromTo("#{p}-grid", {{opacity: 0}}, {{opacity: 1, duration: 0.35, immediateRender: false}}, 0.65);',
        # Intro (0.8..3.5s)
        f'tl.fromTo("#{p}-h1", {{opacity: 0, y: 18}}, {{opacity: 1, y: 0, duration: 0.42, ease: "power3.out", immediateRender: false}}, 0.8);',
        f'tl.fromTo("#{p}-pair", {{opacity: 0, scale: 0.85, transformOrigin: "540px 640px"}}, {{opacity: 1, scale: 1, duration: 0.5, ease: "expo.out", immediateRender: false}}, 1.0);',
        # 50+ constellation (3.5..8.0s -> 4.5s)
        f'tl.to(["#{p}-h1", "#{p}-pair"], {{opacity: 0, duration: 0.3}}, 3.4);',
        f'tl.fromTo("#{p}-h2", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.4, ease: "power3.out", immediateRender: false}}, 3.7);',
        f'tl.fromTo("#{p}-g50", {{opacity: 0, scale: 0.88, transformOrigin: "{cx}px {cy}px"}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "expo.out", immediateRender: false}}, 3.75);',
    ]
    for idx in range(idx50):
        t_n = 3.95 + (idx * 0.044)
        js.append(f'tl.fromTo("#{p}-l50-{idx}", {{opacity: 0}}, {{opacity: 0.75, duration: 0.2, immediateRender: false}}, {t_n:.2f});')
        js.append(
            f'tl.fromTo("#{p}-n50-{idx}", {{opacity: 0, scale: 0.3, transformOrigin: "50% 50%"}}, '
            f'{{opacity: 1, scale: 1, duration: 0.28, ease: "back.out(1.7)", immediateRender: false}}, {t_n:.2f});'
        )
    # 20 friends + Quantum scare (8.0..14.0s -> 6.0s!)
    js.extend([
        f'tl.to(["#{p}-h2", "#{p}-g50"], {{opacity: 0, duration: 0.3}}, 7.9);',
        f'tl.fromTo("#{p}-h3", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.4, ease: "power3.out", immediateRender: false}}, 8.2);',
        f'tl.fromTo("#{p}-g20", {{opacity: 0, scale: 0.9, transformOrigin: "{c2x}px {c2y}px"}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "expo.out", immediateRender: false}}, 8.25);',
    ])
    for j in range(20):
        t_j = 8.4 + j * 0.04
        js.append(f'tl.fromTo(["#{p}-sp{j}", "#{p}-f20-{j}"], {{opacity: 0}}, {{opacity: 1, duration: 0.25, immediateRender: false}}, {t_j:.2f});')
    js.extend([
        f'tl.fromTo("#{p}-qbadge", {{opacity: 0, scale: 1.25, transformOrigin: "540px 327px"}}, {{opacity: 1, scale: 1, duration: 0.28, ease: "expo.out", immediateRender: false}}, 9.65);',
        f'tl.fromTo("#{p}-qring", {{opacity: 0.9, attr: {{r: 40, "stroke-width": 22}}}}, {{opacity: 0, attr: {{r: 370, "stroke-width": 4}}, duration: 1.1, ease: "power2.out", immediateRender: false}}, 9.7);',
        f'tl.to("#{p}-qbadge", {{opacity: 0, duration: 0.3}}, 11.05);',
    ])
    for j in range(20):
        t_g = 10.6 + j * 0.035
        js.append(f'tl.to("#{p}-spg{j}", {{attr: {{"stroke-dashoffset": 0}}, duration: 0.45, ease: "power2.out"}}, {t_g:.2f});')
        js.append(f'tl.fromTo("#{p}-f20g-{j}", {{opacity: 0, scale: 0.2, transformOrigin: "50% 50%"}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.8)", immediateRender: false}}, {t_g + 0.25:.2f});')
    js.append(f'tl.fromTo("#{p}-calm", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.4, ease: "expo.out", immediateRender: false}}, 11.2);')

    return wrap_scene("proof", "", svg, js)


# ---------------------------------------------------------------- Scene 04: The playbook & growing understanding (45.0..59.8s = 14.8s, Editorial White)
def build_04_playbook():
    p = "pb"
    # 4 mini circles radiating from the Playbook at (540, 585)
    mini_centers = [(220, 460), (860, 460), (220, 725), (860, 725)]
    minis_svg = []
    for k, (mx, my) in enumerate(mini_centers):
        L = math.hypot(mx - 540, my - 585)
        minis_svg.append(
            f'<line id="{p}-ml{k}" x1="540" y1="585" x2="{mx}" y2="{my}" stroke="{BTC}" stroke-width="5" stroke-dasharray="{L:.1f}" stroke-dashoffset="{L:.1f}"/>'
        )
        pts = []
        for j in range(6):
            ang = 2 * math.pi * j / 6
            fx, fy = mx + 64 * math.cos(ang), my + 64 * math.sin(ang)
            pts.append(
                f'<line x1="{mx}" y1="{my}" x2="{fx:.1f}" y2="{fy:.1f}" stroke="#cbd5e1" stroke-width="3"/>'
                f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="11" fill="{WHITE}" stroke="{INK}" stroke-width="3.5"/>'
            )
        minis_svg.append(
            f'<g id="{p}-mc{k}" opacity="0">'
            f'{"".join(pts)}'
            f'<circle cx="{mx}" cy="{my}" r="22" fill="{INK}"/>'
            f'<circle cx="{mx}" cy="{my}" r="9" fill="{BTC}"/>'
            f'</g>'
        )

    # Understanding grows while they hold: DAY 1 first small buy, YEAR 2 learning, YEAR 6 one full cycle, YEAR 8 conviction.
    # The rings say when, the cards say what.
    rcx, rcy = 308, 668
    milestones = [
        (0, 56, BTC, BTC, False, 822, "First small buy"),
        (1, 118, "#ffd9a8", BTC, False, 704, "Learning"),
        (2, 180, "#ffebd0", BTC, False, 586, "Seen one full cycle"),
        (3, 242, "#fff7eb", BTC, True, 468, "Conviction"),
    ]
    rings_svg = []
    for m_idx, rad, rfill, rstroke, dashed, _, _ in reversed(milestones):
        dash_attr = ' stroke-dasharray="10 8"' if dashed else ""
        sw = 4 if dashed else (5 if m_idx in (1, 2) else 0)
        rings_svg.append(
            f'<circle id="{p}-kr{m_idx}" cx="{rcx}" cy="{rcy}" r="{rad}" fill="{rfill}" stroke="{rstroke}" stroke-width="{sw}"{dash_attr} opacity="0"/>'
        )
    # DAY 1 sits under the ₿ in the center; each year sits at the top of its own ring
    ring_labels_svg = [
        f'<text id="{p}-kl{m_idx}" x="{rcx}" y="{ly}" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="{fs}" fill="{INK}" opacity="0">{when}</text>'
        for m_idx, ly, fs, when in [
            (0, rcy + 29, 26, "DAY 1"),
            (1, rcy - 87 + 11, 30, "YEAR 2"),
            (2, rcy - 149 + 11, 30, "YEAR 6"),
            (3, rcy - 211 + 11, 30, "YEAR 8"),
        ]
    ]
    ring_anchors = [
        (308 + 56 * math.cos(math.radians(52)), 668 + 56 * math.sin(math.radians(52))),
        (308 + 118 * math.cos(math.radians(16)), 668 + 118 * math.sin(math.radians(16))),
        (308 + 180 * math.cos(math.radians(-18)), 668 + 180 * math.sin(math.radians(-18))),
        (308 + 242 * math.cos(math.radians(-46)), 668 + 242 * math.sin(math.radians(-46))),
    ]
    cards_out_svg = []
    for m_idx, _, _, _, _, cy_card, desc in milestones:
        ax, ay = ring_anchors[m_idx]
        is_top = (m_idx == 3)
        card_bg = INK if is_top else WHITE
        card_stroke = BTC if is_top else "#d1d5db"
        desc_fg = WHITE if is_top else INK
        cards_out_svg.append(
            f'<g id="{p}-km{m_idx}" opacity="0">'
            f'<path d="M {ax:.1f} {ay:.1f} L 580 {cy_card} L 604 {cy_card}" fill="none" stroke="{BTC}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="6" fill="{INK}" stroke="{WHITE}" stroke-width="2"/>'
            f'<rect x="604" y="{cy_card - 44}" width="408" height="88" rx="18" fill="{card_bg}" stroke="{card_stroke}" stroke-width="3.5"/>'
            f'<text x="640" y="{cy_card + 11}" font-family="Lato" font-weight="800" font-size="32" fill="{desc_fg}">{desc}</text>'
            f'</g>'
        )

    svg = f"""        <svg class="stage" data-layout-ignore viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
          <rect width="1080" height="1080" fill="{WHITE}"/>
          {dot_grid_svg("#e4e6eb", 44, 1.8)}

          <!-- Part B (2.4..8.5s): The Playbook radiating to small circles -->
          <g id="{p}-play" opacity="0">
            {''.join(minis_svg)}
            <g transform="translate(540, 585)">
              <g id="{p}-book">
                <rect x="-132" y="-92" width="264" height="184" rx="20" fill="{INK}"/>
                <path d="M -108 -68 L -4 -58 L -4 68 L -108 58 Z" fill="{WHITE}"/>
                <path d="M 108 -68 L 4 -58 L 4 68 L 108 58 Z" fill="{WHITE}"/>
                <line x1="-88" y1="-34" x2="-24" y2="-28" stroke="{BTC}" stroke-width="7" stroke-linecap="round"/>
                <line x1="-88" y1="-6" x2="-24" y2="0" stroke="#9ca3af" stroke-width="6" stroke-linecap="round"/>
                <line x1="-88" y1="22" x2="-34" y2="27" stroke="#9ca3af" stroke-width="6" stroke-linecap="round"/>
                <line x1="24" y1="-28" x2="88" y2="-34" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
                <line x1="24" y1="0" x2="88" y2="-6" stroke="#9ca3af" stroke-width="6" stroke-linecap="round"/>
                <line x1="24" y1="27" x2="78" y2="22" stroke="#9ca3af" stroke-width="6" stroke-linecap="round"/>
                <text x="0" y="132" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="34" letter-spacing="2" fill="{INK}">THE PLAYBOOK</text>
              </g>
            </g>
            <g id="{p}-toolpill" opacity="0">
              <rect x="92" y="886" width="896" height="96" rx="48" fill="#eef4ff" stroke="{SIG}" stroke-width="4"/>
              <circle cx="148" cy="934" r="14" fill="{SIG}"/>
              <text x="182" y="927" font-family="Lato" font-weight="800" font-size="27" fill="{INK}">Plus open tools, like our self-hosted Signal bot.</text>
              <text x="182" y="961" font-family="Lato" font-weight="700" font-size="24" fill="{SIG}">No company in the middle.</text>
            </g>
          </g>

          <!-- Part C (8.5..14.8s): Understanding grows while they hold -->
          <g id="{p}-out" opacity="0">
            {''.join(rings_svg)}
            <text id="{p}-kbtc" x="{rcx}" y="{rcy - 2}" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="44" fill="{WHITE}" opacity="0">₿</text>
            {''.join(ring_labels_svg)}
            {''.join(cards_out_svg)}
          </g>
        </svg>

        <!-- Part A (0..2.4s): Title beat -->
        <div id="{p}-title" style="position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 80px;" data-hold>
          <div id="{p}-t1" style="font-family: Oswald; font-weight: 700; font-size: 92px; line-height: 1.08; color: {INK};">Honest selling.</div>
          <div id="{p}-t2" style="font-family: Oswald; font-weight: 700; font-size: 92px; line-height: 1.08; color: {BTC_LIGHT_BG}; margin-top: 10px;">Not sermons.</div>
          <div id="{p}-tbar" style="width: 240px; height: 8px; border-radius: 4px; background: {INK}; margin-top: 32px;"></div>
        </div>

        <!-- Part B header (2.4..8.5s) -->
        <div id="{p}-hp" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: {INK}; font-size: 52px;">We are writing down how the best bitcoiners do this.</div>
          <div class="sub" style="color: {SLATE_DARK};">And handing the playbook to the rest.</div>
        </div>

        <!-- Part C header (8.5..14.8s): Understanding grows while they hold -->
        <div id="{p}-ho" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: {INK}; font-size: 55px;">Understanding grows while they hold.</div>
          <div class="sub" style="color: {SLATE_DARK};">What a bitcoiner builds with their circle.</div>
        </div>"""

    js = [
        # Hidden until their tweens start, so nothing shows early and blinks
        f'gsap.set(["#{p}-t1", "#{p}-t2", "#{p}-book"], {{opacity: 0}});',
        f'gsap.set("#{p}-tbar", {{scaleX: 0}});',
        # Part A: Honest selling. Not sermons. (0..2.4s)
        f'tl.fromTo("#{p}-t1", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.4, ease: "expo.out", immediateRender: false}}, 0.1);',
        f'tl.fromTo("#{p}-t2", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.4, ease: "expo.out", immediateRender: false}}, 0.45);',
        f'tl.fromTo("#{p}-tbar", {{scaleX: 0}}, {{scaleX: 1, duration: 0.35, ease: "power2.out", immediateRender: false}}, 0.75);',
        f'tl.to("#{p}-title", {{opacity: 0, scale: 0.94, duration: 0.28, ease: "power2.in"}}, 2.1);',

        # Part B: The Playbook & circles (2.4..8.5s)
        f'tl.fromTo("#{p}-hp", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.4, ease: "power3.out", immediateRender: false}}, 2.4);',
        f'tl.fromTo("#{p}-play", {{opacity: 0}}, {{opacity: 1, duration: 0.25, immediateRender: false}}, 2.45);',
        f'tl.fromTo("#{p}-book", {{scale: 0.72, opacity: 0, transformOrigin: "0px 0px"}}, {{scale: 1, opacity: 1, duration: 0.45, ease: "back.out(1.6)", immediateRender: false}}, 2.55);',
    ]
    for k in range(4):
        t_m = 3.15 + k * 0.22
        js.append(f'tl.to("#{p}-ml{k}", {{attr: {{"stroke-dashoffset": 0}}, duration: 0.45, ease: "power2.out"}}, {t_m:.2f});')
        js.append(f'tl.fromTo("#{p}-mc{k}", {{opacity: 0, scale: 0.6, transformOrigin: "50% 50%"}}, {{opacity: 1, scale: 1, duration: 0.38, ease: "back.out(1.5)", immediateRender: false}}, {t_m + 0.28:.2f});')
    js.extend([
        f'tl.fromTo("#{p}-toolpill", {{opacity: 0, y: 24}}, {{opacity: 1, y: 0, duration: 0.45, ease: "power3.out", immediateRender: false}}, 4.65);',

        # Part C: Understanding grows while they hold (8.5..14.8s = 6.3s calm hold)
        f'tl.to(["#{p}-hp", "#{p}-play"], {{opacity: 0, duration: 0.3}}, 8.2);',
        f'tl.fromTo("#{p}-ho", {{opacity: 0, y: 18}}, {{opacity: 1, y: 0, duration: 0.38, ease: "power3.out", immediateRender: false}}, 8.5);',
        f'tl.fromTo("#{p}-out", {{opacity: 0}}, {{opacity: 1, duration: 0.25, immediateRender: false}}, 8.55);',
        f'tl.fromTo(["#{p}-kr0", "#{p}-kbtc", "#{p}-kl0"], {{opacity: 0, scale: 0.4, svgOrigin: "{rcx} {rcy}"}}, {{opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.6)", immediateRender: false}}, 8.85);',
        f'tl.fromTo("#{p}-km0", {{opacity: 0, x: 20}}, {{opacity: 1, x: 0, duration: 0.32, ease: "power2.out", immediateRender: false}}, 8.98);',
        # Each year fades in at its final spot once its ring has nearly grown, so it never crosses the label inside it
        f'tl.fromTo("#{p}-kr1", {{opacity: 0, scale: 0.5, svgOrigin: "{rcx} {rcy}"}}, {{opacity: 1, scale: 1, duration: 0.38, ease: "power2.out", immediateRender: false}}, 9.6);',
        f'tl.fromTo("#{p}-kl1", {{opacity: 0}}, {{opacity: 1, duration: 0.25, ease: "power2.out", immediateRender: false}}, 9.82);',
        f'tl.fromTo("#{p}-km1", {{opacity: 0, x: 20}}, {{opacity: 1, x: 0, duration: 0.32, ease: "power2.out", immediateRender: false}}, 9.73);',
        f'tl.fromTo("#{p}-kr2", {{opacity: 0, scale: 0.65, svgOrigin: "{rcx} {rcy}"}}, {{opacity: 1, scale: 1, duration: 0.4, ease: "power2.out", immediateRender: false}}, 10.4);',
        f'tl.fromTo("#{p}-kl2", {{opacity: 0}}, {{opacity: 1, duration: 0.25, ease: "power2.out", immediateRender: false}}, 10.62);',
        f'tl.fromTo("#{p}-km2", {{opacity: 0, x: 20}}, {{opacity: 1, x: 0, duration: 0.32, ease: "power2.out", immediateRender: false}}, 10.53);',
        f'tl.fromTo("#{p}-kr3", {{opacity: 0, scale: 0.72, svgOrigin: "{rcx} {rcy}"}}, {{opacity: 1, scale: 1, duration: 0.44, ease: "power2.out", immediateRender: false}}, 11.2);',
        f'tl.fromTo("#{p}-kl3", {{opacity: 0}}, {{opacity: 1, duration: 0.25, ease: "power2.out", immediateRender: false}}, 11.42);',
        f'tl.fromTo("#{p}-km3", {{opacity: 0, x: 20}}, {{opacity: 1, x: 0, duration: 0.36, ease: "back.out(1.4)", immediateRender: false}}, 11.33);',
    ])
    return wrap_scene("playbook", "", svg, js)


# ---------------------------------------------------------------- Scene 05: The crash test (59.8..68.2s = 8.4s, White)
def build_05_test():
    p = "ts"
    svg = f"""        <svg class="stage" data-layout-ignore viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
          <rect width="1080" height="1080" fill="{WHITE}"/>
          {dot_grid_svg("#e4e6eb", 44, 1.8)}

          <circle id="{p}-ring" cx="540" cy="600" r="30" fill="none" stroke="{RED}" stroke-width="36" opacity="0"/>
          <g id="{p}-crash" opacity="0">
            <rect x="330" y="510" width="420" height="180" rx="90" fill="{RED}"/>
            <text x="540" y="644" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="126" fill="{WHITE}">-70%</text>
          </g>

          <g id="{p}-cards" opacity="0">
            <g id="{p}-ca">
              <rect x="110" y="380" width="860" height="190" rx="26" fill="{GREY_FILL}" stroke="#cbd5e1" stroke-width="4"/>
              <text x="164" y="468" font-family="Lato" font-weight="800" font-size="40" fill="{INK}">"Because you told me to."</text>
              <text x="164" y="520" font-family="Lato" font-weight="700" font-size="26" fill="{SLATE_DARK}">Borrowed conviction breaks in a bear market.</text>
              <line id="{p}-strike" x1="145" y1="455" x2="660" y2="455" stroke="{RED}" stroke-width="10" stroke-linecap="round" stroke-dasharray="520" stroke-dashoffset="520"/>
              <g transform="translate(812, 434) rotate(-6)">
                <g id="{p}-fail" opacity="0">
                  <rect x="-125" y="-32" width="250" height="64" rx="12" fill="{RED}"/>
                  <text x="0" y="12" text-anchor="middle" font-family="Oswald" font-weight="700" font-size="32" letter-spacing="1.5" fill="{WHITE}">DOES NOT COUNT</text>
                </g>
              </g>
            </g>

            <g id="{p}-cb" opacity="0">
              <rect x="110" y="620" width="860" height="210" rx="26" fill="{INK}" stroke="{BTC}" stroke-width="6"/>
              <circle cx="182" cy="725" r="34" fill="{GREEN}"/>
              <path d="M 167 725 L 178 737 L 199 712" fill="none" stroke="{WHITE}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
              <text x="242" y="712" font-family="Oswald" font-weight="700" font-size="44" fill="{WHITE}">"I understand it. My own choice."</text>
              <text x="242" y="766" font-family="Lato" font-weight="700" font-size="27" fill="{BTC}">That is the standard.</text>
            </g>
          </g>
        </svg>

        <div id="{p}-h1" class="hdr" style="opacity: 0;" data-hold>
          <div class="h1" style="color: {INK};">After a crash, ask your friend</div>
          <div class="h1 ol">why they still hold.</div>
        </div>"""

    js = [
        # Crash slam (0..2.7s)
        f'tl.fromTo("#{p}-h1", {{opacity: 0, y: 16}}, {{opacity: 1, y: 0, duration: 0.35, ease: "power3.out", immediateRender: false}}, 0.1);',
        f'tl.fromTo("#{p}-crash", {{opacity: 0, scale: 1.5, svgOrigin: "540 600"}}, {{opacity: 1, scale: 1, duration: 0.32, ease: "expo.out", immediateRender: false}}, 0.35);',
        f'tl.fromTo("#{p}-ring", {{opacity: 0.9, attr: {{r: 30, "stroke-width": 36}}}}, {{opacity: 0, attr: {{r: 520, "stroke-width": 6}}, duration: 1.2, ease: "power2.out", immediateRender: false}}, 0.4);',
        f'tl.to("#{p}-crash", {{opacity: 0, scale: 0.8, svgOrigin: "540 600", duration: 0.3}}, 2.4);',

        # Cards A & B (2.7..8.4s -> Card B holds a calm 3.3s!)
        f'tl.fromTo("#{p}-cards", {{opacity: 0}}, {{opacity: 1, duration: 0.25, immediateRender: false}}, 2.7);',
        f'tl.fromTo("#{p}-ca", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.35, ease: "power2.out", immediateRender: false}}, 2.7);',
        f'tl.to("#{p}-strike", {{attr: {{"stroke-dashoffset": 0}}, duration: 0.28, ease: "power2.out"}}, 3.95);',
        f'tl.fromTo("#{p}-fail", {{opacity: 0, scale: 1.35}}, {{opacity: 1, scale: 1, duration: 0.26, ease: "expo.out", immediateRender: false}}, 4.15);',
        f'tl.to("#{p}-ca", {{opacity: 0.46, duration: 0.35}}, 4.75);',
        f'tl.fromTo("#{p}-cb", {{opacity: 0, y: 28, scale: 0.95, transformOrigin: "540px 725px"}}, {{opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "back.out(1.4)", immediateRender: false}}, 5.05);',
    ]
    return wrap_scene("test", "", svg, js)


# ---------------------------------------------------------------- Scene 06: Rally (83.5..94.0s = 10.5s, Manifesto -> Honey Badger)
def build_06_rally():
    p = "rl"
    # Minimalist geometric honey badger emblem (clean flat editorial vector inside orange medallion)
    badger_svg = f"""
            <g transform="translate(540, 268)">
              <g id="{p}-badger" opacity="0">
                <circle r="76" fill="#26262e" stroke="{BTC}" stroke-width="5"/>
                <!-- Ears -->
                <circle cx="-36" cy="-22" r="13" fill="#141417" stroke="#e5e7eb" stroke-width="3"/>
                <circle cx="36" cy="-22" r="13" fill="#141417" stroke="#e5e7eb" stroke-width="3"/>
                <!-- Head silhouette -->
                <path d="M -42 -12 C -46 18, -28 42, 0 46 C 28 42, 46 18, 42 -12 C 36 -38, 18 -46, 0 -46 C -18 -46, -36 -38, -42 -12 Z" fill="#141417"/>
                <!-- Iconic silver-white honey badger crown / dorsal mantle -->
                <path d="M -38 -12 C -32 -36, -16 -46, 0 -46 C 16 -46, 32 -36, 38 -12 C 26 -18, 14 -20, 0 -20 C -14 -20, -26 -18, -38 -12 Z" fill="#eef1f5"/>
                <path d="M -22 -24 C -10 -12, 10 -12, 22 -24 C 12 -32, -12 -32, -22 -24 Z" fill="#d5dbe3"/>
                <!-- Fierce angled Bitcoin-orange eyes -->
                <polygon points="-26,-2 -8,4 -16,10 -28,6" fill="{BTC}"/>
                <polygon points="26,-2 8,4 16,10 28,6" fill="{BTC}"/>
                <!-- Snout & nose -->
                <ellipse cx="0" cy="24" rx="16" ry="12" fill="#2b2b34"/>
                <polygon points="-10,18 10,18 0,30" fill="#eef1f5"/>
              </g>
            </g>"""

    svg = f"""        <svg class="stage" data-layout-ignore viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
          <rect width="1080" height="1080" fill="{WHITE}"/>
          {dot_grid_svg("#e4e6eb", 44, 1.8, "dots-light")}

          <!-- Dark ink wipe for Slide 2 (Honey badger grit) -->
          <rect id="{p}-darkbg" width="1080" height="1080" fill="{INK}" opacity="0"/>
          <g id="{p}-darkgrid" opacity="0">
            {dot_grid_svg("#292932", 44, 1.7, "dots-dark")}
          </g>
          {badger_svg}
        </svg>

        <!-- Slide 1 (0.0..5.2s -> 83.5..88.7s): Core thesis + honest salespeople callout -->
        <div id="{p}-s1" style="position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 92px; text-align: center;" data-hold>
          <div id="{p}-s1a" style="font-family: Lato; font-weight: 800; font-size: 38px; line-height: 1.35; color: {SLATE_DARK}; opacity: 0;">
            Bitcoin is peer-to-peer cash.<br/>It should spread person to person.
          </div>
          <div id="{p}-s1bar" style="width: 150px; height: 7px; border-radius: 4px; background: {BTC}; margin: 44px 0;"></div>
          <div id="{p}-s1b" style="font-family: Oswald; font-weight: 700; font-size: 74px; line-height: 1.12; color: {INK}; opacity: 0;">
            Fewer toxic maxis.
          </div>
          <div id="{p}-s1c" style="font-family: Oswald; font-weight: 700; font-size: 74px; line-height: 1.12; color: {BTC_LIGHT_BG}; margin-top: 10px; opacity: 0;">
            More honest bitcoin salespeople.
          </div>
        </div>

        <!-- Slide 2 (5.2..10.5s -> 88.7..94.0s): Hard & necessary + Honey badgers -->
        <div id="{p}-s2" style="position: absolute; left: 84px; right: 84px; top: 392px; display: flex; flex-direction: column; align-items: center; text-align: center; opacity: 0;" data-hold>
          <div id="{p}-s2a" style="font-family: Oswald; font-weight: 600; font-size: 56px; line-height: 1.2; color: #ffffff;">
            Helping a friend start isn't easy.<br/>It's hard, and necessary.
          </div>
          <div id="{p}-s2bar" style="width: 170px; height: 7px; border-radius: 4px; background: {BTC}; margin: 42px 0 38px;"></div>
          <div id="{p}-s2b" style="font-family: Oswald; font-weight: 700; font-size: 84px; line-height: 1.08; color: {BTC}; letter-spacing: 0.01em; opacity: 0;">
            We are honey badgers.
          </div>
        </div>"""

    js = [
        # Hidden until their tweens start, so nothing shows early and blinks
        f'gsap.set("#{p}-s2a", {{opacity: 0}});',
        f'gsap.set(["#{p}-s1bar", "#{p}-s2bar"], {{scaleX: 0}});',
        # Slide 1 (0.0..5.2s)
        f'tl.fromTo("#{p}-s1a", {{opacity: 0, y: 18}}, {{opacity: 1, y: 0, duration: 0.42, ease: "power3.out", immediateRender: false}}, 0.15);',
        f'tl.fromTo("#{p}-s1bar", {{scaleX: 0}}, {{scaleX: 1, duration: 0.35, ease: "power2.out", immediateRender: false}}, 0.65);',
        f'tl.fromTo("#{p}-s1b", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.38, ease: "expo.out", immediateRender: false}}, 0.9);',
        f'tl.fromTo("#{p}-s1c", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.42, ease: "expo.out", immediateRender: false}}, 1.38);',
        # Transition to dark ink Slide 2 at 4.95s
        f'tl.to("#{p}-s1", {{opacity: 0, y: -16, duration: 0.28, ease: "power2.in"}}, 4.9);',
        f'tl.fromTo("#{p}-darkbg", {{opacity: 0}}, {{opacity: 1, duration: 0.35, ease: "power2.inOut", immediateRender: false}}, 5.05);',
        f'tl.fromTo("#{p}-darkgrid", {{opacity: 0}}, {{opacity: 1, duration: 0.3, immediateRender: false}}, 5.2);',
        f'tl.fromTo("#{p}-badger", {{opacity: 0, scale: 0.65, transformOrigin: "0px 0px"}}, {{opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.6)", immediateRender: false}}, 5.3);',
        f'tl.fromTo("#{p}-s2", {{opacity: 0}}, {{opacity: 1, duration: 0.1, immediateRender: false}}, 5.3);',
        f'tl.fromTo("#{p}-s2a", {{opacity: 0, y: 20}}, {{opacity: 1, y: 0, duration: 0.45, ease: "power3.out", immediateRender: false}}, 5.38);',
        f'tl.fromTo("#{p}-s2bar", {{scaleX: 0}}, {{scaleX: 1, duration: 0.35, ease: "power2.out", immediateRender: false}}, 6.15);',
        f'tl.fromTo("#{p}-s2b", {{opacity: 0, scale: 0.9, y: 18}}, {{opacity: 1, scale: 1, y: 0, duration: 0.45, ease: "expo.out", immediateRender: false}}, 6.45);',
    ]
    return wrap_scene("rally", "", svg, js)


# ---------------------------------------------------------------- Scene 07: End card (94.0..100.0s = 6.0s, White + Ink Card)
def build_06_end():
    p = "en"
    bg_circles = [
        (115, 140, 44), (960, 155, 50), (105, 540, 36),
        (975, 540, 38), (130, 935, 52), (950, 930, 46),
        (540, 102, 34), (540, 982, 34),
    ]
    bg_svg = []
    for k, (bx, by, br) in enumerate(bg_circles):
        spokes = "".join(
            f'<line x1="{bx}" y1="{by}" x2="{bx + br * math.cos(a):.1f}" y2="{by + br * math.sin(a):.1f}" stroke="#d8dde6" stroke-width="2.5"/>'
            f'<circle cx="{bx + br * math.cos(a):.1f}" cy="{by + br * math.sin(a):.1f}" r="5.5" fill="{WHITE}" stroke="#9ca3af" stroke-width="2"/>'
            for a in [i * math.pi / 3 for i in range(6)]
        )
        bg_svg.append(
            f'<g id="{p}-bg{k}" opacity="0">{spokes}'
            f'<circle cx="{bx}" cy="{by}" r="11" fill="{BTC}"/></g>'
        )

    svg = f"""        <svg class="stage" data-layout-ignore viewBox="0 0 1080 1080" xmlns="http://www.w3.org/2000/svg">
          <rect width="1080" height="1080" fill="{WHITE}"/>
          {dot_grid_svg("#e4e6eb", 44, 1.8)}
          {''.join(bg_svg)}
        </svg>

        <div id="{p}-card" style="position: absolute; left: 160px; top: 195px; width: 760px; height: 690px; background: {INK}; border-radius: 36px; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 54px 56px; text-align: center; box-shadow: 0 28px 70px rgba(27,27,31,0.18); opacity: 0;" data-hold>
          <div id="{p}-mark" style="font-family: Oswald; font-weight: 700; font-size: 184px; line-height: 1; color: {BTC}; letter-spacing: -0.02em;">BB</div>
          <div id="{p}-name" style="font-family: Oswald; font-weight: 600; font-size: 64px; line-height: 1.1; color: #ffffff; margin-top: 12px;">Bitcoin Buddy</div>
          <div id="{p}-tag" style="font-family: Lato; font-weight: 800; font-size: 32px; line-height: 1.25; color: {BTC}; margin-top: 14px;">One trusted person at a time.</div>
          <div id="{p}-div" style="width: 140px; height: 3px; background: #363640; margin: 30px 0 26px;"></div>
          <div id="{p}-cta" style="font-family: Lato; font-weight: 700; font-size: 28px; line-height: 1.38; color: #d5d8dc;">
            If you are the bitcoin friend in your circle,<br/>our DMs are open.
          </div>
          <div id="{p}-handle" style="margin-top: 28px; padding: 12px 28px; border-radius: 999px; background: #2a2a33; border: 2px solid #3c3c48; font-family: Lato; font-weight: 800; font-size: 28px; color: #ffffff;">
            <span style="color: {BTC};">@</span>bitcoinbuddyhq
          </div>
        </div>"""

    js = [
        # Hidden until their tweens start, so nothing shows early and blinks
        f'gsap.set(["#{p}-mark", "#{p}-name", "#{p}-tag", "#{p}-cta", "#{p}-handle"], {{opacity: 0}});',
        f'gsap.set("#{p}-div", {{scaleX: 0}});',
        f'tl.fromTo("#{p}-card", {{opacity: 0, scale: 0.88, y: 24}}, {{opacity: 1, scale: 1, y: 0, duration: 0.55, ease: "expo.out", immediateRender: false}}, 0.15);',
        f'tl.fromTo("#{p}-mark", {{opacity: 0, scale: 0.72}}, {{opacity: 1, scale: 1, duration: 0.48, ease: "back.out(1.6)", immediateRender: false}}, 0.35);',
        f'tl.fromTo("#{p}-name", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.38, ease: "power2.out", immediateRender: false}}, 0.72);',
        f'tl.fromTo("#{p}-tag", {{opacity: 0, y: 14}}, {{opacity: 1, y: 0, duration: 0.38, ease: "power2.out", immediateRender: false}}, 1.05);',
        f'tl.fromTo("#{p}-div", {{scaleX: 0}}, {{scaleX: 1, duration: 0.35, ease: "power2.out", immediateRender: false}}, 1.35);',
        f'tl.fromTo("#{p}-cta", {{opacity: 0, y: 12}}, {{opacity: 1, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false}}, 1.5);',
        f'tl.fromTo("#{p}-handle", {{opacity: 0, scale: 0.88}}, {{opacity: 1, scale: 1, duration: 0.38, ease: "back.out(1.5)", immediateRender: false}}, 1.9);',
    ]
    for k in range(len(bg_circles)):
        js.append(f'tl.fromTo("#{p}-bg{k}", {{opacity: 0, scale: 0.6, transformOrigin: "50% 50%"}}, {{opacity: 0.85, scale: 1, duration: 0.5, ease: "power2.out", immediateRender: false}}, {0.4 + k * 0.11:.2f});')
    return wrap_scene("end", "", svg, js)


# ---------------------------------------------------------------- index.html + sound alignment
FX = {
    "pop": ("pop.wav", 0.03, 0.25, 0.55),
    "whoosh": ("whoosh.wav", 0.16, 0.45, 0.48),
    "thud": ("thud.wav", 0.035, 0.38, 0.62),
    "chalk": ("chalk.wav", 0.06, 0.48, 0.50),
    "dawn": ("dawn.wav", 0.28, 1.35, 0.72),
    "shock": ("shock.wav", 0.04, 1.10, 0.68),
    "slash": ("slash.wav", 0.04, 0.28, 0.62),
    "chime": ("chime.wav", 0.04, 1.10, 0.65),
    "thruster": ("thruster.wav", 0.09, 1.35, 0.66),
}

CUES = [
    # Scene 01: The gap (0..10.5s)
    ("pop", 1.15, 0.52),
    ("pop", 2.40, 0.56),
    ("pop", 3.25, 0.56),
    ("whoosh", 4.90, 0.50),
    ("thud", 5.95, 0.58),
    ("thud", 6.85, 0.58),
    ("thud", 7.75, 0.62),

    # Scene 02: The bad pitch (10.5..31.0s)
    ("pop", 11.50, 0.50),
    ("thruster", 14.98, 0.68),  # Roadster cold-gas thruster jump over parked lineup!
    ("thud", 16.98, 0.52),      # Crisp tire touchdown
    ("thud", 18.95, 0.55),      # Tarp drops over car
    ("chalk", 19.65, 0.52),     # Aerodynamics equations 1
    ("chalk", 20.55, 0.52),     # Equations 2
    ("thud", 24.22, 0.50),      # Book 1: Monetary History
    ("thud", 24.40, 0.50),      # Book 2: Yap Island
    ("thud", 24.58, 0.52),      # Book 3: Bretton Woods
    ("thud", 24.76, 0.52),      # Book 4: WTF Happened in 1971
    ("thud", 24.94, 0.54),      # Book 5: Fall of Empires
    ("thud", 25.12, 0.54),      # Book 6: Austrian Economics
    ("thud", 25.30, 0.56),      # Book 7: Cantillon Effect
    ("thud", 25.48, 0.56),      # Book 8: Jekyll Island
    ("thud", 25.66, 0.58),      # Book 9: Fractional Reserve
    ("thud", 25.84, 0.60),      # Book 10: Byzantine Generals
    ("thud", 26.02, 0.70),      # Cap: 100 Hours of Study
    ("thud", 28.75, 0.50),      # "Our pitch is."

    # Scene 03: Proof (31.0..45.0s)
    ("dawn", 31.25, 0.75),      # Dark -> bright editorial white dawn
    ("pop", 34.95, 0.48),       # 50+ wave start
    ("pop", 35.90, 0.48),       # 50+ wave mid
    ("pop", 36.85, 0.48),       # 50+ wave outer
    ("shock", 40.68, 0.65),     # Quantum scare wave
    ("chime", 42.20, 0.55),     # Kept buying. Still friends.

    # Scene 04: The playbook & growing understanding (45.0..59.8s)
    ("whoosh", 45.10, 0.45),    # Honest selling. Not sermons.
    ("whoosh", 47.55, 0.48),    # Playbook opens
    ("pop", 48.43, 0.48),       # Mini circles radiate
    ("pop", 48.87, 0.48),
    ("pop", 49.65, 0.52),       # Open tools Signal bot pill
    ("pop", 53.85, 0.46),       # Day 1: first small buy
    ("pop", 54.60, 0.48),       # Year 2: learning
    ("pop", 55.40, 0.50),       # Year 6: seen one full cycle
    ("chime", 56.20, 0.58),     # Year 8: conviction

    # Scene 05: Crash test (59.8..68.2s)
    ("shock", 60.15, 0.72),     # -70% crash slam
    ("slash", 63.75, 0.66),     # "Because you told me to" crossed out
    ("chime", 64.85, 0.65),     # "I understand it. My own choice."

    # Scene 06: Manifesto & honey badger slides (68.2..78.7s)
    ("whoosh", 68.35, 0.48),    # Manifesto slide enters
    ("thud", 69.58, 0.56),      # "More honest bitcoin salespeople."
    ("whoosh", 73.25, 0.52),    # Shift to dark ink honey badger slide
    ("chime", 74.65, 0.66),     # "We are honey badgers."

    # Scene 07: End card (78.7..85.0s)
    ("chime", 79.05, 0.70),     # BB mark resolves
]


def build_index():
    rows = []
    for sid, s0, s1 in SCENES:
        rows.append(
            f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
            f'data-start="{num(s0)}" data-duration="{num(s1 - s0)}" data-track-index="1" '
            f'data-track-kind="graphics" data-width="{SIZE}" data-height="{SIZE}"></div>'
        )
    rows.append("")
    rows.append("      <!-- music beds: dark D-minor pulse (0..31s) -> bright D-major groove (31..85s) -->")
    rows.append(
        '      <audio id="music-dark" class="clip" src="assets/audio/dark_pulse.wav" '
        'data-start="0" data-duration="31.1" data-media-start="0" data-volume="0.58" data-fade-out="0.4" data-track-index="10"></audio>'
    )
    rows.append(
        '      <audio id="music-bright" class="clip" src="assets/audio/bright_mission.wav" '
        'data-start="31" data-duration="54" data-media-start="0" data-volume="0.58" data-fade-in="0.25" data-fade-out="1.2" data-track-index="11"></audio>'
    )
    rows.append("")
    rows.append("      <!-- sfx: each attack peak aligned 1 frame after its visual cue -->")
    lanes = {}
    placed = []
    for name, pic_t, vol in CUES:
        src, peak, dur, dvol = FX[name]
        st = max(0.0, round(pic_t + FRAME - peak, 3))
        placed.append((st, name, src, dur, vol if vol is not None else dvol))
    for k, (st, name, src, dur, vol) in enumerate(sorted(placed)):
        track = next(t for t in range(12, 40) if lanes.get(t, -1.0) <= st)
        lanes[track] = st + dur
        rows.append(
            f'      <audio id="sfx-{k:02d}-{name}" class="clip" src="assets/sfx/{src}" '
            f'data-start="{st:.3f}" data-duration="{num(dur)}" data-volume="{num(vol)}" data-track-index="{track}"></audio>'
        )

    body = "\n".join(rows)
    return f"""<!doctype html>
<html lang="en" data-resolution="square">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={SIZE}, height={SIZE}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {SIZE}px; height: {SIZE}px; overflow: hidden; background: {DARK}; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{num(TOTAL)}" data-width="{SIZE}" data-height="{SIZE}">
      <!-- scenes generated by build/scenes.py -->
{body}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


def main():
    os.makedirs(COMP_DIR, exist_ok=True)
    builders = {
        "gap": build_01_gap,
        "pitch": build_02_pitch,
        "proof": build_03_proof,
        "playbook": build_04_playbook,
        "test": build_05_test,
        "rally": build_06_rally,
        "end": build_06_end,
    }
    for sid, _, _ in SCENES:
        html = builders[sid]()
        path = os.path.join(COMP_DIR, f"{sid}.html")
        with open(path, "w") as f:
            f.write(html)
        print(f"wrote {sid}.html ({len(html)} bytes)")
    idx_html = build_index()
    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(idx_html)
    print(f"wrote index.html ({TOTAL}s, {len(CUES)} sfx cues)")


if __name__ == "__main__":
    main()
