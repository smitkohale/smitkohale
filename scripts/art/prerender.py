"""Draws ahead of time what never moves.

A browser draws an animated SVG all over again for every frame, and the still paper scenery, with
its hundreds of hand-cut edges and soft shadows, costs it far more than the few things that move.
So `prerender` turns every stretch of still artwork into one bitmap, without loss: between two
moving things in the picture, and likewise inside something that moves as one piece, such as a
boat. What moves keeps moving, and lettering stays outlines, which are sharp at any size.
"""
from __future__ import annotations

import base64
import io
import re
import xml.etree.ElementTree as ET
from math import ceil, cos, floor, hypot, radians, sin

import resvg_py
from PIL import Image, ImageChops

from .svg import f

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
KEYFRAMES = re.compile(r"@keyframes\s+([\w-]+)\s*\{((?:[^{}]*\{[^{}]*\})*)[^{}]*\}")
MEDIA = re.compile(r"@media[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}")
INHERITED = ("fill", "fill-opacity", "fill-rule", "stroke", "stroke-width", "stroke-opacity", "stroke-linecap",
             "stroke-linejoin", "stroke-dasharray", "stroke-dashoffset", "stroke-miterlimit")
NUMBER = re.compile(r"-?(?:\d*\.\d+|\d+)(?:e-?\d+)?")
TAKES = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "a": 7}      # numbers for each step of a path


def _kind(e) -> str:
    return e.tag.rpartition("}")[2]


def _node(kind: str, **attributes):
    return ET.Element(f"{{{NS}}}{kind}", attributes)


def _wrapped(leaf, groups: list[dict]):
    """A shape inside groups with these attributes."""
    for attributes in reversed(groups):
        g = _node("g", **attributes)
        g.append(leaf)
        leaf = g
    return leaf


def _path_points(d: str) -> list[tuple[float, float]]:
    """Points that a path stays between: its corners, the handles of its curves and room for its arcs."""
    out, at, start = [], (0.0, 0.0), (0.0, 0.0)
    for command, numbers in re.findall(r"([a-zA-Z])([^a-zA-Z]*)", d):
        c, v = command.lower(), [float(n) for n in NUMBER.findall(numbers)]
        if c == "z":
            at = start
            continue
        for i in range(0, len(v), TAKES[c]):
            (ox, oy), step = at if command.islower() else (0.0, 0.0), v[i:i + TAKES[c]]
            if c == "h":
                points = [(ox + step[0], at[1])]
            elif c == "v":
                points = [(at[0], oy + step[0])]
            elif c == "a":
                (x, y), r = at, 2 * max(step[:2])
                points = [(x - r, y - r), (x + r, y + r), (ox + step[5], oy + step[6])]
            else:
                points = [(ox + step[j], oy + step[j + 1]) for j in range(0, len(step), 2)]
            out += points
            at = points[-1]
            if c == "m" and i == 0:
                start = at
    return out


def _placed(points, transform: str) -> list[tuple[float, float]]:
    """Points after a transform attribute."""
    for name, numbers in reversed(re.findall(r"(\w+)\(([^)]*)\)", transform)):
        v = [float(n) for n in NUMBER.findall(numbers)]
        if name == "translate":
            a, b, c, d, e, g = 1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0
        elif name == "scale":
            a, b, c, d, e, g = v[0], 0, 0, v[-1], 0, 0
        elif name == "rotate":
            co, si, (px, py) = cos(radians(v[0])), sin(radians(v[0])), v[1:] or (0, 0)
            a, b, c, d, e, g = co, si, -si, co, px - co * px + si * py, py - si * px - co * py
        elif name == "matrix":
            a, b, c, d, e, g = v
        else:
            raise ValueError(f"no idea where {name}({numbers}) puts things")
        points = [(a * x + c * y + e, b * x + d * y + g) for x, y in points]
    return points


def _around(boxes):
    """The box around boxes (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = zip(*boxes)
    return min(x0), min(y0), max(x1), max(y1)


def _shared(a, b):
    """What two boxes have in common, or None."""
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    return (x0, y0, x1, y1) if x0 < x1 and y0 < y1 else None


class _Picture:
    def __init__(self, svg: str, density: float):
        self.root, self.density = ET.fromstring(svg), density
        self.css = "".join(e.text or "" for e in self.root.iter(f"{{{NS}}}style"))
        self.keyframes = dict(KEYFRAMES.findall(self.css))
        self.rules: dict[str, str] = {}
        for who, what in re.findall(r"([^{}]+)\{([^{}]*)\}", MEDIA.sub("", KEYFRAMES.sub("", self.css))):
            for name in re.findall(r"\.([\w-]+)", who):
                self.rules[name] = self.rules.get(name, "") + what + ";"
        # a rule for narrow screens moves or hides these, so they can't share a bitmap with their neighbours
        self.switched = {name for rule in MEDIA.findall(self.css) for name in re.findall(r"\.([A-Za-z][\w-]*)(?=[^{}]*\{)", rule)}
        self.defs = [e for e in self.root.iter(f"{{{NS}}}defs")]
        self.defined = {e.get("id"): e for d in self.defs for e in d.iter()}
        self.shown_twice = {(u.get("href") or "")[1:] for u in self.root.iter(f"{{{NS}}}use")} - set(self.defined)
        self.moving: dict = {}

    # ----- what moves ---------------------------------------------------------
    def own(self, e) -> str:
        """The CSS that applies to an element itself."""
        return "".join(self.rules.get(c, "") for c in (e.get("class") or "").split()) + (e.get("style") or "")

    def moves(self, e) -> bool:
        """Does it, or anything in it, move, or change on a narrow screen?"""
        if e not in self.moving:
            css = self.own(e)
            switched = not self.switched.isdisjoint((e.get("class") or "").split())
            self.moving[e] = switched or "animation" in css or "transform" in css or any([self.moves(c) for c in e])
        return self.moving[e]

    def scale(self, e) -> float:
        """How many times bigger than on paper an element draws what is in it, at the most."""
        size = 1.0
        for name, numbers in re.findall(r"(scale|matrix)\(([^)]*)\)", e.get("transform") or ""):
            v = [float(n) for n in re.findall(r"-?[\d.]+", numbers)]
            size *= max(map(abs, v)) if name == "scale" else max(hypot(*v[:2]), hypot(*v[2:4]))
        css = self.own(e)
        steps = [css] + [step for name in re.findall(r"animation(?:-name)?:\s*([\w-]+)", css)
                         for step in re.findall(r"\{([^{}]*)\}", self.keyframes.get(name, "")) if "transform" in step]
        return size * max(max([abs(float(n)) for v in re.findall(r"scale[XY]?\(([^)]*)\)", step) for n in re.findall(r"-?[\d.]+", v)], default=1.0)
                          for step in steps)

    # ----- where things are, and drawing them ---------------------------------
    def points(self, e) -> list[tuple[float, float]]:
        n = lambda key: float(e.get(key) or 0)
        kind = _kind(e)
        if kind == "path":
            points = _path_points(e.get("d"))
        elif kind in ("circle", "ellipse"):
            rx, ry = (n("r"), n("r")) if kind == "circle" else (n("rx"), n("ry"))
            points = [(n("cx") - rx, n("cy") - ry), (n("cx") + rx, n("cy") + ry), (n("cx") - rx, n("cy") + ry), (n("cx") + rx, n("cy") - ry)]
        elif kind in ("rect", "image"):
            points = [(n("x") + dx, n("y") + dy) for dx in (0, n("width")) for dy in (0, n("height"))]
        elif kind == "use":
            points = [(x + n("x"), y + n("y")) for x, y in self.points(self.defined[e.get("href")[1:]])]
        elif kind == "g":
            points = [xy for child in e for xy in self.points(child)]
        else:
            raise ValueError(f"no idea how big a <{kind}> is")
        return _placed(points, e.get("transform") or "")

    def box(self, leaf, groups, inherited: dict):
        """The box a shape and its outline stay in, as x0, y0, x1, y1 in the space around `groups`."""
        points = self.points(leaf)
        for g in reversed(groups):
            points = _placed(points, g.get("transform") or "")
        looks = [inherited, *groups, *(x.attrib for x in leaf.iter())]
        size = 1.0
        for look in looks:
            size *= max([abs(float(n)) for _, v in re.findall(r"(scale|matrix)\(([^)]*)\)", look.get("transform") or "") for n in NUMBER.findall(v)], default=1.0)
        line = max(float(look.get("stroke-width") or 1) for look in looks) * 2 * size if any(look.get("stroke") for look in looks) else 0
        xs, ys = zip(*points)
        return min(xs) - line, min(ys) - line, max(xs) + line, max(ys) + line

    def draw(self, nodes, inherited: dict, area, density: float):
        """These shapes as pixels, `density` to the unit, and the point their top left corner shows. `area` is a box."""
        x, y = floor(area[0] * density + 1e-6), floor(area[1] * density + 1e-6)
        wide, high = max(1, ceil(area[2] * density - 1e-6) - x), max(1, ceil(area[3] * density - 1e-6) - y)
        parts = "".join(ET.tostring(n, encoding="unicode") for n in nodes)
        needed = "".join(ET.tostring(d, encoding="unicode") for d in self.defs) if "url(#" in parts or 'href="#' in parts else ""
        around = " ".join(f'{k}="{v}"' for k, v in inherited.items())
        svg = (f'<svg xmlns="{NS}" width="{wide}" height="{high}" viewBox="{x / density:.6f} {y / density:.6f} {wide / density:.6f} {high / density:.6f}">'
               f"<style>{self.css}</style>{needed}<g {around}>{parts}</g></svg>")
        return Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=svg, skip_system_fonts=True))).convert("RGBA"), x / density, y / density

    def bitmap(self, art, inherited: dict, frame, scale: float):
        """Shapes as one <image>, or None if there is nothing to see. `art` lists them as (shape, groups around it)."""
        density = self.density * scale
        area = _around([self.box(leaf, groups, inherited) for leaf, groups in art])
        area = _shared(area, frame) if frame else area
        if not area:
            return None
        im, x, y = self.draw([_wrapped(leaf, groups) for leaf, groups in art], inherited, area, density)
        box = im.getbbox()
        if not box:
            return None
        x0, y0, x1, y1 = max(0, box[0] - 1), max(0, box[1] - 1), min(im.width, box[2] + 1), min(im.height, box[3] + 1)
        data = io.BytesIO()
        im.crop((x0, y0, x1, y1)).save(data, "WEBP", lossless=True, quality=80, method=4)
        return _node("image", x=f(x + x0 / density, 3), y=f(y + y0 / density, 3), width=f((x1 - x0) / density, 3),
                     height=f((y1 - y0) / density, 3), preserveAspectRatio="none",
                     href="data:image/webp;base64," + base64.b64encode(data.getvalue()).decode())

    def covers(self, one, other, inherited: dict, scale: float) -> bool:
        """Do two shapes, each as (shape, groups around it), overlap?"""
        both = _shared(self.box(*one, inherited), self.box(*other, inherited))
        if not both:
            return False
        a, b = (self.draw([_wrapped(*shape)], inherited, both, self.density * scale)[0].getchannel("A").point(lambda v: 255 if v > 60 else 0) for shape in (one, other))
        return ImageChops.multiply(a, b).getbbox() is not None

    # ----- stretches of still art ---------------------------------------------
    def shapes(self, e, groups=()):
        """The shapes in a still element, in the order they are drawn, each with the groups around it."""
        if _kind(e) == "g" and not {"opacity", "mask", "filter"} & set(e.attrib):
            for child in e:
                yield from self.shapes(child, (*groups, dict(e.attrib)))
        else:
            yield e, [g for g in groups if g]

    def worth_it(self, art) -> bool:
        """Is it more work to draw these shapes than to show a bitmap?"""
        work = 0.0
        for leaf, _ in art:
            d = leaf.get("d")
            work += (1 + len(d) / 600) * (2 if leaf.get("stroke") and leaf.get("fill") else 1) if d else 0.25
        return work >= 3

    def settled(self, still: list, inherited: dict, frame, scale: float) -> list:
        """What to draw instead of a stretch of still elements."""
        out, art, words = [], [], []

        def flush():
            image = self.bitmap(art, inherited, frame, scale) if self.worth_it(art) else None
            out.extend([image] if image is not None else [_wrapped(*shape) for shape in art])
            out.extend(_wrapped(*word) for word in words)
            art.clear()
            words.clear()

        for shape in [shape for e in still for shape in self.shapes(e)]:
            if shape[0].get("class") == "ink":
                words.append(shape)
            else:
                if any(self.covers(shape, word, inherited, scale) for word in words):
                    flush()
                art.append(shape)
        flush()
        return out

    def settle(self, box, inherited: dict, scale: float) -> None:
        """Replaces every stretch of still art in `box`, and in whatever moves inside it."""
        frame = tuple(float(n) for n in box.get("viewBox").split()) if box.get("viewBox") else None
        inherited = inherited | {k: box.get(k) for k in INHERITED if box.get(k)}
        out, still = [], []

        def flush():
            if self.worth_it([(leaf, ()) for e in still for leaf, _ in self.shapes(e) if leaf.get("class") != "ink"]):
                out.extend(self.settled(still, inherited, frame, scale))
            else:
                out.extend(still)
            still.clear()

        for e in list(box):
            twice = {e.get("id"), (e.get("href") or "")[1:]} & self.shown_twice or not self.moves(e) and any(x.get("id") in self.shown_twice for x in e.iter())
            if _kind(e) in ("title", "desc", "style", "defs"):
                out.append(e)
            elif self.moves(e) or twice or (e.get("fill") or "").startswith("url("):
                flush()
                out.append(e)
                if _kind(e) in ("g", "svg") and not twice and "transform-box" not in self.own(e):
                    self.settle(e, inherited, scale * self.scale(e))
            else:
                still.append(e)
        flush()
        box[:] = out

    def tidy(self) -> None:
        """Drops the definitions that nothing refers to any more."""
        while True:
            used = {i for e in self.root.iter() for v in e.attrib.values() for i in re.findall(r"^#(.+)$|url\(#([^)]+)\)", v) for i in i if i}
            idle = [(d, e) for d in self.defs for e in d if e.get("id") not in used]
            if not idle:
                break
            for d, e in idle:
                d.remove(e)
        for d in self.defs:
            if not len(d):
                self.root.remove(d)


def prerender(svg: str, density: float) -> str:
    """The same picture, with its still parts as bitmaps of `density` pixels to the unit."""
    picture = _Picture(svg, density)
    picture.settle(picture.root, {}, 1.0)
    picture.tidy()
    return ET.tostring(picture.root, encoding="unicode").replace(" />", "/>") + "\n"
