"""Build the second cut from the original map geometry and the original MP4 mix."""
from html import escape
from pathlib import Path
import json
import math
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "build"))
import map as m

SCENES = [("flood", 0, 8.5), ("conversation", 8.5, 42), ("circles", 42, 60)]
# Camera position is the on-screen position of the hub, plus the map scale.
RING = (960, 614, .565)
PAIR = (445, 585, 1.55)
WORLD = (470, 647, .342)

# The same line connects each question to its answer. Times are absolute seconds.
# Start, end, speaker, words (hard breaks protect the phone-size read).
DIALOGUE = [
    (8.6, 14.1, "worry", ["Should I sell?", "Just tell me what to do."]),
    (15.0, 21.7, "you", ["If it fell by half,", "could you still sleep?"]),
    (18.1, 21.7, "mum", ["At that amount? No.", "Let’s start smaller."]),
    (22.5, 29.0, "you", ["I’m here, Mum.", "What scares you most?"]),
    (25.8, 33.0, "worry", ["What if it never", "comes back?"]),
    (29.3, 33.0, "you", ["It might not.", "Want me to call?"]),
    (34.0, 41.6, "you", ["How are you sleeping, Mum?"]),
    (36.9, 41.6, "mum", ["Just fine. I’m keeping mine.", "I can afford to lose the rest."]),
]

CSS = """
#root {position:relative; width:1920px; height:1080px; overflow:hidden; background:white;
  font:700 68px/1.15 Lato; color:#1b1b1f}
#root * {box-sizing:border-box}
.map {position:absolute; top:0; left:0; transform-origin:0 0}
.sign {position:absolute; left:120px; top:78px; padding:20px 38px 25px;
  background:#1b1b1f; color:white; font:600 76px/1.15 Oswald; border-radius:14px}
.sign b {font:inherit; color:#f7931a}
.note {position:absolute; font:700 66px/1.16 Lato; border-radius:40px;
  padding:26px 40px 30px; white-space:nowrap}
.you {left:155px; bottom:612px; background:#e9e9eb; transform-origin:22% 100%}
.mum,.worry {right:155px; top:740px; background:white; border:6px solid #2c6bed;
  transform-origin:76% 0}
.worry,.rush {border:6px solid #c0392b}
.rush {background:white; font-size:58px; padding:20px 32px 24px}
#drop {position:absolute; left:190px; top:435px; background:#c0392b; color:white;
  font:900 106px/1.05 Lato; padding:16px 48px 21px; border-radius:100px}
#closing {position:absolute; left:740px; top:175px; width:820px; height:730px;
  border-radius:30px; background:#1b1b1f; color:white; text-align:center; padding-top:248px}
#monogram {position:absolute; left:950px; top:207px; width:400px; text-align:center;
  color:#f7931a; font:700 190px/1.1 Oswald}
#brand {font:600 88px/1.25 Oswald}
#ask {margin:45px 0 28px; font:700 58px/1.16 Lato}
#handle {font:900 60px/1.15 Lato; color:#f7931a}
"""


def element(tag, **attrs):
    pairs = " ".join(f'{key.replace("_","-")}="{val}"' for key, val in attrs.items())
    return f'<{tag} {pairs}/>'


def dot(x, y, r, color="white", edge=m.INK, width=10):
    return element("circle", cx=round(x, 2), cy=round(y, 2), r=r, fill=color,
                   stroke=edge, stroke_width=width)


def line(pts, color, width, **attrs):
    return element("path", d=m.d_of(pts), stroke=color, fill="none", stroke_width=width,
                   stroke_linejoin="round", stroke_linecap="round", **attrs)


def label(x, y, text, size, color=m.INK):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="Lato" '
            f'font-size="{size}" font-weight="900" text-anchor="middle">{text}</text>')


def camera(view):
    x, y, z = view
    return dict(x=x-z*m.HUB[0], y=y-z*m.HUB[1], scale=z, transformOrigin="0 0")


def backdrop():
    yield f'<path d="{m.RIVER_D}" fill="{m.WATER}"/>'
    for cx, cy, rx, ry in [(880, 2760, 520, 250), (5000, 560, 430, 210)]:
        yield element("ellipse", cx=cx, cy=cy, rx=rx, ry=ry, fill=m.PARK)
    # Decorative streets cross behind the end card. They never connect to the wordmark.
    for route, color in zip(m.LINES, m.DRAIN):
        yield line(route, color, 22, data_layout_ignore="")
        yield line(route, "white", 11, data_layout_ignore="", stroke_dasharray="1 200", **{"class": "flow"})
    for x, y in m.DRAIN_ST:
        yield dot(x, y, 13, width=6)
    yield dot(*m.IX, 40, width=10)


def network():
    # Reuse the original layout, replacing the city labels with anonymous circles.
    yield '<defs><g id="mini">'
    yield dot(0, 0, 64, edge=m.BTC, width=8)
    for i in range(0, 12, 2):
        pts = [((x-m.HUB[0])/10, (y-m.HUB[1])/10) for x, y in m.spoke_pts(i)]
        yield line(pts, m.SIG, 4)
        yield dot(*pts[-1], 7, width=3)
    yield element("rect", x=-15, y=-8, width=30, height=16, rx=8, fill="white",
                  stroke=m.BTC, stroke_width=4)
    yield '</g></defs>'
    for k in m.MANY_ORDER:
        x, y, radius, _ = m.MANY[k]
        yield (f'<g transform="translate({x:.1f} {y:.1f}) scale({radius/64:.2f})">'
               '<g class="neighbour"><use href="#mini"/></g></g>')


def map_layers(sid):
    hx, hy = m.HUB
    yield f'<svg class="map" data-layout-allow-overflow width="{m.W}" height="{m.H}" xmlns="http://www.w3.org/2000/svg">'
    yield '<g class="rest">'
    yield from backdrop()
    if sid == "circles":
        yield "".join(network())
    for i in range(1, 12):
        yield line(m.spoke_pts(i), m.SIG, 10)
    yield '</g>'
    yield dot(hx, hy, m.RING, "none", m.BTC, 16)
    yield '<g class="rest">'
    for i in range(1, 12):
        yield f'<g class="station">{dot(*m.ring_pt(i), 28)}</g>'
    yield '</g>'
    yield line(m.spoke_pts(0), m.SIG, 10)
    if sid == "circles":
        # Two additional rings illustrate the helper's wider circle. No individual labels.
        for r, stops in [(803, 18), (966, 20)]:
            yield f'<g class="outer">{dot(hx,hy,r,"none",m.BTC,12)}'
            for j in range(stops):
                angle = j*math.tau/stops
                x, y = hx+r*math.cos(angle), hy+r*math.sin(angle)
                yield f'<g class="stop">{dot(x,y,22,width=8)}</g>'
            yield '</g>'
    if sid == "flood":
        yield f'<circle id="wave" cx="{hx}" cy="{hy}" r="48" fill="none" stroke="{m.RUST}" stroke-width="12"/>'
        for i in range(12):
            x, y = m.bubble_pt(i)
            yield f'<g id="q{i}">{dot(x,y,54,"white",m.RUST,8)}{label(x,y+30,"?",86,m.RUST)}</g>'
            yield line(m.spoke_pts(i), m.RUST, 36, id=f"in{i}", stroke_dasharray="1 9999")
    if sid == "conversation":
        for x in (1750, 1840, 1930):
            yield f'<g class="pause">{dot(x,hy,15,"white",m.SIG,6)}</g>'
        for i, (_, _, speaker, _) in enumerate(DIALOGUE):
            color = m.RUST if speaker == "worry" else m.SIG
            yield f'<g id="car{i}">{dot(hx,hy,18,color,"white",5)}</g>'
    yield dot(*m.ring_pt(0), 28)
    yield '<g class="roles">' + label(2270, 2025, "Mum", 68) + '</g>'
    yield element("rect", x=1360, y=1936, width=280, height=128, rx=64, fill="white",
                  stroke=m.BTC, stroke_width=12)
    yield '<g class="roles">' + label(hx, hy+26, "You", 76) + '</g>'
    if sid == "circles":
        yield '<g id="count">' + label(hx, hy+28, "50+", 90) + '</g>'
        yield ('<g id="tab"><rect x="1405" y="1810" width="190" height="120" rx="22" '
               'fill="white" stroke="#f7931a" stroke-width="10"/>'
               '<text x="1500" y="1905" fill="#aa5100" font-family="Oswald" '
               'font-weight="700" font-size="90" text-anchor="middle">BB</text></g>')
    yield '</svg>'


class Scene:
    def __init__(self, sid, start, end):
        self.sid, self.start, self.end = sid, start, end
        self.html = list(map_layers(sid))
        self.js = []
        self.move(".flow", start, end-start, dict(attr={"stroke-dashoffset":0}),
                  dict(attr={"stroke-dashoffset":-80*(end-start)}), "none")

    def move(self, sel, t, duration, before, after, ease="power3.out"):
        assert self.start <= t < t+duration <= self.end+.0001, (sel, t, duration)
        target = dict(after, duration=round(duration, 3), ease=ease, immediateRender=False)
        args = [json.dumps(a, separators=(",",":")) for a in [sel,before,target]]
        self.js.append(f'tl.fromTo({",".join(args)}, {round(t-self.start,3)});')

    def set(self, sel, **props):
        self.js.append(f'gsap.set("{sel}", {json.dumps(props)});')

    def appear(self, sel, t, end=None, scale=.88, anchor="50% 50%", duration=.27):
        self.set(sel, opacity=0, transformOrigin=anchor)
        self.move(sel, t, duration, dict(scale=scale,opacity=0), dict(scale=1,opacity=1))
        if end:
            self.move(sel, end-.18, .18, dict(opacity=1), dict(opacity=0), "power2.in")

    def sign(self, t, end, text):
        name = f"sign{round(t*10)}"
        self.html.append(f'<div id="{name}" class="sign" data-hold>{text}</div>')
        if t == 0:
            self.move("#"+name, end-.18, .18, dict(opacity=1), dict(opacity=0))
        else:
            self.appear("#"+name, t, end, .95, "0% 50%")

    def write(self):
        markup = "\n".join(self.html)
        script = "\n    ".join(self.js)
        (ROOT / "compositions" / f"{self.sid}.html").write_text(f"""<!doctype html>
<html lang="en">
<head><meta charset="utf-8"></head>
<body><template>
<style>{CSS}</style>
<div id="root" data-composition-id="{self.sid}" data-width="1920" data-height="1080">
{markup}
</div>
<script>
  (function () {{
    const tl = gsap.timeline({{paused:true}});
    {script}
    window.__timelines["{self.sid}"] = tl;
  }})();
</script>
</template></body>
</html>
""")


def flood(s):
    s.set(".map", **camera(RING))
    s.sign(0, 2.5, "You helped <b>12 people</b> buy bitcoin.")
    s.move(".rest .station", 0, .35, dict(scale=.25,opacity=.3,transformOrigin="50% 50%"),
           dict(scale=1,opacity=1,stagger=.13))
    s.sign(2.55, 5.35, "Then bitcoin crashes.")
    s.sign(5.43, 7.85, "Everyone turns to you.")
    s.html.append('<div id="drop">−50%</div>')
    s.appear("#drop", 2.45, 4.9, 1.4)
    s.set("#wave", opacity=0)
    s.move("#wave", 2.47, .72, dict(attr={"r":48},opacity=.9), dict(attr={"r":1320},opacity=0), "power1.out")
    for i in range(12):
        t = 3.18 + i*.28 if i < 6 else 4.8 + (i-6)*.36
        n = (i+6)%12
        s.appear(f"#q{n}", t, 7.87, .32)
        route = f"#in{n}"
        s.set(route, opacity=0)
        s.move(route, t+.10, .48, {"attr":{"stroke-dashoffset":-m.plen(m.bubble_path(n))},"opacity":1},
               {"attr":{"stroke-dashoffset":0},"opacity":1}, "power1.in")
        s.move(route, t+.58, .05, dict(opacity=1), dict(opacity=0))
    for j, (t, x, y, line1) in enumerate([
        (3.23, 1325, 315, "Is it gone?"), (3.77, 1460, 675, "Sell?"),
        (4.32, 1320, 835, "Are you up?"), (5.05, 146, 500, "How bad?"),
        (5.7, 240, 740, "Call me?"), (6.1, 208, 325, "Now what?")]):
        s.html.append(f'<div class="note rush" id="ask{j}" style="left:{x}px;top:{y}px">{line1}</div>')
        s.appear(f"#ask{j}", t, 7.72, .58)
    s.move(".map", 7.61, .84, camera(RING), camera(PAIR), "power3.inOut")
    s.move(".rest", 7.61, .81, dict(opacity=1), dict(opacity=.10))


def conversation(s):
    s.set(".map", **camera(PAIR))
    s.set(".rest", opacity=.10)
    s.sign(8.6, 11.35, "Mum texts you.")
    s.sign(11.46, 14.15, "What would you say?")
    s.set(".pause", opacity=0, transformOrigin="50% 50%")
    for at in (11.7, 21.74, 32.85):
        s.move(".pause", at, .14, dict(scale=.3,opacity=0), dict(scale=1,opacity=1,stagger=.11))
        out = 14.06 if at == 11.7 else at+.54
        s.move(".pause", out, .13, dict(scale=1,opacity=1), dict(scale=.3,opacity=0,stagger=.07))
    s.sign(14.4, 21.7, "Before her first buy")
    s.sign(22, 33, "Back to the crash")
    s.sign(33.4, 41.6, "Ten months later. Still down.")
    for i, (t, end, speaker, words) in enumerate(DIALOGUE):
        outgoing = speaker == "you"
        msg = "<br>".join(f'<span>{escape(row)}</span>' for row in words)
        tail = "M 445 482 L 398 418" if outgoing else "M 1437 636 L 1379 764"
        s.html.append(f'<div id="msg{i}" data-hold><svg width="1920" height="1080" '
                      f'style="position:absolute;left:0;top:0"><path d="{tail}" stroke="#1b1b1f" '
                      f'stroke-width="5" fill="none"/></svg><div class="note {speaker}">{msg}</div></div>')
        s.set(f"#msg{i}", opacity=0)
        s.move(f"#msg{i}", t, .18, dict(opacity=0), dict(opacity=1))
        s.move(f"#msg{i} .note", t, .27, dict(scale=.88), dict(scale=1))
        if len(words) == 2:
            second = f"#msg{i} span:last-child"
            s.set(second, opacity=0)
            s.move(second, t+.52, .21, dict(opacity=0), dict(opacity=1))
        s.move(f"#msg{i}", end-.18, .18, dict(opacity=1), dict(opacity=0))
        start, stop = (145,620) if outgoing else (620,145)
        s.set(f"#car{i}", opacity=0)
        s.move(f"#car{i}", t+.05, .54, dict(x=start,opacity=1), dict(x=stop,opacity=1), "power2.inOut")
        s.move(f"#car{i}", t+.59, .06, dict(opacity=1), dict(opacity=0))


def circles(s):
    s.set(".map", **camera(PAIR))
    s.move(".map", 42, 1, camera(PAIR), camera(RING), "power3.inOut")
    s.set(".rest", opacity=.10)
    s.move(".rest", 42.1, .9, dict(opacity=.10), dict(opacity=1))
    s.sign(42.6, 45.3, "She made her own call.")
    s.sign(45.5, 50.1, "One bitcoiner we know<br>has helped <b>over 50</b><br>people get started.")
    s.move(".roles", 45.18, .24, dict(opacity=1), dict(opacity=0))
    s.appear("#count", 46.1, 49.8, .65)
    s.set(".outer", opacity=0, transformOrigin="50% 50%")
    s.move(".outer", 46.1, .52, dict(scale=.74,opacity=0), dict(scale=1,opacity=1,stagger=.54))
    s.set(".stop", opacity=0, transformOrigin="50% 50%")
    s.move(".stop", 46.4, .29, dict(scale=.3,opacity=0), dict(scale=1,opacity=1,stagger=.059))
    s.move(".outer", 49.75, .54, dict(scale=1,opacity=1), dict(scale=.65,opacity=0), "power2.in")
    s.move(".map", 45.1, 1.1, camera(RING), camera((1350,555,.458)), "power2.inOut")
    s.appear("#tab", 49.65, 53.95, .35)
    s.move(".map", 49.93, 2.1, camera((1350,555,.458)), camera(WORLD), "power3.inOut")
    s.set(".neighbour", opacity=0, transformOrigin="50% 50%")
    s.move(".neighbour", 50.43, .45, dict(scale=.2,opacity=0), dict(scale=1,opacity=1,stagger=.022))
    s.sign(50.32, 53.99, "We’re turning stories like theirs<br>into a <b>playbook for bitcoiners.</b>")
    s.html.append("""<div id="closing" data-hold>
  <div id="brand">Bitcoin Buddy</div>
  <div id="ask">How did you help a friend<br>through a crash?</div>
  <div id="handle">DM @bitcoinbuddyhq</div>
</div><div id="monogram" data-hold>BB</div>""")
    s.appear("#closing", 54.08, scale=.88)
    s.set("#monogram", opacity=0)
    s.move("#monogram", 53.93, .68, dict(x=-680,y=293,scale=.16,opacity=1),
           dict(x=0,y=0,scale=1,opacity=1), "power3.inOut")
    for sel, t in [("#brand",54.56),("#ask",54.93),("#handle",55.35)]:
        s.appear(sel,t,scale=.94)


def build():
    (ROOT / "compositions").mkdir(exist_ok=True)
    (ROOT / "assets/audio").mkdir(parents=True, exist_ok=True)
    (ROOT / "renders").mkdir(exist_ok=True)
    clips = []
    for (sid, start, end), director in zip(SCENES, [flood, conversation, circles]):
        scene = Scene(sid, start, end)
        director(scene)
        scene.write()
        clips.append(f'<div id="{sid}" class="clip" data-composition-id="{sid}" '
                     f'data-composition-src="compositions/{sid}.html" data-start="{start}" '
                     f'data-duration="{end-start}" data-track-index="1" data-track-kind="graphics" '
                     f'data-width="1920" data-height="1080"></div>')
    # Use only the published mix. The source recording stays in the original video.
    source = ROOT.parent / "renders/bitcoin-buddy-launch-video.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(source), "-vn",
                    "-ar", "48000", str(ROOT / "assets/audio/launch.wav")], check=True)
    for n, (name, start, offset, duration, volume, fade_in, fade_out) in enumerate([
        ("crash", 0, 46.5, 13.7, 1, .08, .7),
        ("talk", 13.5, 0, 29.3, .85, .16, .65),
        ("outro", 42.5, 70.4, 17.5, .95, .4, .12),
    ]):
        clips.append(f'<audio class="clip" id="{name}" src="assets/audio/launch.wav" '
                     f'data-start="{start}" data-media-start="{offset}" data-duration="{duration}" '
                     f'data-volume="{volume}" data-fade-in="{fade_in}" data-fade-out="{fade_out}" '
                     f'data-track-index="{2+n%2}"></audio>')
    rows = "\n  ".join(clips)
    (ROOT / "index.html").write_text(f"""<!doctype html>
<html lang="en" data-resolution="landscape">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=1920, height=1080">
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
  <style>
    * {{margin:0; padding:0; box-sizing:border-box}}
    html,body,#root {{width:1920px; height:1080px; overflow:hidden; background:white}}
    #root,.clip {{position:absolute; inset:0}}
  </style>
</head>
<body>
<div id="root" data-composition-id="main" data-width="1920" data-height="1080" data-start="0" data-duration="60">
  {rows}
</div>
<script>window.__timelines["main"] = gsap.timeline({{paused:true}});</script>
</body>
</html>
""")


if __name__ == "__main__":
    build()
