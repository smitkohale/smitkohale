"""Small helpers for writing compact, hand-tuned SVG documents."""
from __future__ import annotations

import random
from html import escape

# Every file stops moving for people who ask their system for less motion.
REDUCED_MOTION = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def f(x: float, digits: int = 2) -> str:
    """A number written as short as possible: '12', '3.5', '-0.25'."""
    s = f"{x:.{digits}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def pts(points, digits: int = 1) -> str:
    """'x,y x,y ...' for polygon/polyline points."""
    return " ".join(f"{f(x, digits)},{f(y, digits)}" for x, y in points)


def poly_d(points, close: bool = True, digits: int = 1) -> str:
    """Path data for a straight-edged outline."""
    head, *rest = points
    d = f"M{f(head[0], digits)} {f(head[1], digits)}" + "".join(f"L{f(x, digits)} {f(y, digits)}" for x, y in rest)
    return d + ("Z" if close else "")


def smooth_d(points, close: bool = True, tension: float = 0.5, digits: int = 1) -> str:
    """Path data for a smooth Catmull-Rom curve through `points`."""
    n = len(points)
    if n < 3:
        return poly_d(points, close, digits)
    def p(i):
        return points[i % n] if close else points[max(0, min(n - 1, i))]
    d = f"M{f(points[0][0], digits)} {f(points[0][1], digits)}"
    last = n if close else n - 1
    for i in range(last):
        p0, p1, p2, p3 = p(i - 1), p(i), p(i + 1), p(i + 2)
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        d += f"C{f(c1[0], digits)} {f(c1[1], digits)} {f(c2[0], digits)} {f(c2[1], digits)} {f(p2[0], digits)} {f(p2[1], digits)}"
    return d + ("Z" if close else "")


def pivot(px: float, py: float, cls: str, inner: str, style: str = "") -> str:
    """Wraps `inner` so CSS transforms on `cls` turn and scale around (px, py). The animated
    group itself never has a transform attribute, which its CSS transform would replace."""
    st = f' style="{style}"' if style else ""
    return (f'<g transform="translate({f(px)} {f(py)})"><g class="{cls}"{st}>'
            f'<g transform="translate({f(-px)} {f(-py)})">{inner}</g></g></g>')


def keyframes(name: str, total: float, frames) -> str:
    """@keyframes from (seconds, css) pairs; the seconds become percentages of `total`, so a
    story told in seconds stays readable."""
    stops = "".join(f"{f(t / total * 100, 2)}%{{{css}}}" for t, css in frames)
    return f"@keyframes {name}{{{stops}}}"


def lerp(a, b, t):
    return a + (b - a) * t


def hex_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a: str, b: str, t: float) -> str:
    """Blend two hex colours (t=0 gives a, t=1 gives b)."""
    ra, rb = hex_rgb(a), hex_rgb(b)
    return "#" + "".join(f"{round(lerp(x, y, t)):02x}" for x, y in zip(ra, rb))


class Doc:
    """One SVG file: collects defs, glyph outlines, CSS and body markup."""

    def __init__(self, width: float, height: float, title: str, desc: str = "", seed: int = 7, below: float = 0):
        """below: empty room under the picture, on top of its height."""
        self.w, self.h, self.below = width, height, below
        self.title, self.desc = title, desc
        self.defs: list[str] = []
        self.css: list[str] = []
        self.body: list[str] = []
        self.glyphs: dict[str, str] = {}
        self.rng = random.Random(seed)
        self._n = 0
        self._seen: set[str] = set()
        self._shared: dict[str, str] = {}

    def uid(self, base: str) -> str:
        self._n += 1
        return f"{base}{self._n}"

    def add(self, *parts: str) -> "Doc":
        self.body.extend(p for p in parts if p)
        return self

    def define(self, *parts: str) -> "Doc":
        self.defs.extend(parts)
        return self

    def style(self, css: str) -> "Doc":
        self.css.append(css.strip())
        return self

    def once(self, key: str, css: str) -> "Doc":
        """Adds CSS (usually shared keyframes) only the first time it's asked for."""
        if key not in self._seen:
            self._seen.add(key)
            self.style(css)
        return self

    def shared(self, key: str, build) -> str:
        """Defines something once per file (a filter, a reusable shape) and returns its id.
        `build(id)` returns the markup to put in <defs>."""
        if key not in self._shared:
            self._shared[key] = gid = self.uid(key)
            self.define(build(gid))
        return self._shared[key]

    def render(self) -> str:
        h = self.h + self.below
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{f(self.w)}" height="{f(h)}" '
                f'viewBox="0 0 {f(self.w)} {f(h)}" role="img" aria-labelledby="title" fill="none">')
        out = [head, f'<title id="title">{escape(self.title)}</title>']
        if self.desc:
            out.append(f"<desc>{escape(self.desc)}</desc>")
        out.append("<style>" + "".join(self.css) + REDUCED_MOTION + "</style>")
        glyph_defs = [f'<path id="{gid}" d="{d}"/>' for gid, d in self.glyphs.items()]
        if self.defs or glyph_defs:
            out.append("<defs>" + "".join(self.defs + glyph_defs) + "</defs>")
        if self.below:          # a frame of its own, wider than the picture, cuts off what hangs over the bottom edge
            w = f(self.w + 20)
            out += [f'<svg x="-10" width="{w}" height="{f(self.h)}" viewBox="-10 0 {w} {f(self.h)}">', *self.body, "</svg>"]
        else:
            out += self.body
        out.append("</svg>")
        return "\n".join(out) + "\n"
