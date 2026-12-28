"""Snow lying on letters: it settles on whatever faces the sky, so its shape is worked out from
each letter's own outline."""
from __future__ import annotations

import random

from .svg import Doc, f, smooth_d
from .typeset import Face

STEEPEST = 1.35     # snow slides off slopes steeper than this (rise over run)


def skyline(face: Face, ch: str, size: float) -> list[tuple[float, float]]:
    """The topmost point of a letter in each narrow column, left to right, at `size`, with the
    baseline at y = 0 and up being negative. Columns without ink are left out."""
    k = size / face.upm
    outlines = [[(x * k, -y * k) for x, y in c] for c in face.contours(face.glyph(ch))]
    if not outlines:
        return []
    xs = [x for c in outlines for x, _ in c]
    dx = size / 90
    out = []
    x = min(xs) + dx / 2
    while x < max(xs):
        tops = [y0 + (y1 - y0) * (x - x0) / (x1 - x0)
                for c in outlines for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]) if (x0 <= x) != (x1 <= x)]
        if tops:
            out.append((x, min(tops)))
        x += dx
    return out


def ledges(top, size: float) -> list[list[tuple[float, float]]]:
    """The stretches of a skyline that are flat and wide enough to hold snow."""
    runs, run = [], []
    for a, b in zip(top, top[1:]):
        gap = b[0] - a[0] > size / 45
        steep = abs(b[1] - a[1]) > STEEPEST * (b[0] - a[0])
        if gap or steep:
            runs.append(run)
            run = []
        else:
            run = run or [a]
            run.append(b)
    runs.append(run)
    return [r for r in runs if len(r) > 2 and r[-1][0] - r[0][0] >= size * 0.05
            and min(y for _, y in r) < -size * 0.2]   # not on the tail of an a, down at the baseline


def _cap(run, size: float, rng: random.Random, thick: float, sink: float = 0.0) -> str:
    """One pillow of snow on a ledge: it hangs over both ends a little and dips into the letter
    here and there. `sink` lowers the lower edge, for the shaded underside."""
    x0, x1 = run[0][0], run[-1][0]
    w = x1 - x0
    over = size * 0.022
    high = size * (0.04 + 0.075 * min(1.0, w / (0.42 * size))) * thick

    def top(x):
        x = min(max(x, x0), x1)
        i = min(range(len(run)), key=lambda j: abs(run[j][0] - x))
        return run[i][1]

    n = max(5, round(w / (size * 0.07)))
    pts = [(x0 - over, top(x0) + size * 0.012 + sink)]
    for i in range(n + 1):
        u = i / n
        round_off = (1 - abs(2 * u - 1) ** 3.4) ** (1 / 3.4)
        bump = 1 + (rng.uniform(-0.13, 0.13) if 0 < i < n else 0)
        x = x0 - over * 0.7 + u * (w + 1.4 * over)
        pts.append((x, top(x) - high * (0.35 + 0.65 * round_off) * bump))
    pts.append((x1 + over, top(x1) + size * 0.012 + sink))
    m = max(2, round(w / (size * 0.1)))
    for i in range(1, m):
        x = x1 - w * i / m
        pts.append((x, top(x) + size * (0.012 + (0.034 if i % 2 else 0.008) * rng.uniform(0.6, 1.3)) + sink))
    return smooth_d(pts, tension=0.9)


def caps(face: Face, text: str, x: float, y: float, size: float, rng: random.Random, *, tracking: float = 0.0,
         thick: float = 1.0, sink: float = 0.0) -> list[list[str]]:
    """The snow on each character of `text` (baseline at y): a list of outlines per character,
    empty for spaces."""
    k = size / face.upm
    xs, at, prev = [], 0.0, None
    for ch in text:   # laid out like Face.layout, one entry per character
        g = face.glyph(ch)
        if prev is not None:
            at += face.kern(prev, g) + tracking * face.upm
        xs.append(at * k)
        at += face.advance[g]
        prev = g
    return [[_cap([(x + gx + px, y + py) for px, py in run], size, rng, thick, sink)
             for run in ledges(skyline(face, ch, size), size)]
            for ch, gx in zip(text, xs)]


def snow_letters(d: Doc, face: Face, text: str, x: float, y: float, size: float, snow: str, shade: str, *,
                 tracking: float = 0.0, thick: float = 1.0, fall: bool = False, start: float = 0.3,
                 step: float = 0.09) -> str:
    """The snow on `text`, white with a shaded underside. With `fall`, each letter's snow drops
    from above the picture when it loads."""
    seed = d.rng.randrange(1 << 30)
    white = caps(face, text, x, y, size, random.Random(seed), tracking=tracking, thick=thick)
    under = caps(face, text, x, y, size, random.Random(seed), tracking=tracking, thick=thick, sink=size * 0.02)
    if not fall:
        return "".join(f'<path d="{"".join(p)}" fill="{c}"/>' for p, c in
                       (([q for cap in under for q in cap], shade), ([q for cap in white for q in cap], snow)))
    d.once("plop", f"@keyframes plop{{0%{{transform:translateY({f(-y - size * 0.3)}px);animation-timing-function:cubic-bezier(.5,0,.9,.55)}}"
                   "62%{transform:translateY(4px)}78%{transform:translateY(-2.5px)}100%{transform:translateY(0)}}"
                   ".plop{animation:plop .85s ease-out both}")
    out, k = [], 0
    for lo, hi in zip(under, white):
        if hi:
            out.append(f'<g class="plop" style="animation-delay:{f(start + k * step)}s"><path d="{"".join(lo)}" fill="{shade}"/>'
                       f'<path d="{"".join(hi)}" fill="{snow}"/></g>')
            k += 1
    return "".join(out)
