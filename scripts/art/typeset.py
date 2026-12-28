"""Draws text as glyph outlines, so every viewer sees the same letters.

SVG files shown in a README can't load web fonts. A line of text is one path, because a browser
draws an animated picture all over again for every frame, one shape after the other. Only letters
that move by themselves are shapes of their own: each glyph is written once into the file's <defs>
and placed with <use>. Kerning comes from the font's GPOS table.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from .svg import Doc, f

FONTS = Path(__file__).resolve().parent.parent / "fonts"


class _FlatPen(BasePen):
    """Records a glyph's outlines as straight-sided polygons, curves cut into short steps."""

    STEPS = 10

    def __init__(self, glyphset):
        super().__init__(glyphset)
        self.contours: list[list[tuple[float, float]]] = []

    def _moveTo(self, p):
        self.contours.append([p])

    def _lineTo(self, p):
        self.contours[-1].append(p)

    def _curveToOne(self, b, c, e):
        a = self._getCurrentPoint()
        for k in range(1, self.STEPS + 1):
            t = k / self.STEPS
            u = 1 - t
            self.contours[-1].append(tuple(u ** 3 * a[i] + 3 * u * u * t * b[i] + 3 * u * t * t * c[i] + t ** 3 * e[i]
                                           for i in (0, 1)))


class _InkPen(BasePen):
    """Writes glyphs one after the other into a single path, y down, on a grid of `grid` font units."""

    def __init__(self, glyphset, grid: int):
        super().__init__(glyphset)
        self.grid, self.dx, self.at, self.out = grid, 0.0, (0, 0), []

    def _step(self, *points) -> str:
        on_grid = [(round((x + self.dx) / self.grid), round(-y / self.grid)) for x, y in points]
        x0, y0 = self.at
        self.at = on_grid[-1]
        return " ".join(f"{x - x0} {y - y0}" for x, y in on_grid).replace(" -", "-")

    def _moveTo(self, p):
        self.out.append("m" + self._step(p))
        self.start = self.at

    def _lineTo(self, p):
        self.out.append("l" + self._step(p))

    def _qCurveToOne(self, b, e):
        self.out.append("q" + self._step(b, e))

    def _curveToOne(self, b, c, e):
        self.out.append("c" + self._step(b, c, e))

    def _closePath(self):
        self.out.append("z")
        self.at = self.start


class Face:
    def __init__(self, filename: str, key: str, axes: dict | None = None):
        font = TTFont(FONTS / filename)
        if "fvar" in font:
            font = instantiateVariableFont(font, axes or {}, inplace=False)
        self.key = key
        self.font = font
        self.upm = font["head"].unitsPerEm
        self.cmap = font.getBestCmap()
        self.glyphset = font.getGlyphSet()
        self.advance = {g: m[0] for g, m in font["hmtx"].metrics.items()}
        self.cap = font["OS/2"].sCapHeight
        self.xheight = font["OS/2"].sxHeight
        self.descent = -font["hhea"].descent
        self._pairs: dict[tuple[str, str], int] = {}
        self._classes: list = []
        self._read_kerning()
        self._paths: dict[str, str] = {}
        self._contours: dict[str, list] = {}

    # ----- metrics ------------------------------------------------------------
    def glyph(self, ch: str) -> str:
        g = self.cmap.get(ord(ch))
        if g is None:
            raise ValueError(f"{self.key}: the font has no glyph for {ch!r} (U+{ord(ch):04X}); reword the text")
        return g

    def _read_kerning(self):
        if "GPOS" not in self.font:
            return
        gpos = self.font["GPOS"].table
        wanted = set()
        for rec in gpos.FeatureList.FeatureRecord:
            if rec.FeatureTag == "kern":
                wanted.update(rec.Feature.LookupListIndex)
        for index in sorted(wanted):
            lookup = gpos.LookupList.Lookup[index]
            for sub in lookup.SubTable:
                if lookup.LookupType == 9:
                    sub = sub.ExtSubTable
                if getattr(sub, "LookupType", 2) != 2:
                    continue
                if sub.Format == 1:
                    for first, pair_set in zip(sub.Coverage.glyphs, sub.PairSet):
                        for rec in pair_set.PairValueRecord:
                            value = getattr(rec.Value1, "XAdvance", 0) if rec.Value1 else 0
                            self._pairs.setdefault((first, rec.SecondGlyph), value or 0)
                elif sub.Format == 2:
                    matrix = [[(getattr(r.Value1, "XAdvance", 0) or 0) if r.Value1 else 0 for r in row.Class2Record]
                              for row in sub.Class1Record]
                    self._classes.append((set(sub.Coverage.glyphs), sub.ClassDef1.classDefs,
                                          sub.ClassDef2.classDefs, matrix))

    def kern(self, left: str, right: str) -> int:
        if (left, right) in self._pairs:
            return self._pairs[(left, right)]
        for coverage, c1, c2, matrix in self._classes:
            if left in coverage:
                return matrix[c1.get(left, 0)][c2.get(right, 0)]
        return 0

    def layout(self, text: str, tracking: float = 0.0):
        """[(glyph, x)] in font units, plus the total advance."""
        x, out, prev = 0.0, [], None
        for ch in text:
            g = self.glyph(ch)
            if prev is not None:
                x += self.kern(prev, g) + tracking
            out.append((g, x))
            x += self.advance[g]
            prev = g
        return out, x

    def width(self, text: str, size: float, tracking: float = 0.0) -> float:
        return self.layout(text, tracking * self.upm)[1] * size / self.upm

    def path(self, g: str) -> str:
        if g not in self._paths:
            pen = SVGPathPen(self.glyphset, ntos=lambda v: f(round(v)))
            self.glyphset[g].draw(pen)
            self._paths[g] = pen.getCommands()
        return self._paths[g]

    def contours(self, g: str) -> list[list[tuple[float, float]]]:
        """The glyph's outlines as polygons, in font units with y up."""
        if g not in self._contours:
            pen = _FlatPen(self.glyphset)
            self.glyphset[g].draw(pen)
            self._contours[g] = pen.contours
        return self._contours[g]

    # ----- drawing ------------------------------------------------------------
    def ref(self, doc: Doc, g: str) -> str:
        gid = f"{self.key}-{g.replace('.', '_')}"
        if gid not in doc.glyphs:
            doc.glyphs[gid] = self.path(g)
        return gid

    def text(self, doc: Doc, text: str, x: float, y: float, size: float, fill: str = "#fff", *,
             anchor: str = "start", tracking: float = 0.0, attrs: str = "",
             each: str | None = None, step: float = 0.08, start: float = 0.0) -> str:
        """Markup for `text` with its baseline at y. `each` gives every glyph its
        own <g class=...> with a staggered animation-delay (for letter effects)."""
        k = size / self.upm
        glyphs, advance = self.layout(text, tracking * self.upm)
        width = advance * k
        x0 = x - width / 2 if anchor == "middle" else x - width if anchor == "end" else x
        if each:
            parts = []
            visible = 0
            for g, gx in glyphs:
                if not self.path(g):
                    continue
                gid = self.ref(doc, g)
                delay = start + visible * step
                parts.append(f'<g class="{each}" style="animation-delay:{f(delay)}s">'
                             f'<use href="#{gid}" transform="translate({f(x0 + gx * k)} {f(y)}) scale({f(k, 5)} {f(-k, 5)})"/></g>')
                visible += 1
            return f'<g fill="{fill}" {attrs}>' + "".join(parts) + "</g>"
        grid = max(1, int(0.04 / k))        # 0.04 units of the picture: finer than anyone can see
        pen = _InkPen(self.glyphset, grid)
        for g, gx in glyphs:
            pen.dx = gx
            self.glyphset[g].draw(pen)
        return (f'<path class="ink" fill="{fill}" transform="translate({f(x0)} {f(y)}) scale({f(k * grid, 5)})"'
                f'{" " + attrs if attrs else ""} d="{"".join(pen.out)}"/>')


@lru_cache(maxsize=None)
def display() -> Face:
    """Fraunces at its largest optical size: high contrast, soft and bookish."""
    return Face("Fraunces.ttf", "fr", {"opsz": 144})


@lru_cache(maxsize=None)
def display_text() -> Face:
    """Fraunces at a text optical size, sturdier for small headings."""
    return Face("Fraunces.ttf", "ft", {"opsz": 36})


@lru_cache(maxsize=None)
def sans(weight: int = 600) -> Face:
    return Face("Manrope.ttf", f"m{weight}", {"wght": weight})
