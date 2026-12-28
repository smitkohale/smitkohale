"""What the winter scenes are made of: the night sky, northern lights, folded-paper mountains,
a treeline, a cabin, a frozen lake. Each function returns markup in page units, drawn with the
kit in paper.py."""
from __future__ import annotations

import math
import random

from . import paper
from .paper import height_at
from .svg import Doc, f, mix, poly_d


def sky_sheet(w: float, bottom: float, r: float, color: str) -> str:
    """The dark sheet at the very back of a picture w wide, with its top corners rounded, down to
    `bottom`. Keep that above the picture's rounded bottom corners: under the light snow there it
    would show as a dark hairline."""
    k = r * 0.4477
    return (f'<path class="back" d="M0 {f(bottom)}L0 {f(r)}C0 {f(k)} {f(k)} 0 {f(r)} 0L{f(w - r)} 0C{f(w - k)} 0 {f(w)} {f(k)} {f(w)} {f(r)}'
            f'L{f(w)} {f(bottom)}Z" fill="{color}"/>')


def scatter(rng: random.Random, n: int, region, avoid=(), gap: float = 24.0) -> list[tuple[float, float]]:
    """Up to n points in `region`, none closer than `gap` and none inside an `avoid` box."""
    x0, y0, x1, y1 = region
    out: list[tuple[float, float]] = []
    for _ in range(n * 80):
        if len(out) == n:
            break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if any(a <= x <= c and b <= y <= e for a, b, c, e in avoid):
            continue
        if all((x - px) ** 2 + (y - py) ** 2 >= gap * gap for px, py in out):
            out.append((x, y))
    return out


def sparkle_d(x: float, y: float, r: float) -> str:
    """A four-pointed twinkle with curved sides."""
    k = r * 0.16
    return (f"M{f(x)} {f(y - r)}Q{f(x + k)} {f(y - k)} {f(x + r)} {f(y)}Q{f(x + k)} {f(y + k)} {f(x)} {f(y + r)}"
            f"Q{f(x - k)} {f(y + k)} {f(x - r)} {f(y)}Q{f(x - k)} {f(y - k)} {f(x)} {f(y - r)}Z")


def stars(d: Doc, T: dict, n: int, region, avoid=(), gap: float = 30.0) -> str:
    """Stars, a third of them twinkling."""
    d.once("tw", ".tw{animation:tw 3.8s ease-in-out infinite}@keyframes tw{0%,100%{opacity:1}50%{opacity:.25}}")
    rng = d.rng
    still, out = [], []
    for i, (x, y) in enumerate(scatter(rng, n, region, avoid, gap)):
        r = rng.uniform(0.9, 1.9)
        if i % 3:
            still.append(paper.circle_d(x, y, r))
            continue
        shape = sparkle_d(x, y, rng.uniform(4.5, 7)) if i % 9 == 0 else paper.circle_d(x, y, r)
        out.append(f'<path class="tw" style="animation-delay:{f(-rng.uniform(0, 3.8), 1)}s" d="{shape}" fill="{T["star"]}"/>')
    return f'<path d="{"".join(still)}" fill="{T["star"]}" fill-opacity=".75"/>' + "".join(out)


def aurora(d: Doc, T: dict, hem, tall, *, alpha: float = 1.0, lean: float = 16.0, width=(9.0, 19.0),
           seconds: float = 11.0) -> str:
    """A curtain of northern lights made of tissue-paper strips. `hem` is the curve its lower
    edge follows, `tall` how long the strips are along the way (both as points). The strips are
    joined into six shapes (hem, middle and top, two tones each) that sway and shimmer."""
    rng = d.rng
    k = d.uid("aur")
    line, size = paper.curve(hem, per=12), paper.curve(tall, per=12)
    x, i = hem[0][0], 0
    joined: dict[tuple[int, int], list[str]] = {}
    long = 1.0
    while x < hem[-1][0]:
        w = rng.uniform(*width)
        long = 0.55 * long + 0.45 * rng.uniform(0.62, 1.38)
        h = height_at(size, x) * long
        if h > 4:
            y0, y1 = height_at(line, x) + rng.uniform(-3, 3), height_at(line, x + w) + rng.uniform(-3, 3)
            at = lambda t, side: ((x + 0.7 if side == 0 else x + w - 0.7) + lean * t, (y0 if side == 0 else y1) - h * t)
            a, b = 0.2 + rng.uniform(-0.05, 0.05), 0.6 + rng.uniform(-0.09, 0.09)
            for band, (lo, hi) in enumerate(((0, a), (a, b), (b, 1))):
                top_cut = rng.uniform(-0.05, 0.05) if band == 2 else 0
                joined.setdefault((band, i % 2), []).append(
                    poly_d([at(lo, 0), at(lo, 1), at(hi + top_cut, 1), at(hi, 0)]))
        x += w
        i += 1
    d.once(k, f"@keyframes {k}{{from{{transform:translateX(-7px) skewX(-2.5deg)}}to{{transform:translateX(9px) skewX(3deg)}}}}")
    d.once("shimmer", "@keyframes shimmer{0%,100%{opacity:1}50%{opacity:.62}}")
    strength = (0.95, 0.62, 0.44)
    out = []
    for (band, tone), parts in sorted(joined.items(), reverse=True):
        a = strength[band] * (1 if tone == 0 else 0.68) * alpha
        secs = seconds * (1 + 0.16 * band)
        glow = 5.2 + 1.7 * band + 2.3 * tone
        out.append(f'<path d="{"".join(parts)}" fill="{T["aurora"][band]}" fill-opacity="{f(a, 3)}" '
                   f'style="animation:shimmer {f(glow, 1)}s ease-in-out {f(-1.9 * band - 2.6 * tone, 1)}s infinite"/>')
    return (f'<g transform="translate(0 {f(hem[0][1])})"><g style="animation:{k} {f(seconds)}s ease-in-out infinite alternate">'
            f'<g transform="translate(0 {f(-hem[0][1])})">{"".join(out)}</g></g></g>')


def peak(T: dict, colors, x: float, y: float, left: float, right: float, base: float, rng: random.Random, *,
         snow: float = 0.4) -> str:
    """A mountain folded from paper, its top at (x, y): a lit side and a shaded side meeting on
    a crooked ridge, a few creases, and snow down to `snow` of the way."""
    lit, shade, snow_lit, snow_shade = colors
    tall = base - y

    def side(reach, sign):   # the outline from the top down to the foot
        pts = [(x, y)]
        for t in (0.22, 0.45, 0.7):
            pts.append((x + sign * reach * (t + rng.uniform(-0.05, 0.05)), y + tall * (t + rng.uniform(-0.05, 0.03))))
        return pts + [(x + sign * reach, base)]

    lefts, rights = side(left, -1), side(right, 1)
    drift = rng.uniform(-0.1, 0.16) * (left + right)
    crease = [(x, y)]
    for i, t in enumerate((0.18, 0.38, 0.6, 0.8, 1.0)):
        crease.append((x + drift * t + (1 if i % 2 else -1) * (left + right) * rng.uniform(0.02, 0.055), y + tall * t))

    def along(line, t):
        """The point `t` of the way down a line, by height."""
        want = y + tall * t
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            if ay <= want <= by and by > ay:
                return (ax + (bx - ax) * (want - ay) / (by - ay), want)
        return line[-1]

    def cap(edge, colour, sign):
        """Snow between the outline and the ridge, with a ragged lower edge."""
        s = snow * rng.uniform(0.85, 1.1)
        outer = [p for p in edge if p[1] < y + tall * s] + [along(edge, s)]
        inner = [p for p in crease if p[1] < y + tall * s * 1.1] + [along(crease, s * 1.1)]
        (ax, ay), (bx, by) = outer[-1], inner[-1]
        teeth = []
        n = 5
        for i in range(1, n):
            u = i / n
            deep = tall * snow * (rng.uniform(0.16, 0.4) if i % 2 else -rng.uniform(0.1, 0.24))
            teeth.append((ax + (bx - ax) * u, ay + (by - ay) * u + deep))
        return f'<path d="{poly_d(outer + teeth + inner[::-1])}" fill="{colour}"/>'

    fold = mix(lit, shade, 0.5)
    dark = mix(shade, paper.INK, 0.28)
    folds = (poly_d([along(lefts, 0.42), along(crease, 0.62), (x - left * 0.42, base), along(lefts, 0.75)])
             + poly_d([along(crease, 0.72), (x + drift * 0.8 - left * 0.06, base), (x - left * 0.2, base)]))
    dark_folds = (poly_d([along(rights, 0.5), along(crease, 0.7), (x + right * 0.35, base), (x + right * 0.68, base)])
                  + poly_d([along(crease, 0.36), along(crease, 0.6), along(rights, 0.46)]))
    outline = poly_d(lefts[::-1] + rights[1:])
    return (paper.cast(outline, 1, strength=0.8)
            + f'<path d="{outline}" fill="{lit}"/>'
            + f'<path d="{poly_d(rights + crease[:0:-1])}" fill="{shade}"/>'
            + f'<path d="{folds}" fill="{fold}"/><path d="{dark_folds}" fill="{dark}" fill-opacity=".6"/>'
            + (cap(lefts, snow_lit, -1) + cap(rights, snow_shade, 1) if snow else ""))


def tree_d(x: float, base: float, h: float) -> str:
    """A small spruce as one outline, for treelines far away."""
    w = h * 0.3
    return poly_d([(x, base - h), (x + w * 0.42, base - h * 0.62), (x + w * 0.24, base - h * 0.62), (x + w * 0.74, base - h * 0.32),
                   (x + w * 0.42, base - h * 0.32), (x + w, base), (x - w, base), (x - w * 0.42, base - h * 0.32),
                   (x - w * 0.74, base - h * 0.32), (x - w * 0.24, base - h * 0.62), (x - w * 0.42, base - h * 0.62)])


def treeline(T: dict, edge, spots, color: str, snow: str) -> str:
    """Small spruces standing along an edge, joined into two shapes: needles, and a little snow
    on the left of each tree."""
    trees, tips = [], []
    for x, h in spots:
        base = height_at(edge, x) + 3
        trees.append(tree_d(x, base, h))
        w = h * 0.3
        tips.append(poly_d([(x, base - h), (x + w * 0.1, base - h * 0.78), (x - w * 0.12, base - h * 0.7), (x - w * 0.4, base - h * 0.62)])
                    + poly_d([(x - w * 0.24, base - h * 0.6), (x - w * 0.02, base - h * 0.5), (x - w * 0.3, base - h * 0.4), (x - w * 0.72, base - h * 0.32)]))
    return f'<path d="{"".join(trees)}" fill="{color}"/><path d="{"".join(tips)}" fill="{snow}"/>'


def smoke(d: Doc, x: float, y: float, r: float, color: str, rise: float = 58.0, drift: float = 20.0) -> str:
    """Puffs of smoke climbing from (x, y)."""
    key = f"smoke{round(rise)}"
    d.once(key, f".{key}{{transform-box:fill-box;transform-origin:center;animation:{key} 5.4s ease-out infinite}}"
                f"@keyframes {key}{{0%{{transform:translate(0,0) scale(.45);opacity:0}}14%{{opacity:.85}}"
                f"100%{{transform:translate({f(drift)}px,{f(-rise)}px) scale(2);opacity:0}}}}")
    return "".join(f'<circle class="{key}" style="animation-delay:{f(-k * 1.35)}s" cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{color}"/>'
                   for k in range(4))


def cabin(d: Doc, T: dict, x: float, base: float, w: float = 84.0, rise: float = 58.0) -> str:
    """A log cabin with two lit windows, thick snow on its roof and a chimney whose smoke climbs by `rise`."""
    wall, x0 = w * 0.42, x - w / 2
    top = base - wall
    peak_y, eave = top - w * 0.3, w * 0.11
    logs = "".join(f"M{f(x0)} {f(top + wall * k / 5)}h{f(w)}" for k in range(1, 5))
    pane = lambda px, pw, ph: (f'<rect x="{f(px)}" y="{f(top + wall * 0.26)}" width="{f(pw)}" height="{f(ph)}" fill="{T["amber"]}"/>'
                               f'<path d="M{f(px + pw / 2)} {f(top + wall * 0.26)}v{f(ph)}M{f(px)} {f(top + wall * 0.26 + ph / 2)}h{f(pw)}" '
                               f'stroke="{T["wood_deep"]}" stroke-width="{f(w * 0.022)}"/>')
    chim_x, chim_y = x + w * 0.2, peak_y + w * 0.02
    roof = [(x0 - eave, top + 2), (x, peak_y), (x0 + w + eave, top + 2)]
    snow = [(x0 - eave - 3, top + 2), (x0 - eave - 1, top - w * 0.05), (x - w * 0.04, peak_y - w * 0.075), (x + w * 0.05, peak_y - w * 0.075),
            (x0 + w + eave + 1, top - w * 0.05), (x0 + w + eave + 3, top + 2), (x0 + w + eave * 0.2, top - w * 0.03),
            (x, peak_y + w * 0.05), (x0 - eave * 0.2, top - w * 0.03)]
    outline = poly_d([(x0, base), (x0, top), (x0 - eave, top), (x, peak_y - 4), (x0 + w + eave, top), (x0 + w, top), (x0 + w, base)])
    door_w = w * 0.17
    return (smoke(d, chim_x + w * 0.045, chim_y - w * 0.07, w * 0.055, T["snow_mid"], rise)
            + paper.cast(outline, 1)
            + f'<rect x="{f(chim_x)}" y="{f(chim_y - w * 0.04)}" width="{f(w * 0.09)}" height="{f(w * 0.2)}" fill="{T["wood_deep"]}"/>'
            + f'<rect x="{f(chim_x - 2)}" y="{f(chim_y - w * 0.075)}" width="{f(w * 0.09 + 4)}" height="{f(w * 0.05)}" rx="2" fill="{T["snow"]}"/>'
            + f'<path d="{poly_d([(x0, base), (x0, top), (x, peak_y), (x0 + w, top), (x0 + w, base)])}" fill="{T["wood"]}"/>'
            + f'<path d="{logs}" stroke="{T["wood_deep"]}" stroke-width="{f(w * 0.018)}"/>'
            + f'<path d="{poly_d(roof + [(x0 + w + eave - 4, top + 5), (x, peak_y + 6), (x0 - eave + 4, top + 5)])}" fill="{T["wood_deep"]}"/>'
            + f'<path d="{poly_d(snow)}" fill="{T["snow"]}"/>'
            + pane(x0 + w * 0.12, w * 0.19, wall * 0.42) + pane(x0 + w * 0.69, w * 0.19, wall * 0.42)
            + f'<rect x="{f(x - door_w / 2)}" y="{f(base - wall * 0.62)}" width="{f(door_w)}" height="{f(wall * 0.62)}" fill="{T["wood_deep"]}"/>'
            + f'<circle cx="{f(x + door_w * 0.28)}" cy="{f(base - wall * 0.3)}" r="1.4" fill="{T["amber"]}"/>')


def cracks(rng: random.Random, starts, reach: float = 70.0) -> str:
    """Fine cracks in the ice, flattened by the low view: path data for one thin stroke."""
    out = []
    for x, y in starts:
        a = rng.uniform(-0.5, 0.5) + (math.pi if rng.random() < 0.5 else 0)
        pts = [(x, y)]
        for _ in range(rng.randint(3, 5)):
            a += rng.uniform(-0.6, 0.6)
            step = rng.uniform(0.18, 0.36) * reach
            pts.append((pts[-1][0] + step * math.cos(a), pts[-1][1] + step * math.sin(a) * 0.34))
        out.append(poly_d(pts, close=False))
        bx, by = pts[len(pts) // 2]
        b = a + rng.choice((-1, 1)) * 1.1
        out.append(poly_d([(bx, by), (bx + 0.3 * reach * math.cos(b), by + 0.3 * reach * math.sin(b) * 0.34)], close=False))
    return "".join(out)


def sliver_d(x: float, y: float, w: float, h: float) -> str:
    """A long flat lozenge: a reflection on ice."""
    return f"M{f(x - w / 2)} {f(y)}Q{f(x)} {f(y - h)} {f(x + w / 2)} {f(y)}Q{f(x)} {f(y + h)} {f(x - w / 2)} {f(y)}Z"


def twigs(T: dict, x: float, y: float, h: float, rng: random.Random) -> str:
    """Dry stalks sticking out of the snow, each with a dab of snow on top."""
    lines, dabs = [], []
    for k in range(3):
        lean = (k - 1) * h * 0.22 + rng.uniform(-3, 3)
        tall = h * rng.uniform(0.7, 1.05)
        lines.append(f"M{f(x + 4 * (k - 1))} {f(y)}q{f(lean * 0.2)} {f(-tall * 0.6)} {f(lean)} {f(-tall)}")
        dabs.append(paper.circle_d(x + 4 * (k - 1) + lean, y - tall, 3.1))
    return (f'<path d="{"".join(lines)}" stroke="{T["bark"]}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="{"".join(dabs)}" fill="{T["snow"]}"/>')
