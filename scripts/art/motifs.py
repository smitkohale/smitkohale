"""Reusable night-time drawings: moon, stars, bats, leaves, jack-o'-lanterns,
a crooked tree, fences, fog, cobwebs. Each returns SVG markup; animation is
plain CSS inside the file, which GitHub keeps when it shows the image."""
from __future__ import annotations

import math
import random

from .svg import Doc, f, mix, poly_d, smooth_d

# ----- shared keyframes ------------------------------------------------------------

KEYFRAMES = {
    "tw": "@keyframes tw{0%,100%{opacity:.18}50%{opacity:1}}.tw{animation:tw 3s ease-in-out infinite}",
    "halo": "@keyframes halo{0%,100%{opacity:.72}50%{opacity:1}}.halo{animation:halo 7s ease-in-out infinite}",
    "flk": ("@keyframes flk{0%,100%{opacity:1}7%{opacity:.8}11%{opacity:.96}29%{opacity:.86}33%{opacity:1}"
            "52%{opacity:.78}56%{opacity:.98}74%{opacity:.88}78%{opacity:1}}"
            ".flk{animation:flk 2.6s linear infinite}"),
    "flap": ("@keyframes flap{from{transform:scaleY(1)}to{transform:scaleY(-.32)}}"
             ".wing{animation:flap .3s ease-in-out infinite alternate}"),
    "flutter": ("@keyframes flt{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.25)}}"
                ".flt{animation:flt 2.2s ease-in-out infinite}"),
    "drift": "@keyframes drift{from{transform:translateX(0)}to{transform:translateX(var(--d))}}",
    "rise": ("@keyframes rise{0%{transform:translate(0,0);opacity:0}15%{opacity:1}"
             "100%{transform:translate(var(--dx),-90px);opacity:0}}.ember{animation:rise 5s ease-out infinite}"),
    "blinkeye": ("@keyframes owl{0%,44%,48%,100%{transform:scaleY(1)}46%{transform:scaleY(.08)}}"
                 ".owl-eye{animation:owl 5.5s infinite}"),
    "dangle": ("@keyframes dangle{0%,100%{transform:translateY(0)}50%{transform:translateY(var(--dy))}}"
               ".dangle{animation:dangle 6s ease-in-out infinite}"),
    "sway": ("@keyframes sway{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}"
             ".sway{animation:sway 5s ease-in-out infinite}"),
}


def need(doc: Doc, *keys: str) -> None:
    for k in keys:
        doc.once(k, KEYFRAMES[k])


# ----- sky ------------------------------------------------------------------------


def _clear(x: float, y: float, avoid) -> bool:
    """True when (x, y) is outside every circle (cx, cy, r) and rectangle (x0, y0, x1, y1) in `avoid`."""
    for a in avoid:
        if len(a) == 3:
            if math.hypot(x - a[0], y - a[1]) < a[2]:
                return False
        elif a[0] <= x <= a[2] and a[1] <= y <= a[3]:
            return False
    return True


def stars(doc: Doc, box, n: int, avoid=(), colors=("#fff8ea", "#ffe7c2", "#d9ccff")) -> str:
    """Twinkling dots, denser near the top, plus a few four-point sparkles. Nothing lands inside `avoid`."""
    need(doc, "tw")
    x0, y0, x1, y1 = box
    out = []
    placed = 0
    while placed < n:
        x = doc.rng.uniform(x0, x1)
        y = y0 + (y1 - y0) * doc.rng.random() ** 1.7
        if not _clear(x, y, avoid):
            continue
        placed += 1
        col = doc.rng.choice(colors)
        dur, delay = doc.rng.uniform(2.2, 5.5), -doc.rng.uniform(0, 6)
        style = f'style="animation-duration:{f(dur)}s;animation-delay:{f(delay)}s"'
        if doc.rng.random() < 0.12:
            r = doc.rng.uniform(3.2, 5.5)
            q = r * 0.18
            d = (f"M{f(x)} {f(y - r)}Q{f(x + q)} {f(y - q)} {f(x + r)} {f(y)}Q{f(x + q)} {f(y + q)} {f(x)} {f(y + r)}"
                 f"Q{f(x - q)} {f(y + q)} {f(x - r)} {f(y)}Q{f(x - q)} {f(y - q)} {f(x)} {f(y - r)}Z")
            out.append(f'<path class="tw" {style} d="{d}" fill="{col}"/>')
        else:
            r = doc.rng.choice((0.7, 0.8, 1, 1, 1.2, 1.5, 1.8))
            out.append(f'<circle class="tw" {style} cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{col}"/>')
    return "<g>" + "".join(out) + "</g>"


def moon(doc: Doc, T: dict, cx: float, cy: float, r: float) -> str:
    need(doc, "halo")
    halo = doc.radial([(0, T["moon_edge"], 0.42), (0.28, T["pumpkin_light"], 0.14), (1, T["pumpkin"], 0)])
    body = doc.radial([(0, "#fffdf6"), (0.55, T["moon"]), (1, T["moon_edge"])], cx=0.38, cy=0.36, r=0.72)
    shade = doc.radial([(0.55, T["moon_edge"], 0), (1, "#e9a85a", 0.55)], cx=0.36, cy=0.34, r=0.78)
    craters = "".join(
        f'<ellipse cx="{f(cx + dx * r)}" cy="{f(cy + dy * r)}" rx="{f(rr * r)}" ry="{f(rr * r * 0.86)}" fill="{T["moon_edge"]}" opacity="{f(op)}"/>'
        for dx, dy, rr, op in ((-0.32, -0.18, 0.2, 0.45), (0.22, 0.28, 0.14, 0.4), (0.38, -0.3, 0.09, 0.35),
                               (-0.1, 0.45, 0.1, 0.3), (0.05, -0.02, 0.06, 0.28)))
    return (f'<g><circle class="halo" cx="{f(cx)}" cy="{f(cy)}" r="{f(r * 4.2)}" fill="{halo}"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{body}"/>{craters}'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{shade}"/></g>')


def cloud_band(doc: Doc, color: str, x: float, y: float, w: float, h: float, opacity: float, dur: float, travel: float) -> str:
    """A thin, soft-edged cloud that slides slowly back and forth across the moon."""
    doc.once("cloud", "@keyframes cloud{0%,100%{transform:translateX(0)}50%{transform:translateX(var(--d))}}")
    soft = doc.radial([(0, color, 1), (0.55, color, 0.7), (1, color, 0)])
    puffs = []
    n = 6
    for i in range(n):
        t = (i + 0.5) / n
        cx = x + w * t
        rx = w / n * doc.rng.uniform(1.1, 1.6)
        ry = h * (0.55 + 0.45 * math.sin(math.pi * t)) * doc.rng.uniform(0.8, 1.1)
        puffs.append(f'<ellipse cx="{f(cx)}" cy="{f(y - ry * 0.3)}" rx="{f(rx)}" ry="{f(ry)}" fill="{soft}"/>')
    return (f'<g opacity="{f(opacity)}" style="--d:{f(travel)}px;animation:cloud {f(dur)}s ease-in-out infinite">'
            + "".join(puffs) + "</g>")


# ----- creatures --------------------------------------------------------------------

BAT_WING = "M2 -3C10 -13 28 -20 50 -11C44 -6 43 0 45 7C39 3 33 4 29 10C25 4 18 3 13 8C10 3 6 2 2 4Z"


def bat_shape(color: str, flap: float = 0.3) -> str:
    """A bat centred on its body, about 100 units across; wings flap on their own."""
    ws = f' style="animation-duration:{f(flap)}s"'
    return (f'<g fill="{color}"><g class="wing"{ws}><path d="{BAT_WING}" transform="scale(-1 1)"/></g>'
            f'<g class="wing"{ws}><path d="{BAT_WING}"/></g>'
            '<ellipse cx="0" cy="1.5" rx="6" ry="9.5"/><circle cx="0" cy="-8.2" r="5.6"/>'
            '<path d="M-4.4 -10.6L-6 -19L-1.2 -12.8ZM4.4 -10.6L6 -19L1.2 -12.8Z"/></g>')


def flying_bat(doc: Doc, color: str, waypoints, scale: float, dur: float, delay: float = 0.0, flap: float = 0.3) -> str:
    """A bat following `waypoints` (x, y) in a loop."""
    need(doc, "flap")
    name = doc.uid("bat")
    n = len(waypoints) - 1
    frames = "".join(f"{f(100 * i / n)}%{{transform:translate({f(x)}px,{f(y)}px) scale({f(scale, 3)})}}"
                     for i, (x, y) in enumerate(waypoints))
    doc.style(f"@keyframes {name}{{{frames}}}")
    return f'<g style="animation:{name} {f(dur)}s linear {f(delay)}s infinite">{bat_shape(color, flap)}</g>'


def crossing_path(doc: Doc, x0, x1, y, amp, waves=2.5, steps=12):
    return [(x0 + (x1 - x0) * i / steps, y + amp * math.sin(2 * math.pi * waves * i / steps + doc.rng.uniform(0, 0.4)))
            for i in range(steps + 1)]


def orbit_path(cx, cy, rx, ry, steps=16, tilt=0.0):
    out = []
    for i in range(steps + 1):
        a = 2 * math.pi * i / steps
        x, y = rx * math.cos(a), ry * math.sin(a) + 6 * math.sin(3 * a)
        c, s = math.cos(tilt), math.sin(tilt)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out


def owl(doc: Doc, color: str, eye: str, x: float, y: float, s: float) -> str:
    """A small owl silhouette sitting at (x, y) with blinking amber eyes."""
    need(doc, "blinkeye")
    eyes = "".join(
        f'<g transform="translate({f(ex)} -21)"><g class="owl-eye" style="animation-delay:{f(dl)}s">'
        f'<circle r="4.6" fill="{eye}"/><circle r="1.9" fill="{color}"/></g></g>'
        for ex, dl in ((-5.4, 0), (5.4, 0.02)))
    body = (f'<path d="M-11 0C-14 -10 -13 -24 -9 -30L-11 -38L-4 -33C-1 -34 1 -34 4 -33L11 -38L9 -30'
            f'C13 -24 14 -10 11 0Z" fill="{color}"/>')
    return f'<g transform="translate({f(x)} {f(y)}) scale({f(s, 3)})">{body}{eyes}</g>'


def spider(doc: Doc, color: str, x: float, top: float, length: float, s: float = 1.0, drop: float = 14) -> str:
    """A spider hanging from a thread at (x, top), bobbing gently."""
    need(doc, "dangle")
    legs = "".join(
        f'<path d="M0 0Q{f(side * 7)} {f(-5 + k * 3)} {f(side * 11)} {f(-2 + k * 4)}" stroke="{color}" stroke-width="1.3" fill="none" stroke-linecap="round"/>'
        for side in (-1, 1) for k in range(4))
    return (f'<g transform="translate({f(x)} {f(top)})"><g class="dangle" style="--dy:{f(drop)}px">'
            f'<line x1="0" y1="{f(-length)}" x2="0" y2="0" stroke="{color}" stroke-width=".8" opacity=".55"/>'
            f'<g transform="translate(0 {f(6 * s)}) scale({f(s, 3)})">{legs}'
            f'<ellipse cx="0" cy="2" rx="4.6" ry="5.6" fill="{color}"/><circle cx="0" cy="-4.4" r="3" fill="{color}"/></g>'
            f'</g></g>')


# ----- plants ----------------------------------------------------------------------

MAPLE = [(50, 2), (57, 21), (68, 14), (65, 37), (84, 28), (80, 42), (96, 46), (83, 57), (88, 66), (66, 63),
         (68, 78), (54, 70), (51, 76), (49, 76), (46, 70), (32, 78), (34, 63), (12, 66), (17, 57), (4, 46),
         (20, 42), (16, 28), (35, 37), (32, 14), (43, 21)]


def maple(color: str, vein: str) -> str:
    """A maple leaf centred at (0, 0), about 100 units across."""
    outline = poly_d([(x - 50, y - 50) for x, y in MAPLE])
    veins = ("M0 24L0 -40M0 12L30 -14M0 12L-30 -14M0 18L36 6M0 18L-36 6")
    return (f'<path d="{outline}" fill="{color}"/>'
            f'<path d="{veins}" stroke="{vein}" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".55"/>'
            f'<path d="M0 24Q2 36 -2 48" stroke="{vein}" stroke-width="3" fill="none" stroke-linecap="round"/>')


def oak(color: str, vein: str) -> str:
    """A simple long leaf centred at (0, 0)."""
    return (f'<path d="M0 -42C18 -26 20 10 0 36C-20 10 -18 -26 0 -42Z" fill="{color}"/>'
            f'<path d="M0 -34L0 46M0 -8L12 -18M0 4L-12 -6M0 16L11 8" stroke="{vein}" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".6"/>')


def falling_leaves(doc: Doc, T: dict, box, n: int, size=(0.16, 0.3), dur=(11, 19)) -> str:
    """Leaves tumbling down through `box`, each on its own path and timing."""
    need(doc, "flutter")
    x0, y0, x1, y1 = box
    out = []
    for i in range(n):
        name = doc.uid("leaf")
        x = doc.rng.uniform(x0, x1)
        turn = doc.rng.choice((-1, 1)) * doc.rng.uniform(260, 520)
        a0 = doc.rng.uniform(0, 360)
        sway = doc.rng.uniform(25, 60)
        drift = doc.rng.uniform(-60, 90)
        frames = []
        for k in range(6):
            t = k / 5
            xx = x + drift * t + sway * math.sin(t * math.pi * 2.4 + i)
            yy = (y0 - 40) + (y1 - y0 + 80) * t
            op = 0 if k in (0, 5) else 1
            frames.append(f"{f(t * 100)}%{{transform:translate({f(xx)}px,{f(yy)}px) rotate({f(a0 + turn * t)}deg);opacity:{op}}}")
        doc.style(f"@keyframes {name}{{{''.join(frames)}}}")
        col = doc.rng.choice(T["leaves"])
        vein = mix(col, "#2a0f05", 0.45)
        s = doc.rng.uniform(*size)
        shape = maple(col, vein) if doc.rng.random() < 0.7 else oak(col, vein)
        d = doc.rng.uniform(*dur)
        out.append(f'<g style="animation:{name} {f(d)}s linear {f(-doc.rng.uniform(0, d))}s infinite">'
                   f'<g class="flt" style="animation-duration:{f(doc.rng.uniform(1.6, 3.2))}s">'
                   f'<g transform="scale({f(s, 3)})">{shape}</g></g></g>')
    return "<g>" + "".join(out) + "</g>"


def leaf_pile(doc: Doc, T: dict, x0: float, x1: float, y: float, n: int, size=(0.14, 0.22)) -> str:
    """Still leaves lying on the ground."""
    out = []
    for _ in range(n):
        x = doc.rng.uniform(x0, x1)
        col = mix(doc.rng.choice(T["leaves"]), "#1a0d10", doc.rng.uniform(0.35, 0.6))  # in shadow
        s = doc.rng.uniform(*size)
        out.append(f'<g transform="translate({f(x)} {f(y + doc.rng.uniform(-4, 4))}) rotate({f(doc.rng.uniform(0, 360))}) '
                   f'scale({f(s, 3)} {f(s * 0.55, 3)})">{maple(col, mix(col, "#1a0d10", 0.5))}</g>')
    return "<g>" + "".join(out) + "</g>"


def tree(doc: Doc, color: str, x: float, y: float, height: float, seed: int, depth: int = 7, lean: float = -0.08):
    """A bare, crooked tree. Returns (markup, branch tips) so things can sit on it."""
    rng = random.Random(seed)
    segs = []
    perches = []

    def grow(x, y, ang, length, width, level):
        bend = rng.uniform(-0.5, 0.5)
        x2, y2 = x + math.cos(ang) * length, y + math.sin(ang) * length
        mx = (x + x2) / 2 + math.cos(ang + math.pi / 2) * length * bend * 0.25
        my = (y + y2) / 2 + math.sin(ang + math.pi / 2) * length * bend * 0.25
        segs.append((x, y, mx, my, x2, y2, width))
        if level in (4, 5) and abs(math.cos(ang)) > 0.55:
            perches.append((x2, y2, ang))
        if level == 0 or length < 5:
            return
        kids = 3 if rng.random() < 0.3 else 2
        for i in range(kids):
            spread = rng.uniform(0.32, 0.72)
            a = ang + (spread if i == 0 else -spread if i == 1 else rng.uniform(-0.25, 0.25))
            a += rng.uniform(-0.18, 0.18)
            a += 0.12 * (level < 3) * (1 if math.cos(a) > 0 else -1)  # thin twigs droop outward
            grow(x2, y2, a, length * rng.uniform(0.64, 0.8), width * rng.uniform(0.58, 0.7), level - 1)

    grow(x, y, -math.pi / 2 + lean, height * 0.3, height * 0.07, depth)
    paths = "".join(
        f'<path d="M{f(a)} {f(b)}Q{f(c)} {f(d)} {f(e)} {f(g)}" stroke-width="{f(max(w, 0.8))}"/>'
        for a, b, c, d, e, g, w in segs)
    w0 = height * 0.07
    # a flared base: the trunk widens into roots that grip the hill
    roots = (f'<path d="M{f(x - w0 * 2.6)} {f(y + 6)}C{f(x - w0 * 1.4)} {f(y + 1)} {f(x - w0 * 0.7)} {f(y - w0 * 0.4)} {f(x - w0 * 0.5)} {f(y - w0 * 2.2)}'
             f'L{f(x + w0 * 0.5)} {f(y - w0 * 2.2)}C{f(x + w0 * 0.6)} {f(y - w0 * 0.6)} {f(x + w0 * 1.2)} {f(y)} {f(x + w0 * 2.8)} {f(y + 5)}'
             f'L{f(x + w0 * 1.4)} {f(y + 7)}L{f(x + w0 * 0.3)} {f(y + 3)}L{f(x - w0 * 0.4)} {f(y + 8)}L{f(x - w0 * 1.3)} {f(y + 5)}Z" fill="{color}"/>')
    markup = (f'<g stroke="{color}" stroke-linecap="round" fill="none">{paths}</g>{roots}')
    return markup, perches


# ----- jack-o'-lanterns -------------------------------------------------------------

FACES = {
    "grin": ("M-27 -4L-9 -4L-17 -21Z", "M9 -4L27 -4L19 -21Z", "M-4 6L4 6L0 -1Z",
             "M-31 10Q0 44 31 10Q22 17 15 15L15 22L7 22L7 17Q0 18 -7 17L-7 22L-15 22L-15 15Q-22 17 -31 10Z"),
    "wink": ("M-27 -8Q-18 -16 -9 -8Q-18 -11 -27 -8Z", "M9 -4L27 -4L19 -21Z", "M-4 6L4 6L0 -1Z",
             "M-28 10Q-4 36 28 8Q20 14 10 14L10 19L2 19L2 15Q-14 16 -28 10Z"),
    "oh": ("M-26 -5L-10 -5L-18 -20Z", "M10 -5L26 -5L18 -20Z", "",
           "M-8 16A8 10 0 1 0 8 16A8 10 0 1 0 -8 16Z"),
    "sly": ("M-28 -12L-8 -6L-24 -2Z", "M8 -6L28 -12L24 -2Z", "M-3 5L3 5L0 0Z",
            "M-28 12Q-6 20 26 6Q18 26 -4 26Q-20 24 -28 12Z"),
}


def jack(doc: Doc, T: dict, cx: float, cy: float, r: float, face: str = "grin", delay: float = 0.0,
         glow: bool = True, tilt: float = 0.0) -> str:
    """A carved pumpkin with a flickering candle inside; r is about half its width."""
    need(doc, "flk")
    s = r / 50
    skin = doc.radial([(0, "#ffb866"), (0.45, T["pumpkin"]), (1, T["pumpkin_deep"])], cx=0.38, cy=0.3, r=0.75)
    side = doc.radial([(0, T["pumpkin"]), (1, T["pumpkin_rib"])], cx=0.5, cy=0.35, r=0.7)
    fire = doc.radial([(0, T["candle_hot"]), (0.45, T["candle"]), (1, T["pumpkin"])], cx=0.5, cy=0.55, r=0.6)
    rib = T["pumpkin_rib"]
    ribs = (f'<ellipse cx="-31" cy="2" rx="24" ry="38" fill="{side}"/><ellipse cx="31" cy="2" rx="24" ry="38" fill="{side}"/>'
            f'<ellipse cx="-15" cy="0" rx="28" ry="43" fill="{skin}" stroke="{rib}" stroke-opacity=".45" stroke-width="2"/>'
            f'<ellipse cx="15" cy="0" rx="28" ry="43" fill="{skin}" stroke="{rib}" stroke-opacity=".45" stroke-width="2"/>'
            f'<ellipse cx="0" cy="-1" rx="21" ry="45" fill="{skin}" stroke="{rib}" stroke-opacity=".4" stroke-width="2"/>'
            f'<path d="M-8 -32Q-3 -38 4 -36" stroke="#ffd9a6" stroke-width="3" stroke-linecap="round" opacity=".55"/>')
    stem = (f'<path d="M-5 -40C-6 -51 -2 -59 8 -64C11 -62 11 -58 7 -56C2 -52 2 -46 4 -40Z" fill="{T["stem"]}"/>'
            f'<path d="M-2 -42C-2 -50 0 -55 5 -59" stroke="#8ea04f" stroke-width="2" fill="none" opacity=".6"/>')
    parts = [p for p in FACES[face] if p]
    holes = "".join(f'<path d="{p}"/>' for p in parts)
    face_g = (f'<g fill="{fire}" stroke="#7a2a04" stroke-width="2.2" stroke-linejoin="round" class="flk" '
              f'style="animation-delay:{f(delay)}s">{holes}</g>')
    halo = ""
    if glow:
        g = doc.radial([(0, T["pumpkin_light"], 0.55), (0.5, T["pumpkin"], 0.16), (1, T["pumpkin"], 0)])
        halo = (f'<ellipse class="flk" style="animation-delay:{f(delay + 0.3)}s" cx="0" cy="6" rx="125" ry="80" fill="{g}"/>')
    rot = f" rotate({f(tilt)})" if tilt else ""
    return f'<g transform="translate({f(cx)} {f(cy)}) scale({f(s, 3)}){rot}">{halo}{ribs}{stem}{face_g}</g>'


# ----- ground -------------------------------------------------------------------------


def hill(points, bottom: float, color: str) -> str:
    """A filled silhouette under a smooth curve through `points`."""
    top = smooth_d(points, close=False)
    (xa, _), (xb, _) = points[0], points[-1]
    return f'<path d="{top}L{f(xb)} {f(bottom)}L{f(xa)} {f(bottom)}Z" fill="{color}"/>'


def grass(doc: Doc, x0: float, x1: float, y: float, color: str, density: float = 0.35) -> str:
    """Tufts of dry grass along a ground line."""
    blades = []
    x = x0
    while x < x1:
        h = doc.rng.uniform(5, 15)
        lean = doc.rng.uniform(-5, 5)
        blades.append(f"M{f(x - 1.6)} {f(y)}Q{f(x + lean * 0.4)} {f(y - h * 0.6)} {f(x + lean)} {f(y - h)}Q{f(x + lean * 0.2)} {f(y - h * 0.4)} {f(x + 1.6)} {f(y)}Z")
        x += doc.rng.uniform(2, 8) / density * 0.35
    return f'<path d="{"".join(blades)}" fill="{color}"/>'


def fence(doc: Doc, x0: float, x1: float, y: float, color: str, height=(30, 44), gap: float = 19) -> str:
    posts = []
    x = x0
    while x <= x1:
        h = doc.rng.uniform(*height)
        w = 6.5
        tilt = doc.rng.uniform(-7, 7)
        posts.append(f'<path transform="rotate({f(tilt)} {f(x)} {f(y)})" d="M{f(x - w / 2)} {f(y)}L{f(x - w / 2)} {f(y - h)}'
                     f'L{f(x)} {f(y - h - 7)}L{f(x + w / 2)} {f(y - h)}L{f(x + w / 2)} {f(y)}Z"/>')
        x += gap * doc.rng.uniform(0.85, 1.15)
    rails = (f'<path d="M{f(x0 - 6)} {f(y - 11)}L{f(x1 + 6)} {f(y - 14)}M{f(x0 - 6)} {f(y - 26)}L{f(x1 + 6)} {f(y - 24)}" '
             f'stroke="{color}" stroke-width="3.6" stroke-linecap="round"/>')
    return f'<g fill="{color}">{rails}{"".join(posts)}</g>'


def house(doc: Doc, T: dict, x: float, y: float, s: float, color: str) -> str:
    """A small crooked house on a far hill, two windows lit by candles."""
    need(doc, "flk")
    body = (f'<path d="M0 0L0 -38L-5 -38L30 -66L64 -38L60 -38L60 0Z"/>'
            f'<path d="M40 -46L40 -76L36 -76L49 -104L62 -76L58 -76L58 -40Z"/>'
            f'<path d="M10 -50L10 -66L17 -66L17 -56Z"/>')
    win = T["candle"]
    windows = (f'<g fill="{win}" class="flk"><rect x="9" y="-29" width="9" height="11" rx="1"/>'
               f'<rect x="45" y="-68" width="6" height="9" rx="3"/></g>'
               f'<g fill="{win}" class="flk" style="animation-delay:-1.3s"><rect x="27" y="-29" width="9" height="11" rx="1"/></g>')
    return f'<g transform="translate({f(x)} {f(y)}) scale({f(s, 3)})" fill="{color}">{body}{windows}</g>'


def fog(doc: Doc, y: float, width: float, height: float, color: str, opacity: float, dur: float, reverse: bool = False) -> str:
    """A soft band of fog that drifts sideways forever (drawn twice for a seamless loop)."""
    need(doc, "drift")
    g = doc.radial([(0, color, 1), (0.6, color, 0.45), (1, color, 0)])
    puffs = []
    n = 6
    for copy in (0, 1):
        for i in range(n):
            cx = copy * width + width * (i + doc.rng.uniform(0.2, 0.8)) / n
            puffs.append(f'<ellipse cx="{f(cx)}" cy="{f(y + doc.rng.uniform(-height * 0.15, height * 0.15))}" '
                         f'rx="{f(width / n * doc.rng.uniform(0.9, 1.4))}" ry="{f(height * doc.rng.uniform(0.38, 0.55))}" fill="{g}"/>')
    d = width if reverse else -width
    start = f"transform:translateX({f(-width)}px);" if reverse else ""
    return (f'<g opacity="{f(opacity)}"><g style="{start}--d:{f(d)}px;animation:drift {f(dur)}s linear infinite">'
            + "".join(puffs) + "</g></g>")


def embers(doc: Doc, T: dict, box, n: int) -> str:
    need(doc, "rise")
    x0, y0, x1, y1 = box
    out = []
    for _ in range(n):
        x, y = doc.rng.uniform(x0, x1), doc.rng.uniform(y0, y1)
        col = doc.rng.choice((T["candle"], T["pumpkin_light"], T["gold"]))
        out.append(f'<circle class="ember" cx="{f(x)}" cy="{f(y)}" r="{f(doc.rng.uniform(1, 2.2))}" fill="{col}" '
                   f'style="--dx:{f(doc.rng.uniform(-24, 24))}px;animation-duration:{f(doc.rng.uniform(4, 8))}s;'
                   f'animation-delay:{f(-doc.rng.uniform(0, 8))}s"/>')
    return "<g>" + "".join(out) + "</g>"


def cobweb(x: float, y: float, size: float, color: str, opacity: float = 0.16, corner: str = "tl") -> str:
    """A corner cobweb. corner: tl, tr, bl or br."""
    sx = 1 if corner in ("tl", "bl") else -1
    sy = 1 if corner in ("tl", "tr") else -1
    spokes = [math.radians(a) for a in (4, 22, 42, 62, 84)]
    lines = []
    for a in spokes:
        lines.append(f"M0 0L{f(math.cos(a) * size)} {f(math.sin(a) * size)}")
    for k, rr in enumerate((0.24, 0.42, 0.6, 0.78, 0.95)):
        r = rr * size
        for a, b in zip(spokes, spokes[1:]):
            mid = (a + b) / 2
            p1 = (math.cos(a) * r, math.sin(a) * r)
            p2 = (math.cos(b) * r, math.sin(b) * r)
            c = (math.cos(mid) * r * 0.8, math.sin(mid) * r * 0.8)
            lines.append(f"M{f(p1[0])} {f(p1[1])}Q{f(c[0])} {f(c[1])} {f(p2[0])} {f(p2[1])}")
    return (f'<g transform="translate({f(x)} {f(y)}) scale({sx} {sy})" stroke="{color}" stroke-opacity="{f(opacity)}" '
            f'stroke-width="1" fill="none"><path d="{"".join(lines)}"/></g>')


def sparkle(x: float, y: float, r: float, color: str, cls: str = "", style: str = "") -> str:
    q = r * 0.2
    d = (f"M{f(x)} {f(y - r)}Q{f(x + q)} {f(y - q)} {f(x + r)} {f(y)}Q{f(x + q)} {f(y + q)} {f(x)} {f(y + r)}"
         f"Q{f(x - q)} {f(y + q)} {f(x - r)} {f(y)}Q{f(x - q)} {f(y - q)} {f(x)} {f(y - r)}Z")
    c = f' class="{cls}"' if cls else ""
    st = f' style="{style}"' if style else ""
    return f'<path{c}{st} d="{d}" fill="{color}"/>'
