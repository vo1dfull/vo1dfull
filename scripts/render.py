#!/usr/bin/env python3
"""Draws every picture on the profile as an animated SVG. Standard library only.

    python scripts/render.py art      -> assets/*.svg          (banner + project art)
    python scripts/render.py galaxy   -> dist/galaxy-*.svg     (live commit counts)

Each picture comes in a dark and a light version with a transparent background,
and holds still for people who turned animations off.
"""
import argparse, datetime as dt, json, math, os, random, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONT = json.loads((ROOT / "scripts" / "glyphs.json").read_text(encoding="utf-8"))

# The planets in the galaxy, inside to outside. Add a repo here and it gets an orbit.
REPOS = ["offerhound", "security-lab", "rust-systems-lab"]

THEMES = {
    "dark":  dict(ink="#e9e6e8", soft="#8f98a3", faint="#4a525d", rose="#e39ab8", glow="#b4627f",
                  void="#010203", body="#161c25", dim="#465060", lit="#efebed", blush="#e39ab8", hot="#fbe3ec", page="#0d1117", star="#c9ced6"),
    "light": dict(ink="#1c2026", soft="#5d6672", faint="#b9c0c9", rose="#b8436d", glow="#e7a9bf",
                  void="#14171c", body="#1b2028", dim="#4d5766", lit="#fbf6f8", blush="#ee9dbc", hot="#8f2149", page="#ffffff", star="#59626e"),
}


# ---------------------------------------------------------------- helpers

def n(v):
    """Short number: 12.30 -> 12.3, 4.0 -> 4"""
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Canvas:
    def __init__(self, w, h, title):
        self.w, self.h, self.title = w, h, title
        self.body, self.css, self.defs, self.used = [], [], [], {}

    def add(self, *parts):
        self.body.extend(parts)

    def text(self, s, x, y, size, fill, weight="regular", anchor="start", extra=""):
        """Set text as outlines, so it looks the same on every device."""
        f = FONT[weight]
        if anchor != "start":
            width = len(s) * f["advance"] * size / 1000
            x -= width / 2 if anchor == "middle" else width
        uses = []
        for i, c in enumerate(s):
            if c == " ":
                continue
            gid = f"{weight[0]}{ord(c):x}"
            self.used[gid] = f["glyphs"][c]
            uses.append(f'<use href="#{gid}" x="{i * f["advance"]}"/>')
        k = f"{size / 1000:.4f}".rstrip("0")
        return f'<g transform="translate({n(x)} {n(y)}) scale({k})" fill="{fill}" {extra}>{"".join(uses)}</g>'

    def svg(self):
        glyphs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.used.items()))
        # Anything that moves goes in self.css, and only runs when motion is welcome.
        style = "@media (prefers-reduced-motion:no-preference){" + "".join(self.css) + "}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}" role="img"><title>{self.title}</title>'
                f'<style>{style}</style><defs>{glyphs}{"".join(self.defs)}</defs>'
                f'{"".join(self.body)}</svg>\n')


def step(dx, dy):
    """A relative move, written as short as SVG allows: m.4-1.2"""
    dx, dy = (n(v).replace("0.", ".") if abs(v) < 1 else n(v) for v in (dx, dy))
    return f"m{dx}{'' if dy[0] == '-' else ' '}{dy}"


def dots(points):
    """Many round dots in one path: zero-length strokes with round caps."""
    out, px, py = [], 0.0, 0.0
    for x, y in points:
        x, y = round(x, 1), round(y, 1)
        out.append(step(x - px, y - py) + "h0")
        px, py = x, y
    return "".join(out)


def specks(points, size):
    """Like dots(), but square: each is a stroke as long as it is wide. When tiny they look the same,
    and browsers draw thousands of them twice as fast."""
    out, px, py = [], 0.0, 0.0
    for x, y in points:
        x, y = round(x - size / 2, 1), round(y, 1)
        out.append(step(x - px, y - py) + f"h{n(size)}")
        px, py = round(x + size, 1), y
    return "".join(out)


# ---------------------------------------------------------------- banner

def banner(t):
    """The o in vo1dfull is the void. Curiosity falls in, systems come out."""
    c = Canvas(1200, 400, "vo1dfull: curiosity in ; systems out")
    rng = random.Random(11)
    size, base = 204, 240
    adv = FONT["word"]["advance"] * size / 1000
    x0 = (1200 - adv * 8) / 2 + 10
    ox, oy, r = x0 + adv * 1.5 - 8, base - FONT["word"]["x"] * size / 2000, 46

    c.defs.append(
        f'<radialGradient id="halo"><stop offset="0" stop-color="{t["glow"]}" stop-opacity=".6"/>'
        f'<stop offset=".35" stop-color="{t["glow"]}" stop-opacity=".22"/><stop offset=".65" stop-color="{t["glow"]}" stop-opacity=".05"/>'
        f'<stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="fade" x1="{n(ox)}" x2="1200" y1="0" y2="0" gradientUnits="userSpaceOnUse">'
        '<stop offset=".05" stop-color="#fff" stop-opacity="0"/><stop offset=".2" stop-color="#fff"/>'
        '<stop offset=".7" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<mask id="m"><rect width="1200" height="400" fill="url(#fade)"/></mask>'
        '<clipPath id="front"><rect x="-260" y="0" width="520" height="200"/></clipPath>')

    # Systems out: even lanes of evenly spaced dots.
    lanes = []
    for i in range(11):
        y = 44 + i * 26
        lanes.append(f"M{n(ox)} {n(oy)}C{n(ox + 110)} {n(oy)} {n(ox + 90)} {y} {n(ox + 250)} {y}H1200")
    c.add(f'<g mask="url(#m)"><path class="out" d="{"".join(lanes)}" fill="none" stroke="{t["soft"]}" '
          'stroke-width="3" stroke-linecap="round" stroke-dasharray="0 26" opacity=".62"/></g>')
    c.css.append("@keyframes out{to{stroke-dashoffset:-26}}.out{animation:out 2.6s linear infinite}")

    # Curiosity in: no two paths alike.
    for i in range(46):
        a = rng.uniform(math.radians(95), math.radians(275))
        d = rng.uniform(190, 420)
        sx, sy = ox + math.cos(a) * d, oy + math.sin(a) * d * .78
        b = a + rng.uniform(.5, 1.1)
        qx, qy = ox + math.cos(b) * d * .55, oy + math.sin(b) * d * .5
        dur, off = rng.uniform(7, 17), rng.uniform(0, 1)
        col = t["rose"] if rng.random() < .4 else t["star"]
        c.add(f'<path class="in" pathLength="100" d="M{n(sx)} {n(sy)}Q{n(qx)} {n(qy)} {n(ox)} {n(oy)}" fill="none" '
              f'stroke="{col}" stroke-width="{n(rng.uniform(1.8, 4.6))}" stroke-linecap="round" '
              f'stroke-dasharray="0 100" stroke-dashoffset="{n(-off * 88)}" '
              f'style="animation-duration:{n(dur)}s;animation-delay:{n(-off * dur)}s"/>')
    c.css.append("@keyframes in{0%{stroke-dashoffset:0;opacity:0}15%{opacity:.9}85%{opacity:.9}"
                 "to{stroke-dashoffset:-99;opacity:0}}.in{animation:in 9s cubic-bezier(.5,0,.9,.6) infinite}")

    # The void and its disk. The same spinning disk is drawn twice: behind the hole, then in front.
    disk = {}
    for _ in range(900):
        q = rng.random() ** 1.7
        rad, a = r * 1.3 + q * 96, rng.uniform(0, math.tau)
        disk.setdefault(0 if q < .18 else 1 if q < .5 else 2, []).append((math.cos(a) * rad, math.sin(a) * rad))
    spin = "".join(
        f'<path class="d{k}" d="{dots(p)}" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity="{o}"/>'
        for (k, p), (col, w, o) in zip(sorted(disk.items()),
                                       ((t["hot"], 4.6, 1), (t["rose"], 4.2, .95), (t["rose"], 3.4, .6))))
    c.css.append("@keyframes spin{to{transform:rotate(360deg)}}" + "".join(
        f".d{k}{{animation:spin {s}s linear infinite}}" for k, s in ((0, 9), (1, 16), (2, 28))))
    tilt = f'transform="translate({n(ox)} {n(oy)}) rotate(-17)"'

    c.add(f'<circle cx="{n(ox)}" cy="{n(oy)}" r="165" fill="url(#halo)"/>')
    for i, ch in enumerate("vo1dfull"):
        if ch != "o":
            nudge = -14 if ch == "v" else 0
            c.add(c.text(ch, x0 + adv * i + nudge, base, size, t["ink"], "word"))
    c.add(f'<g {tilt}><g transform="scale(1 .34)">{spin}</g></g>',
          f'<circle cx="{n(ox)}" cy="{n(oy)}" r="{r}" fill="{t["void"]}" stroke="{t["rose"]}" stroke-width="3.5"/>',
          f'<g {tilt}><g clip-path="url(#front)"><g transform="scale(1 .34)">{spin}</g></g></g>')

    c.add(c.text("curiosity in ; systems out", 600, 338, 30, t["soft"], "regular", "middle"))
    return c.svg()


# ---------------------------------------------------------------- planets

def sphere(count, r):
    """Evenly spread dots over a disc, the way seeds sit in a sunflower."""
    golden = math.pi * (3 - math.sqrt(5))
    return [(r * math.sqrt((i + .5) / count) * math.cos(i * golden),
             r * math.sqrt((i + .5) / count) * math.sin(i * golden)) for i in range(count)]


def planet(t, x, y, r, count, lit, sun=0, colour=None, ring=False):
    """A dotted planet. `lit` is how many of its dots are on the side facing the sun (angle in degrees)."""
    s, c = math.sin(math.radians(sun)), math.cos(math.radians(sun))

    def sunward(p):
        u, v = p[0] * c + p[1] * s, p[1] * c - p[0] * s
        return u / math.sqrt(max(r * r - v * v, 1e-6))

    tidy = lambda ps: sorted(ps, key=lambda p: (round(p[1] / 4), p[0]))     # neighbours together, smaller file
    pts = sorted(sphere(count, r - 3), key=sunward)
    gap = math.sqrt(math.pi * r * r / count)
    path = lambda ps, col, w: f'<path d="{specks(tidy(ps), round(w, 1))}" stroke="{col}" stroke-width="{n(w)}"/>' if ps else ""
    half = lambda sweep: (f'<path d="M{n(-r * 1.75)} 0A{n(r * 1.75)} {n(r * .42)} 0 0 {sweep} {n(r * 1.75)} 0" fill="none" '
                          f'stroke="{t["soft"]}" stroke-width="3" transform="rotate(-18)"/>') if ring else ""
    return (f'<g transform="translate({n(x)} {n(y)})">{half(1)}<circle r="{n(r)}" fill="{t["body"]}"/>'
            + path(pts[:count - lit], t["dim"], gap * .45) + path(pts[count - lit:], colour or t["lit"], gap * .62)
            + half(0) + "</g>")


def slingshot(stops):
    """A route that swings around each (x, y, radius, turn) and leaves along a straight line to the next.
    turn is 1 for clockwise, -1 for anticlockwise. It ends with a lap around the last stop."""
    legs = []
    for (ax, ay, ar, at), (bx, by, br, bt) in zip(stops, stops[1:]):
        dist, k = math.hypot(bx - ax, by - ay), bt * br - at * ar
        a = math.atan2(by - ay, bx - ax) - math.asin(k / dist)      # heading of the line touching both circles
        ux, uy = math.sin(a), -math.cos(a)
        legs.append(((ax + at * ar * ux, ay + at * ar * uy), (bx + bt * br * ux, by + bt * br * uy)))
    angle = lambda c, q: math.atan2(q[1] - c[1], q[0] - c[0])
    x, y, r, turn = stops[0]
    start = angle(stops[0], legs[0][0]) - turn * math.radians(150)
    d, here = f"M{n(x + r * math.cos(start))} {n(y + r * math.sin(start))}", start
    for i, (x, y, r, turn) in enumerate(stops):
        last = i == len(stops) - 1
        end = here + turn * math.radians(300) if last else angle(stops[i], legs[i][0])
        swept = (turn * (end - here)) % math.tau
        d += (f"A{n(r)} {n(r)} 0 {int(swept > math.pi)} {int(turn > 0)} "
              f"{n(x + r * math.cos(end))} {n(y + r * math.sin(end))}")
        if not last:
            d += f"L{n(legs[i][1][0])} {n(legs[i][1][1])}"
            here = angle(stops[i + 1], legs[i][1])
    return d


def offerhound(t):
    """A real run on 2 December 2026. One dot per job, so the planets are to scale.
    The lit side of each planet is what moved on to the next one."""
    steps = [(8188, "jobs found", 182), (2640, "still fresh", 486), (968, "right level", 694),
             (234, "right role", 870), (22, "good matches", 1072)]
    c = Canvas(1200, 452, "One real run as planets to scale: " + ", ".join(f"{k:,} {label}" for k, label, _ in steps))
    cy, biggest = 180, 172
    size = lambda count: biggest * math.sqrt(count / steps[0][0])

    c.add(f'<path d="M{steps[0][2]} {cy}H{steps[-1][2] - 76}" stroke="{t["faint"]}" stroke-width="1.6"/>')
    for (total, _, x), (kept, *_) in zip(steps, steps[1:]):
        c.add(planet(t, x, cy, size(total), total, kept))

    total, _, x = steps[-1]
    c.add(f'<g transform="translate({x} {cy})">')
    for k, (moons, orbit, r, secs) in enumerate(((8, 42, 6.2, 40), (14, 76, 6.2, 70))):
        c.add(f'<circle r="{orbit}" fill="none" stroke="{t["faint"]}" stroke-width="1.6"/><g class="m{k}">' + "".join(
            f'<circle cx="{n(orbit * math.cos(math.tau * i / moons))}" cy="{n(orbit * math.sin(math.tau * i / moons))}" '
            f'r="{r}" fill="{t["rose"]}"/>' for i in range(moons)) + "</g>")
        c.css.append(f".m{k}{{animation:spin {secs}s linear infinite}}")
    c.css.append("@keyframes spin{to{transform:rotate(360deg)}}")
    c.add(f'<circle r="{n(size(total) + 2)}" fill="{t["ink"]}"/></g>')

    for i, (total, label, x) in enumerate(steps):
        c.add(c.text(f"{total:,}", x, 404, 46, t["rose"] if i == 4 else t["ink"], "bold", "middle"),
              c.text(label, x, 438, 21, t["soft"], "regular", "middle"))
    return c.svg()


def sizehound(t):
    """The example drive from the sizehound repo as a ringed planet. The area of a ring is the space a folder takes."""
    folders = [(177.5, "Games"), (134.3, "Users"), (44.9, "Virtual Machines"), (30.3, "Backups"), (74.9, "everything else")]
    c = Canvas(1200, 392, "A drive as a ringed planet: " + ", ".join(f"{name} {gib:.0f} GiB" for gib, name in folders))
    cx, cy, size, tilt, squash, inner, outer, gap = 424, 196, 88, 14, .33, 120, 414, 12
    rng = random.Random(4)

    # Ring edges, so that every GiB gets the same area and the last ring ends at `outer`.
    def edges(per_gib):
        out, r = [], inner
        for gib, _ in folders:
            end = math.sqrt(r * r + gib * per_gib)
            out.append((r, end))
            r = end + gap
        return out
    lo, hi = 1, 2000
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if edges(mid)[-1][1] < outer else (lo, mid)
    rings = edges(lo)

    back, front = [], []
    for k, (a, b) in enumerate(rings):
        lets = max(2, round((b - a) / 6.6))
        col = t["rose"] if k == 0 else t["star"]
        for i in range(lets):
            r = a + (i + .5) * (b - a) / lets
            count = round(math.pi * r * .74 / 7)                  # specks on half a lap
            phase, lap = rng.random(), 1.1 + k * .5                 # start each one somewhere else, or they line up
            look = (f'class="r{k}" style="animation-delay:{-phase * lap:.2f}s" stroke-dashoffset="{-phase:.2f}" pathLength="{count}" fill="none" stroke="{col}" stroke-width="3" '
                    f'stroke-dasharray=".46 .54" opacity="{n(rng.uniform(.55, 1))}"')
            back.append(f'<path {look} d="M{n(-r)} 0A{n(r)} {n(r * squash)} 0 0 1 {n(r)} 0"/>')
            front.append(f'<path {look} d="M{n(r)} 0A{n(r)} {n(r * squash)} 0 0 1 {n(-r)} 0"/>')
        c.css.append(f".r{k}{{animation:lap {n(1.1 + k * .5)}s linear infinite}}")
    c.css.append("@keyframes lap{from{stroke-dashoffset:0}to{stroke-dashoffset:-1}}")
    place = f'<g transform="translate({cx} {cy}) rotate({tilt})">'
    count = round(math.pi * size * size / 11)
    # Where the nearest ring crosses the planet, dim the planet so the ring reads as in front.
    a, b = rings[0]
    c.defs.append(f'<clipPath id="p"><circle r="{size}"/></clipPath>')
    cover = (f'<path clip-path="url(#p)" fill="{t["body"]}" opacity=".86" d="M{n(b)} 0A{n(b)} {n(b * squash)} 0 0 1 {n(-b)} 0'
             f'H{n(-a)}A{n(a)} {n(a * squash)} 0 0 0 {n(a)} 0Z"/>')
    c.add(place, *back, "</g>", planet(t, cx, cy, size, count, round(count * .56), -145), place, cover, *front, "</g>")

    # A line from the middle of each ring to its label.
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    for k, ((a, b), (gib, name)) in enumerate(zip(rings, folders)):
        r, y = (a + b) / 2, (62, 142, 208, 274, 340)[k]
        x1, y1 = cx + r * ca, cy + r * sa
        col, big = (t["rose"], 46) if k == 0 else (t["ink"], 30)
        c.add(f'<path d="M{n(x1)} {n(y1)}L846 {y}H866" fill="none" stroke="{t["ink"]}" stroke-width="1.8"/>'
              f'<circle cx="{n(x1)}" cy="{n(y1)}" r="5.5" fill="{t["ink"]}"/>')
        number = f"{gib:.0f} GiB"
        c.add(c.text(number, 878, y + big * .35, big, col, "bold"),
              c.text(name, 878 + len(number) * .586 * big + 14, y + big * .35, 21, t["soft"]))
    return c.svg()


def threathunter(t):
    """The sample run. Each planet is something the attacker did, in order. The asteroids are the other 7 findings."""
    c = Canvas(1200, 376, "10 planets joined by one route, and 7 asteroids that have nothing to do with it.")
    # x, y, radius, label, label side, share of the planet that is lit, ring
    stops = [(106, 176, 46, "password guessing", 1, .55, False), (244, 116, 30, "root login", -1, .5, False),
             (356, 262, 24, "new root account", 1, .5, True), (502, 136, 35, "watchdog script", -1, .62, False),
             (650, 240, 50, "implant hides in memory", 1, .09, False), (786, 122, 23, "backdated cron job", -1, .5, True),
             (890, 222, 19, "", -1, .5, False), (970, 306, 26, "", 1, .6, False), (1046, 160, 23, "+4 more", -1, .5, False),
             (1142, 252, 31, "", 1, .5, False)]
    rocks = [(36, 348), (92, 52), (378, 40), (640, 46), (966, 52), (852, 346), (1166, 96)]
    room = lambda r, ring: r * 1.9 + 4 if ring else r + 10          # how wide the route swings

    route = slingshot([(x, y, room(r, ring), -side if i else 1) for i, (x, y, r, _, side, _, ring) in enumerate(stops)])
    c.add(f'<path d="{route}" fill="none" stroke="{t["rose"]}" stroke-width="2.6" stroke-linecap="round"/>')
    for cls, dash, w in (("tail", "2.2 97.8", 5), ("head", "0 100", 11)):
        c.add(f'<path class="comet {cls}" pathLength="100" d="{route}" fill="none" stroke="{t["hot"]}" stroke-width="{w}" '
              f'stroke-linecap="round" stroke-dasharray="{dash}"/>')
    # The head sits at the front end of the tail.
    c.css.append("@keyframes tail{from{stroke-dashoffset:0}to{stroke-dashoffset:-97.8}}"
                 "@keyframes head{from{stroke-dashoffset:-2.2}to{stroke-dashoffset:-100}}"
                 ".tail{animation:tail 18s linear infinite}.head{animation:head 18s linear infinite}")

    rng = random.Random(8)
    for x, y in rocks:
        corners = [(x + math.cos(a) * r, y + math.sin(a) * r) for a, r in
                   ((math.tau * i / 8 + rng.uniform(-.25, .25), rng.uniform(7, 12)) for i in range(8))]
        c.add(f'<path d="M{"L".join(f"{n(px)} {n(py)}" for px, py in corners)}Z" fill="{t["body"]}" stroke="{t["soft"]}" '
              'stroke-width="2" stroke-linejoin="round"/>')
    c.add(c.text("unrelated", rocks[0][0] + 22, rocks[0][1] + 6, 19, t["soft"]))

    for i, (x, y, r, label, side, share, ring) in enumerate(stops):
        count = round(math.pi * r * r / 11)
        c.add(planet(t, x, y, r, count, round(count * share), -145, t["blush"] if i == 0 else None, ring))
        if label:
            width = len(label) * FONT["regular"]["advance"] * 21 / 1000
            c.add(c.text(label, max(x - width / 2, 4), y + room(r, ring) + 28 if side > 0 else y - room(r, ring) - 13, 21, t["soft"]))
    return c.svg()


# ---------------------------------------------------------------- galaxy

def galaxy(t, data):
    """A turning spiral with one planet per repo. Planet size follows commits in the last 12 months."""
    c = Canvas(1200, 560, "My repositories as planets: " +
               ", ".join(f"{r['name']} ({r['commits']} commits)" for r in data["repos"]))
    rng, cx, cy, k, tilt = random.Random(3), 600, 257, .44, -14
    layers = {"core": [], "rose": [], "star": [], "dust": []}
    for _ in range(700):
        rad, a = abs(rng.gauss(0, 46)), rng.uniform(0, math.tau)
        layers["core"].append((math.cos(a) * rad, math.sin(a) * rad))
    for i in range(2900):
        q = rng.random() ** 1.05
        rad = 26 + q * 440
        a = math.log(rad / 26) * 2.7 + (i % 2) * math.pi + rng.gauss(0, .24)
        p = (math.cos(a) * rad + rng.gauss(0, 7), math.sin(a) * rad + rng.gauss(0, 7))
        layers[rng.choices(("rose", "star", "dust"), (34, 26, 40))[0]].append(p)
    for _ in range(260):
        rad, a = 470 * math.sqrt(rng.random()), rng.uniform(0, math.tau)
        layers["dust"].append((math.cos(a) * rad, math.sin(a) * rad))

    c.defs.append(f'<radialGradient id="halo"><stop offset="0" stop-color="{t["glow"]}" stop-opacity=".6"/>'
                  f'<stop offset=".45" stop-color="{t["glow"]}" stop-opacity=".2"/>'
                  f'<stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient>')
    plane = f'transform="translate({cx} {cy}) rotate({tilt}) scale(1 {k})"'
    look = {"dust": (t["soft"], 2.6, .6), "rose": (t["rose"], 3.8, .8), "star": (t["star"], 3.6, .85), "core": (t["hot"], 3.8, .85)}
    c.add(f'<g {plane}><circle r="420" fill="url(#halo)" opacity=".75"/><g class="g">' + "".join(
        f'<path d="{dots(layers[name])}" stroke="{col}" stroke-width="{w}" stroke-linecap="round" opacity="{o}"/>'
        for name, (col, w, o) in look.items()) + "</g></g>")
    c.css.append("@keyframes spin{to{transform:rotate(360deg)}}.g{animation:spin 260s linear infinite}")

    # Spin the plane, then undo every turn at the planet so its label stays upright.
    top = max([r["commits"] for r in data["repos"]] + [1])
    count = len(data["repos"])
    c.css.append("@keyframes o{from{transform:rotate(var(--a))}to{transform:rotate(calc(var(--a) + 360deg))}}"
                 "@keyframes u{from{transform:rotate(calc(0deg - var(--a)))}to{transform:rotate(calc(-360deg - var(--a)))}}"
                 ".o{animation:o 150s linear infinite}.u{animation:u 150s linear infinite}")
    for i, repo in enumerate(data["repos"]):
        rad = 200 + i * (250 / max(count - 1, 1))
        a = (28 + i * 360 / count * 1.03) % 360
        size = 9 + 11 * math.sqrt(repo["commits"] / top)
        word = "commit" if repo["commits"] == 1 else "commits"
        halo = f'stroke="{t["page"]}" stroke-width="230" stroke-linejoin="round" paint-order="stroke"'
        c.add(f'<g {plane}><circle r="{n(rad)}" fill="none" stroke="{t["soft"]}" stroke-width="1.6" opacity=".45"/>'
              f'<g class="o" style="--a:{n(a)}deg;transform:rotate({n(a)}deg)"><g transform="translate({n(rad)})">'
              f'<g class="u" style="--a:{n(a)}deg;transform:rotate({n(-a)}deg)"><g transform="scale(1 {1 / k:.4f}) rotate({-tilt})">'
              f'<circle r="{n(size)}" fill="{t["ink"]}" stroke="{t["page"]}" stroke-width="4"/>'
              + c.text(repo["name"], 0, size + 30, 23, t["ink"], "bold", "middle", halo)
              + c.text(f'{repo["commits"]} {word}', 0, size + 54, 18, t["soft"], "regular", "middle", halo)
              + "</g></g></g></g></g>")
    return c.svg()


def collect(user):
    """Commits on each repo's default branch over the last 12 months, bots left out."""
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-galaxy"}
    if os.getenv("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    repos = []
    for name in REPOS:
        total, page = 0, 1
        while True:
            url = f"https://api.github.com/repos/{user}/{name}/commits?since={since}&per_page=100&page={page}"
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as res:
                batch = json.load(res)
            total += sum((c.get("author") or {}).get("type") != "Bot" for c in batch)
            if len(batch) < 100:
                break
            page += 1
        repos.append({"name": name, "commits": total})
        print(f"{name}: {total} commits")
    return {"repos": repos}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("art", "galaxy"))
    ap.add_argument("--user", default=os.getenv("GITHUB_REPOSITORY_OWNER", "vo1dfull"))
    args = ap.parse_args()
    if args.what == "art":
        out, jobs = ROOT / "assets", {"banner": banner, "offerhound": offerhound, "sizehound": sizehound,
                                        "threathunter": threathunter}
    else:
        data = collect(args.user)
        out, jobs = ROOT / "dist", {"galaxy": lambda t: galaxy(t, data)}
    out.mkdir(exist_ok=True)
    for name, draw in jobs.items():
        for theme, t in THEMES.items():
            path = out / f"{name}-{theme}.svg"
            path.write_text(draw(t), encoding="utf-8", newline="\n")
            print(f"{path.relative_to(ROOT)}  {path.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
