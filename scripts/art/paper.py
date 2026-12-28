"""Paper-cut pieces for the winter art: sheets of cut paper with soft shadows, edges cut by
hand, paper grain, pines, falling snow and paper snowflakes.

Everything is flat colour. An animated SVG shown as an image is redrawn on every frame, all of
it, so nothing here uses SVG filters (a blurred banner takes about thirty times longer to draw),
groups never get an opacity of their own, and things move in a few big sheets rather than many
small pieces. (scripts/test_build.py and scripts/check.py hold the art to the first two.)
"""
from __future__ import annotations

import base64
import math
import random
import struct
import zlib
from functools import lru_cache

from .svg import Doc, f, mix, poly_d, smooth_d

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


def ridge(points, rng: random.Random, step: float = 10.0, jitter: float = 1.2) -> list[tuple[float, float]]:
    """The top edge of a sheet of hills or snow: smooth through `points`, then cut by hand."""
    return cut_edge(curve(points, per=12), rng, step, jitter)


def height_at(edge, x: float) -> float:
    """How high the edge runs at `x`."""
    for (x0, y0), (x1, y1) in zip(edge, edge[1:]):
        if x0 <= x <= x1 and x1 > x0:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return edge[0][1] if x < edge[0][0] else edge[-1][1]


# A sheet's shadow falls on the sheet behind it, above its cut edge: (stroke width, lift, opacity).
_LIFT = {1: ((4.0, 0.6, 0.2), (10.0, 1.6, 0.1)),
         2: ((5.0, 1.0, 0.2), (13.0, 2.6, 0.12), (24.0, 4.6, 0.07)),
         3: ((7.0, 1.6, 0.2), (18.0, 4.0, 0.12), (34.0, 7.0, 0.07))}


def layer(edge, w: float, h: float, fill: str, *, depth: int = 2, lip: float = 0.35, corner: float = 0.0,
          strength: float = 1.0) -> str:
    """A sheet of paper from its cut top `edge` down to the bottom of a w x h scene, with its
    shadow on the sheet behind and a thin light line where the paper's thickness catches the
    light. `corner` rounds the two bottom corners, for the sheet at the very front."""
    top = "M" + "L".join(f"{f(x, 1)} {f(y, 1)}" for x, y in edge)
    x0, x1 = edge[0][0], edge[-1][0]
    if corner:
        down = f"L{f(w)} {f(h - corner)}A{f(corner)} {f(corner)} 0 0 1 {f(w - corner)} {f(h)}H{f(corner)}A{f(corner)} {f(corner)} 0 0 1 0 {f(h - corner)}Z"
    else:
        down = f"L{f(x1)} {f(h + 4)}L{f(x0)} {f(h + 4)}Z"
    shade = "".join(f'<path d="{top}" transform="translate(0 {f(-dy)})" stroke="{INK}" stroke-width="{f(sw)}" '
                    f'stroke-linejoin="round" stroke-opacity="{f(a * strength, 3)}"/>' for sw, dy, a in _LIFT[depth])
    light = (f'<path d="{top}" transform="translate(0 1.1)" stroke="{mix(fill, "#ffffff", lip)}" stroke-width="2.2" '
             f'stroke-linejoin="round"/>') if lip else ""
    return shade + f'<path d="{top}{down}" fill="{fill}"/>' + light


# Shadows are drawn without SVG filters. An animated SVG is redrawn on every frame, filters
# and all, and a blurred or noisy filter over a whole banner is about thirty times slower to
# draw than the banner itself. Each step: (stroke width, drop, opacity).
_CAST = {1: ((3.0, 0.6, 0.2), (7.0, 1.3, 0.1)),
         2: ((4.0, 0.8, 0.18), (9.0, 1.7, 0.1), (15.0, 2.6, 0.06)),
         3: ((5.0, 1.0, 0.16), (12.0, 2.1, 0.1), (20.0, 3.2, 0.06))}


def cast(path_d: str, depth: int = 1, color: str = INK, strength: float = 1.0) -> str:
    """The soft shadow a paper piece casts on the layer behind it: copies of its outline, each
    wider, lower and fainter than the last. Draw it just before the piece.
    The copies use fill-opacity and stroke-opacity, not opacity: opacity on a shape with both a
    fill and a stroke makes the browser draw it on a layer of its own, which is slow. (The fill
    and stroke overlap only inside the outline, which the piece covers.)"""
    return "".join(f'<path d="{path_d}" transform="translate(0 {f(dy)})" fill="{color}" stroke="{color}" '
                   f'stroke-width="{f(w)}" stroke-linejoin="round" fill-opacity="{f(a * strength, 3)}" '
                   f'stroke-opacity="{f(a * strength, 3)}"/>'
                   for w, dy, a in _CAST[depth])


def cut(path_d: str, fill: str, depth: int = 1, **kw) -> str:
    """A paper piece with its shadow."""
    return cast(path_d, depth, **kw) + f'<path d="{path_d}" fill="{fill}"/>'


def circle_d(cx: float, cy: float, r: float) -> str:
    return (f"M{f(cx + r)} {f(cy)}A{f(r)} {f(r)} 0 1 0 {f(cx - r)} {f(cy)}"
            f"A{f(r)} {f(r)} 0 1 0 {f(cx + r)} {f(cy)}Z")


def _png(size: int, rows: list[bytes], palette: bytes, alpha: bytes) -> bytes:
    """A square PNG with 16 colours, two pixels to a byte."""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 4, 3, 0, 0, 0))
            + chunk(b"PLTE", palette) + chunk(b"tRNS", alpha)
            + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + r for r in rows), 9)) + chunk(b"IEND", b""))


@lru_cache(maxsize=None)
def _grain_tile(strength: float, size: int = 112, seed: int = 5) -> str:
    """Paper fibres as a repeating tile: soft noise in two sizes, dark ink and white, mostly
    clear. Returned as base64."""
    rng = random.Random(seed)
    noise = [[rng.gauss(0, 1) for _ in range(size)] for _ in range(size)]

    def soften(m, dx, dy):   # wraps round, so the tile repeats without seams
        return [[(2 * m[y][x] + m[(y - dy) % size][(x - dx) % size] + m[(y + dy) % size][(x + dx) % size]) / 4
                 for x in range(size)] for y in range(size)]

    fine = soften(soften(noise, 1, 0), 0, 1)
    coarse = soften(soften(soften(fine, 1, 1), 2, 0), 0, 2)

    def level(x, y):   # 0 is clear, 1-7 ever more ink, 8-14 ever more white
        q = max(-7, min(7, round((fine[y][x] * 2.6 + coarse[y][x] * 0.9) * 2.6)))
        return q if q >= 0 else 7 - q

    rows = [bytes(level(x, y) << 4 | level(x + 1, y) for x in range(0, size, 2)) for y in range(size)]
    ink = bytes(int(INK[i:i + 2], 16) for i in (1, 3, 5))
    alpha = bytes(round(k * 17 * strength) for k in range(1, 8))
    return base64.b64encode(_png(size, rows, b"\0\0\0" + ink * 7 + b"\xff\xff\xff" * 7, b"\0" + alpha * 2)).decode()


def grain(d: Doc, w: float, h: float, strength: float = 0.5, corner: float = 0.0) -> str:
    """Paper texture over a whole scene."""
    size = 112
    gid = d.shared("grain", lambda gid: (
        f'<pattern id="{gid}" width="{size}" height="{size}" patternUnits="userSpaceOnUse">'
        f'<image width="{size}" height="{size}" style="image-rendering:pixelated" href="data:image/png;base64,{_grain_tile(strength)}"/></pattern>'))
    r = f' rx="{f(corner)}"' if corner else ""
    return f'<rect width="{f(w)}" height="{f(h)}"{r} fill="url(#{gid})"/>'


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


def pine_tiers(base: float, h: float) -> list[tuple[float, float, float]]:
    """(tip, bottom, half width) of each tier of a pine `h` tall standing on `base`."""
    top, foot = base - h, base - h * 0.09
    tiers = 3 if h < 130 else 4
    span = foot - top
    out = []
    for i in range(tiers):
        tip = top + i * span / (tiers + 0.7)
        bottom = foot if i == tiers - 1 else tip + span * 0.5
        out.append((tip, bottom, h * 0.25 * (0.45 + 0.55 * (i + 1) / tiers)))
    return out


def pine_outline_d(x: float, base: float, h: float) -> str:
    """A pine's outline, close enough to cast its shadow."""
    tiers = pine_tiers(base, h)
    right = []
    for i, (tip, bottom, half) in enumerate(tiers):
        right.append((x + half, bottom))
        if i + 1 < len(tiers):
            ntip, nbottom, nhalf = tiers[i + 1]
            right.append((x + nhalf * (bottom - ntip) / (nbottom - ntip) * 0.9, bottom - 2))
    trunk = [(x + h * 0.035, base), (x - h * 0.035, base)]
    return poly_d([(x, tiers[0][0])] + right + trunk + [(2 * x - px, py) for px, py in reversed(right)])


def pine_half_width(base: float, h: float, y: float) -> float:
    """How far a pine's branches reach either side of its trunk at height `y`."""
    return max([half * (y - tip) / (bottom - tip) for tip, bottom, half in pine_tiers(base, h) if tip <= y <= bottom],
               default=0.0)


def pine(d: Doc, T: dict, x: float, base: float, h: float, *, snow: bool | str = True, light: str = "right",
         jitter: float = 0.7, colors: tuple[str, str, str, str] | None = None) -> str:
    """A paper pine standing on `base`, `h` tall: stacked tiers with drooping branch tips,
    one half a shade lighter like folded paper.
    snow: "caps" (or True) puts a cap of snow on each tier, "tips" a little on each branch tip
    (for a decorated tree that should stay green), False none.
    colors: (needles, lit needles, snow, trunk), for pines far away; the theme's by default."""
    snow = "caps" if snow is True else snow
    dark, bright, snow_c, bark = colors or (T["pine"], T["pine_light"], T["snow"], T["bark"])
    rng = d.rng
    trunk_h = h * 0.09
    foot = base - trunk_h
    out = [f'<rect x="{f(x - h * 0.035)}" y="{f(foot - 3)}" width="{f(h * 0.07)}" height="{f(trunk_h + 3)}" fill="{bark}"/>']
    for tip, bottom, half in pine_tiers(base, h):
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
        out.append(f'<path d="{poly_d(outline)}" fill="{dark}"/>')
        # the lit half: from the tip down the lit side to the middle of the bottom
        lit_side = right if light == "right" else left[::-1]
        lit = cut_edge([(x, tip)] + lit_side[1:] + [(x + (half if light == "right" else -half) * 0.04, bottom - 2)], rng, 9, jitter * 0.6)
        out.append(f'<path d="{poly_d(lit)}" fill="{bright}"/>')
        if snow == "tips":
            step = 2 * half / (tips * 2)
            lumps = [x + half - step * k for k in range(0, tips * 2 + 1, 2)]
            out.append("".join(f'<ellipse cx="{f(lx + rng.uniform(-1, 1))}" cy="{f(bottom - 3.2)}" rx="{f(step * 0.62)}" '
                               f'ry="{f(2.3 + rng.uniform(0, 0.6))}" fill="{snow_c}"/>' for lx in lumps))
        elif snow:
            cap = drop * 0.36
            w_cap = half * 0.36 + 3
            wave = [(x + w_cap, tip + cap)]
            for k in range(1, 4):
                wave.append((x + w_cap - 2 * w_cap * k / 4, tip + cap + (3.2 if k % 2 else -1.5)))
            wave.append((x - w_cap, tip + cap))
            out.append(f'<path d="{poly_d(cut_edge([(x, tip - 1)] + wave + [(x, tip - 1)], rng, 8, 0.5))}" fill="{snow_c}"/>')
    return "".join(out)


def snowfall(d: Doc, region, n: int, color: str, size=(1.4, 3.2), speed: float = 34.0, sheets: int = 2) -> str:
    """Falling snow. Each flake rests somewhere in `region` (where it stays when motion is off).
    The flakes fall in a few sheets, each at its own speed and sway: a sheet is drawn twice, one
    region-height apart, and slides down by that height on a loop, so the snow never runs out.
    A handful of moving sheets is far cheaper to draw than a moving group per flake."""
    x0, y0, x1, y1 = region
    height = y1 - y0
    fall = f"fall{round(height)}"
    d.once(fall, f"@keyframes {fall}{{from{{transform:translateY(0)}}to{{transform:translateY({f(height)}px)}}}}")
    d.once("sway", "@keyframes sway{0%,100%{transform:translateX(-7px)}50%{transform:translateX(7px)}}")
    rng = d.rng
    flakes: list[list[str]] = [[] for _ in range(sheets)]
    for i in range(n):
        x = rng.uniform(x0, x1)
        y = y0 + (i + rng.random()) * height / n
        flakes[i % sheets].append(f'<circle cx="{f(x, 1)}" cy="{f(y, 1)}" r="{f(rng.uniform(*size), 1)}" fill="{color}"/>')
    parts = []
    for k, sheet in enumerate(flakes):
        gid = d.uid("flakes")
        dur = height / speed * (1.25 - 0.5 * k / max(1, sheets - 1))
        parts.append(f'<g style="animation:sway {f(5.5 + 2.5 * k, 1)}s ease-in-out infinite">'
                     f'<g style="animation:{fall} {f(dur, 1)}s linear infinite">'
                     f'<g id="{gid}">{"".join(sheet)}</g><use href="#{gid}" y="{f(-height)}"/></g></g>')
    return "".join(parts)
