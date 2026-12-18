"""Paper-cut pieces for the Christmas art: layers of cut paper with soft shadows, edges cut
by hand, paper grain, and the small things the scenes are made of (pines, presents, holly,
fairy lights, gift tags, twine, ribbons and rubber stamps).

Everything is flat colour. Shadows go only on layers that never move: a group with a filter
has to redraw its filter whenever anything inside it changes, so animated pieces stay outside.
"""
from __future__ import annotations

import math
import random

from .svg import Doc, f, mix, poly_d, smooth_d
from .typeset import Face, sans

INK = "#0a1024"


# ----- edges and layers --------------------------------------------------------------------


def curve(points, per: int = 10, tension: float = 0.5) -> list[tuple[float, float]]:
    """Points along a smooth curve through `points` (open), `per` of them between each pair."""
    n = len(points)
    if n < 3:
        return [tuple(p) for p in points]

    def p(i):
        return points[max(0, min(n - 1, i))]

    out = [tuple(points[0])]
    for i in range(n - 1):
        p0, p1, p2, p3 = p(i - 1), p(i), p(i + 1), p(i + 2)
        m1 = ((p2[0] - p0[0]) * tension, (p2[1] - p0[1]) * tension)
        m2 = ((p3[0] - p1[0]) * tension, (p3[1] - p1[1]) * tension)
        for k in range(1, per + 1):
            t = k / per
            t2, t3 = t * t, t * t * t
            a, b, c, e = 2 * t3 - 3 * t2 + 1, t3 - 2 * t2 + t, -2 * t3 + 3 * t2, t3 - t2
            out.append((a * p1[0] + b * m1[0] + c * p2[0] + e * m2[0],
                        a * p1[1] + b * m1[1] + c * p2[1] + e * m2[1]))
    return out


def cut_edge(points, rng: random.Random, step: float = 12.0, jitter: float = 1.2) -> list[tuple[float, float]]:
    """An open polyline resampled about every `step`, each inner point nudged across the line
    by up to `jitter`, like an edge cut by hand. The two ends stay where they were."""
    pts: list[tuple] = [tuple(points[0])]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(length / step))
        nx, ny = ((y0 - y1) / length, (x1 - x0) / length) if length else (0.0, 0.0)
        pts += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n, nx, ny) for k in range(1, n + 1)]
    inner = []
    for x, y, nx, ny in pts[1:-1]:
        j = rng.uniform(-jitter, jitter)
        inner.append((x + nx * j, y + ny * j))
    return [pts[0], *inner, tuple(points[-1])]


def ground_d(points, bottom: float, rng: random.Random, jitter: float = 1.2, step: float = 10.0) -> str:
    """A layer of hills or snow: a smooth, hand-cut top edge through `points`, then straight
    down to `bottom`."""
    top = cut_edge(curve(points, per=12), rng, step, jitter)
    return poly_d(top + [(top[-1][0], bottom), (top[0][0], bottom)])


_DEPTH = {1: (1.6, 2.0, 0.42), 2: (2.6, 3.4, 0.45), 3: (3.8, 5.0, 0.5)}


def shadow(d: Doc, depth: int = 1, color: str = INK, alpha: float | None = None) -> str:
    """Id of a soft shadow filter, defined once per file: the paper lifted off the layer behind.
    Deeper layers sit higher, so their shadows fall further and softer."""
    blur, dy, a = _DEPTH[depth]
    a = a if alpha is None else alpha

    def build(gid: str) -> str:
        return (f'<filter id="{gid}" x="-40" y="-40" width="{f(d.w + 80)}" height="{f(d.h + 80)}" '
                f'filterUnits="userSpaceOnUse" color-interpolation-filters="sRGB">'
                f'<feGaussianBlur in="SourceAlpha" stdDeviation="{f(blur)}"/>'
                f'<feOffset dx="{f(dy * 0.3)}" dy="{f(dy)}" result="o"/>'
                f'<feFlood flood-color="{color}" flood-opacity="{f(a, 3)}"/>'
                f'<feComposite in2="o" operator="in" result="s"/>'
                f'<feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')

    return d.shared(f"sh{depth}{color[1:]}{a}", build)


def layer(d: Doc, inner: str, depth: int = 1, **kw) -> str:
    """Static paper pieces casting one shared shadow on whatever is behind them."""
    return f'<g filter="url(#{shadow(d, depth, **kw)})">{inner}</g>'


def grain(d: Doc, w: float, h: float, strength: float = 0.07, seed: int = 5) -> str:
    """A faint paper texture laid over a whole scene: small darker specks of fibre."""
    def build(gid: str) -> str:
        return (f'<filter id="{gid}" x="0" y="0" width="{f(w)}" height="{f(h)}" filterUnits="userSpaceOnUse" '
                f'color-interpolation-filters="sRGB">'
                f'<feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="{seed}" stitchTiles="stitch"/>'
                f'<feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 3.2 0 0 0 -1.55"/></filter>')

    gid = d.shared("grain", build)
    return f'<rect width="{f(w)}" height="{f(h)}" filter="url(#{gid})" opacity="{f(strength, 3)}"/>'


def cut_text(d: Doc, face: Face, text: str, x: float, y: float, size: float, fill: str, shadow_fill: str, *,
             anchor: str = "start", tracking: float = 0.0, offset=(2.5, 3.5), shadow_opacity: float = 0.5) -> str:
    """Letters cut from paper: the text, with a flat copy of itself as the shadow underneath."""
    dx, dy = offset
    return (face.text(d, text, x + dx, y + dy, size, shadow_fill, anchor=anchor, tracking=tracking,
                      attrs=f'opacity="{f(shadow_opacity)}"')
            + face.text(d, text, x, y, size, fill, anchor=anchor, tracking=tracking))


# ----- small things --------------------------------------------------------------------------


def star_d(cx: float, cy: float, r: float, inner: float = 0.45) -> str:
    """A five-pointed star, point up."""
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return poly_d(pts)


def folded_star(cx: float, cy: float, r: float, light: str, dark: str, inner: float = 0.42) -> str:
    """A star folded from paper, point up: each point has a lit half and a shaded half,
    creased down the middle."""
    tips, valleys = [], []
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        tips.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        b = a + math.pi / 5
        valleys.append((cx + r * inner * math.cos(b), cy + r * inner * math.sin(b)))
    lit = "".join(poly_d([(cx, cy), valleys[i - 1], tips[i]]) for i in range(5))
    shade = "".join(poly_d([(cx, cy), tips[i], valleys[i]]) for i in range(5))
    return f'<path d="{lit}" fill="{light}"/><path d="{shade}" fill="{dark}"/>'


def pine(d: Doc, T: dict, x: float, base: float, h: float, *, snow: bool = True, light: str = "right",
         jitter: float = 0.7) -> str:
    """A paper pine standing on `base`, `h` tall: stacked tiers with drooping branch tips,
    one half a shade lighter like folded paper, snow on each tier."""
    rng = d.rng
    trunk_h = h * 0.09
    top = base - h
    foot = base - trunk_h
    tiers = 3 if h < 130 else 4
    span = foot - top
    out = [f'<rect x="{f(x - h * 0.035)}" y="{f(foot - 3)}" width="{f(h * 0.07)}" height="{f(trunk_h + 3)}" fill="{T["bark"]}"/>']
    for i in range(tiers):
        tip = top + i * span / (tiers + 0.7)
        bottom = foot if i == tiers - 1 else tip + span * 0.5
        half = h * 0.25 * (0.45 + 0.55 * (i + 1) / tiers)
        drop = (bottom - tip)
        # sides bow in a little; the bottom edge droops into branch tips
        right = [(x, tip), (x + half * 0.42, tip + drop * 0.5), (x + half, bottom)]
        tips = 4 if half > 30 else 3
        edge = []
        for k in range(1, tips * 2):
            t = k / (tips * 2)
            ex = x + half - 2 * half * t
            edge.append((ex, bottom - (4.5 if k % 2 else 0) - drop * 0.02))
        left = [(x - half, bottom), (x - half * 0.42, tip + drop * 0.5), (x, tip)]
        outline = cut_edge(right + edge + left, rng, 9, jitter)
        out.append(f'<path d="{poly_d(outline)}" fill="{T["pine"]}"/>')
        # the lit half: from the tip down the lit side to the middle of the bottom
        lit_side = right if light == "right" else left[::-1]
        lit = cut_edge([(x, tip)] + lit_side[1:] + [(x + (half if light == "right" else -half) * 0.04, bottom - 2)], rng, 9, jitter * 0.6)
        out.append(f'<path d="{poly_d(lit)}" fill="{T["pine_light"]}"/>')
        if snow:
            cap = drop * 0.36
            w_cap = half * 0.36 + 3
            wave = [(x + w_cap, tip + cap)]
            for k in range(1, 4):
                wave.append((x + w_cap - 2 * w_cap * k / 4, tip + cap + (3.2 if k % 2 else -1.5)))
            wave.append((x - w_cap, tip + cap))
            out.append(f'<path d="{poly_d(cut_edge([(x, tip - 1)] + wave + [(x, tip - 1)], rng, 8, 0.5))}" fill="{T["snow"]}"/>')
    return "".join(out)


def present(T: dict, x: float, y: float, w: float, h: float, box: str, ribbon: str) -> str:
    """A wrapped present with its top-left corner at (x, y): box, lid, ribbon and bow."""
    lid = h * 0.24
    band = max(3.0, w * 0.13)
    cx = x + w / 2
    loop = band * 1.35
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{box}"/>'
            f'<rect x="{f(x - w * 0.04)}" y="{f(y)}" width="{f(w * 1.08)}" height="{f(lid)}" fill="{mix(box, "#000000", 0.16)}"/>'
            f'<rect x="{f(cx - band / 2)}" y="{f(y)}" width="{f(band)}" height="{f(h)}" fill="{ribbon}"/>'
            f'<path d="M{f(cx)} {f(y)}C{f(cx - loop * 2.2)} {f(y - loop * 1.6)} {f(cx - loop * 2.4)} {f(y + loop * 0.4)} {f(cx)} {f(y)}Z'
            f'M{f(cx)} {f(y)}C{f(cx + loop * 2.2)} {f(y - loop * 1.6)} {f(cx + loop * 2.4)} {f(y + loop * 0.4)} {f(cx)} {f(y)}Z" '
            f'fill="{ribbon}"/>'
            f'<circle cx="{f(cx)}" cy="{f(y)}" r="{f(band * 0.55)}" fill="{mix(ribbon, "#000000", 0.18)}"/>')


_HOLLY_LEAF = ("M0 0Q4 -6 8 -9L11 -5Q16 -9 20 -10L23 -5Q28 -9 32 -9L34 -4Q38 -2 41 0"
               "Q38 2 34 4L32 9Q28 9 23 5L20 10Q16 9 11 5L8 9Q4 6 0 0Z")


def holly(T: dict, x: float, y: float, s: float = 1.0, angle: float = 0.0) -> str:
    """Two holly leaves and three berries, the berries at (x, y)."""
    leaves = "".join(f'<g transform="rotate({a})"><path d="{_HOLLY_LEAF}" fill="{c}"/>'
                     f'<path d="M3 0H37" stroke="{T["pine"]}" stroke-width="1.2" opacity=".6"/></g>'
                     for a, c in ((-28, T["pine_light"]), (-152, T["pine"])))
    berries = "".join(f'<circle cx="{bx}" cy="{by}" r="4.2" fill="{T["berry"]}"/>' for bx, by in ((0, -2), (6, 3), (-5, 4)))
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(angle)}) scale({f(s, 3)})">{leaves}{berries}</g>'


def snowfall(d: Doc, region, n: int, color: str, size=(1.4, 3.2), speed: float = 34.0) -> str:
    """Falling snow. Each flake rests somewhere in `region` (where it stays when motion is off)
    and falls from one region-height above that spot to one below it, so every flake is in view
    for half of its fall and the snow is even from top to bottom."""
    x0, y0, x1, y1 = region
    height = y1 - y0
    key = f"snow{round(height)}"
    d.once(key, f"@keyframes {key}{{from{{transform:translate(0,{f(-height)}px)}}to{{transform:translate(-26px,{f(height)}px)}}}}"
                f".{key}{{animation:{key} 20s linear infinite}}")
    rng = d.rng
    parts = []
    for i in range(n):
        x = rng.uniform(x0, x1)
        y = y0 + (i + rng.random()) * height / n
        r = rng.uniform(*size)
        dur = 2 * height / speed * rng.uniform(0.8, 1.25)
        parts.append(f'<g class="{key}" style="animation-duration:{f(dur, 1)}s;animation-delay:{f(-rng.uniform(0, dur), 1)}s">'
                     f'<circle cx="{f(x, 1)}" cy="{f(y, 1)}" r="{f(r, 1)}" fill="{color}"/></g>')
    return "".join(parts)


def fairy_lights(d: Doc, T: dict, x0: float, x1: float, y: float, sag: float, n: int, size: float = 1.0,
                 wire: str = INK) -> str:
    """A string of bulbs sagging between (x0, y) and (x1, y); the bulbs twinkle out of step."""
    d.once("twinkle", "@keyframes twinkle{0%,100%{opacity:1}50%{opacity:.4}}"
                      ".twinkle{animation:twinkle 2.6s ease-in-out infinite both}")
    xm = (x0 + x1) / 2
    parts = [f'<path d="M{f(x0)} {f(y)}Q{f(xm)} {f(y + 2 * sag)} {f(x1)} {f(y)}" stroke="{wire}" stroke-width="{f(1.6 * size)}"/>']
    for i in range(n):
        t = (i + 0.5) / n
        bx = (1 - t) ** 2 * x0 + 2 * t * (1 - t) * xm + t * t * x1
        by = y + 4 * sag * t * (1 - t)
        col = T["bulbs"][i % len(T["bulbs"])]
        parts.append(f'<rect x="{f(bx - 2.3 * size)}" y="{f(by - 1)}" width="{f(4.6 * size)}" height="{f(4.4 * size)}" rx="1" fill="{wire}"/>'
                     f'<ellipse class="twinkle" style="animation-delay:{f(-((i * 0.83) % 2.6))}s" cx="{f(bx)}" '
                     f'cy="{f(by + 8 * size)}" rx="{f(3.8 * size)}" ry="{f(5.6 * size)}" fill="{col}"/>')
    return "".join(parts)


# ----- tags, twine, ribbons and stamps ------------------------------------------------------


def tag_d(x: float, y: float, w: float, h: float, notch: float = 34.0, hole=None,
          rng: random.Random | None = None, jitter: float = 0.6) -> str:
    """Outline of a gift tag whose left end has its corners cut off. `hole` = (cx, cy, r)
    punches a real hole (draw it with fill-rule="evenodd"). With `rng` the edges are hand-cut."""
    pts = [(x + notch, y), (x + w, y), (x + w, y + h), (x + notch, y + h), (x, y + h - notch), (x, y + notch), (x + notch, y)]
    if rng is not None:
        pts = cut_edge(pts, rng, 16, jitter)
    out = poly_d(pts[:-1])
    if hole:
        cx, cy, r = hole
        out += (f"M{f(cx + r)} {f(cy)}A{f(r)} {f(r)} 0 1 0 {f(cx - r)} {f(cy)}"
                f"A{f(r)} {f(r)} 0 1 0 {f(cx + r)} {f(cy)}Z")
    return out


def tag_hole(T: dict, cx: float, cy: float, r: float = 7.0) -> str:
    """The kraft paper ring glued round a tag's hole."""
    ring = r + 6.5

    def circle(rr):
        return (f"M{f(cx + rr)} {f(cy)}A{f(rr)} {f(rr)} 0 1 0 {f(cx - rr)} {f(cy)}"
                f"A{f(rr)} {f(rr)} 0 1 0 {f(cx + rr)} {f(cy)}Z")

    return f'<path d="{circle(ring)}{circle(r)}" fill="{T["kraft"]}" fill-rule="evenodd"/>'


def twine(points, color: str, width: float = 2.4) -> str:
    """A length of twisted string through `points`."""
    d = smooth_d(points, close=False)
    return (f'<path d="{d}" stroke="{color}" stroke-width="{f(width)}" stroke-linecap="round"/>'
            f'<path d="{d}" stroke="{mix(color, "#ffffff", 0.45)}" stroke-width="{f(width * 0.45)}" '
            f'stroke-dasharray="2.5 3.5" stroke-linecap="round"/>')


def ribbon(d: Doc, T: dict, cx: float, y: float, w: float, h: float) -> str:
    """A paper banner: the band across the middle, folded tails with V-cut ends behind it."""
    drop, tail, fold = h * 0.34, h * 1.25, 18.0
    left, right = cx - w / 2, cx + w / 2
    dark, darker = T["berry_deep"], mix(T["berry_deep"], "#000000", 0.3)
    parts = []
    for side in (-1, 1):
        edge = left if side < 0 else right
        inner = edge - side * fold
        outer = edge + side * tail
        notch = outer - side * h * 0.32
        parts.append(f'<path d="{poly_d([(inner, y + drop), (outer, y + drop), (notch, y + drop + h / 2), (outer, y + drop + h), (inner, y + drop + h)])}" fill="{dark}"/>')
        parts.append(f'<path d="{poly_d([(edge, y + h), (inner, y + h + drop), (inner, y + h)])}" fill="{darker}"/>')
    parts.append(f'<rect x="{f(left)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" fill="{T["berry"]}"/>')
    parts.append(f'<rect x="{f(left)}" y="{f(y + 4)}" width="{f(w)}" height="1.6" fill="{T["berry_light"]}" opacity=".7"/>'
                 f'<rect x="{f(left)}" y="{f(y + h - 5.6)}" width="{f(w)}" height="1.6" fill="{T["berry_deep"]}" opacity=".6"/>')
    return "".join(parts)


def stamp_w(text: str, size: float = 17.0) -> float:
    return sans(700).width(text, size, 0.12) + 30


def stamp(d: Doc, T: dict, text: str, x_right: float, y: float, angle: float = -6.0, size: float = 17.0,
          color: str | None = None) -> str:
    """A rubber stamp in red ink: a box round the word, the ink a little patchy."""
    col = color or T["berry"]
    w, h = stamp_w(text, size), size * 2.1
    x = x_right - w
    ink = d.shared("ink", lambda gid: (
        f'<filter id="{gid}" x="0" y="0" width="100%" height="100%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="2" seed="11" result="n"/>'
        f'<feColorMatrix in="n" values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 6 0 0 0 -1.9" result="m"/>'
        f'<feComposite in="SourceGraphic" in2="m" operator="in"/></filter>'))
    cx, cy = x + w / 2, y + h / 2
    return (f'<g transform="rotate({f(angle)} {f(cx)} {f(cy)})" filter="url(#{ink})" opacity=".92">'
            f'<rect x="{f(x + 1.5)}" y="{f(y + 1.5)}" width="{f(w - 3)}" height="{f(h - 3)}" rx="5" '
            f'stroke="{col}" stroke-width="2.6"/>'
            + sans(700).text(d, text, cx, cy + size * 0.36, size, col, anchor="middle", tracking=0.12)
            + "</g>")
