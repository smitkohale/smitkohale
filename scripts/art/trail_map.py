"""The toolkit as a ski-trail map at sunrise: one run per group of tools, every tool a sign
beside its run. Skiers slalom down between the signs; Grace takes the lift up and skis back.

`wide_layout` and `phone_layout` decide where everything stands and refuse (ValueError) what
doesn't fit; the drawing below them only follows the plan.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from . import paper
from .fit import fit
from .grace import grace
from .paper import height_at
from .scenery import cabin, peak, tree_d
from .svg import Doc, f, keyframes, mix, pivot, poly_d
from .typeset import display, sans

TEXT, TITLE = 24.0, 27.0
SIGN_H, GATE_H = 38.0, 48.0
PAD = 17.0                 # beside the words on a sign
GAP = 27.0                 # between a run and its signs
EDGE = 14.0                # nothing stands closer than this to the picture's sides

BUCKET_GAP, BUCKET_SECONDS = 178.0, 4.0     # the lift: how far apart its buckets are, and how long one takes to move up one place
RIDE = 4 * BUCKET_SECONDS                   # Grace's way up ...
TRIP = 7 * BUCKET_SECONDS                   # ... and the whole round trip


# ----- the plan ----------------------------------------------------------------------------------


@dataclass(frozen=True)
class Sign:
    run: int
    text: str
    x: float               # left
    y: float               # top
    w: float
    h: float
    side: int = 0          # +1 right of its run, -1 left of it, 0 across it


@dataclass
class Layout:
    w: float
    h: float
    signs: list[Sign] = field(default_factory=list)
    gates: list[Sign] = field(default_factory=list)             # the name of each run, over its start
    runs: list[list[tuple[float, float]]] = field(default_factory=list)


def _sign_w(text: str) -> float:
    return sans(700).width(text, TEXT) + 2 * PAD


def _gate_w(text: str) -> float:
    return display().width(text, TITLE) + 74


def _beside(run: int, tool: str, x: float, y: float, side: int, room: float) -> Sign:
    w = _sign_w(tool)
    fit("Toolkit", f'the sign "{tool}"', w, room)
    return Sign(run, tool, x + GAP if side > 0 else x - GAP - w, y, w, SIGN_H, side)


def _slalom(x: float, signs: list[Sign]) -> list[tuple[float, float]]:
    """The run's way past its signs, swinging away from each."""
    out = []
    for s, after in zip(signs, signs[1:] + [None]):
        out.append((x - 12 * s.side, s.y + s.h / 2))
        if after and after.side == s.side:
            out.append((x + 10 * s.side, (s.y + after.y + s.h) / 2))
    return out


# each run: its x, the top of its first sign, from sign to sign, the sides they stand on, the
# room for a sign (left, right), its gate (left, right or middle, and where), the way in, the way out
_WIDE = (
    (221, 276, 54, (-1, 1), (180, 170), ("left", 14), [(606, 180), (520, 188), (390, 181), (280, 190), (225, 224)],
     [(223, 746), (272, 768), (400, 776), (540, 772), (622, 780)]),
    (574, 276, 108, (-1,), (196, 0), ("right", 610), [(626, 184), (600, 200), (576, 226)], [(576, 736), (606, 778)]),
    (716, 330, 108, (1,), (0, 285), ("left", 676), [(654, 184), (694, 202), (716, 232), (712, 282)], [(712, 640), (700, 718), (672, 778)]),
    (1090, 276, 54, (-1, 1), (215, 149), ("middle", 1090), [(674, 180), (760, 188), (900, 181), (1026, 190), (1086, 224)],
     [(1088, 746), (1038, 768), (890, 776), (740, 772), (658, 780)]),
)


def wide_layout(groups) -> Layout:
    """The map for a desktop screen: four runs side by side."""
    plan = Layout(1280.0, 836.0)
    if len(groups) != len(_WIDE):
        raise ValueError(f"Toolkit: the trail map has {len(_WIDE)} runs, but there are {len(groups)} groups")
    for g, ((name, tools), (x, y0, step, sides, room, (hold, at), way_in, way_out)) in enumerate(zip(groups, _WIDE)):
        fit(f"Toolkit, {name}", "the row of signs", y0 + step * (len(tools) - 1) + SIGN_H, 750)
        signs = []
        for k, tool in enumerate(tools):
            side = sides[k % len(sides)]
            signs.append(_beside(g, tool, x, y0 + step * k, side, room[side > 0]))
        w = _gate_w(name)
        plan.gates.append(Sign(g, name, {"left": at, "right": at - w, "middle": at - w / 2}[hold], 210, w, GATE_H))
        plan.signs += signs
        plan.runs.append(paper.curve(way_in + _slalom(x, signs) + way_out, per=6))
    return plan


def phone_layout(groups) -> Layout:
    """The map for a phone: one long way down, changing its name at each gate, signs in pairs."""
    w, x, y = 640.0, 320.0, 250.0
    plan = Layout(w, 0.0)
    swing = 1
    start = (x, 196.0)
    for g, (name, tools) in enumerate(groups):
        gate = _gate_w(name)
        plan.gates.append(Sign(g, name, x - gate / 2, y, gate, GATE_H))
        path = [start, (x, y + GATE_H / 2)]
        y += GATE_H + 24
        for k in range(0, len(tools), 2):
            row = tools[k:k + 2]
            if len(row) == 1:                      # an odd one out stands on whichever side the run leaves free
                row, places = row, (-swing,)
            else:
                places = (-1, 1)
            for tool, side in zip(row, places):
                plan.signs.append(_beside(g, tool, x, y, side, x - GAP - EDGE))
            path.append((x + 13 * swing, y + SIGN_H / 2))
            swing = -swing
            y += SIGN_H + 18
        y += 26
        start = (x, y + GATE_H / 2)
        plan.runs.append(paper.curve(path + ([start] if g + 1 < len(groups) else [(x + 4, y - 6), (x + 44, y + 40), (x + 118, y + 72)]), per=6))
    plan.h = y + 150
    return plan


# ----- the pieces --------------------------------------------------------------------------------


def _signs(d: Doc, T: dict, signs: list[Sign], rng: random.Random) -> str:
    """Signs, joined by colour: their legs, shadows, boards, and a little snow on top."""
    legs, outlines, snow, shade, words = [], [], [], [], []
    boards: dict[int, list[str]] = {}
    lips: dict[int, list[str]] = {}
    j = lambda: rng.uniform(-1.3, 1.3)
    for s in signs:
        x0, x1, y0, y1 = s.x, s.x + s.w, s.y, s.y + s.h
        nose = 9 if s.side else 0           # the end next to the run points at it
        left = [(x0, y1 + j()), (x0 - nose, (y0 + y1) / 2), (x0, y0 + j())] if s.side > 0 else [(x0 + j(), y1), (x0 + j(), y0)]
        right = [(x1, y0 + j()), (x1 + nose, (y0 + y1) / 2), (x1, y1 + j())] if s.side < 0 else [(x1 + j(), y0), (x1 + j(), y1)]
        shape = poly_d(left + right)
        outlines.append(shape)
        boards.setdefault(s.run, []).append(shape)
        lips.setdefault(s.run, []).append(poly_d([(x0 + 1, y1 - 3.6), (x1 - 1, y1 - 3.6), (x1, y1 + 0.6), (x0, y1 + 0.6)]))
        reach = 13 if s.side else 20
        legs.append(f"M{f(x0 + s.w * 0.17)} {f(y1 - 2)}v{f(reach + 2)}M{f(x1 - s.w * 0.17)} {f(y1 - 2)}v{f(reach + 2)}")
        a, b = x0 + s.w * rng.uniform(-0.01, 0.05), x1 - s.w * rng.uniform(-0.01, 0.16)
        n = max(3, round((b - a) / 26))
        crest = [(a + (b - a) * k / n, y0 - (0 if k in (0, n) else rng.uniform(3.6, 7.5))) for k in range(n + 1)]
        under = [(a + (b - a) * k / n, y0 + (1.5 if k in (0, n) else rng.uniform(2.2, 6.4))) for k in range(n, -1, -1)]
        lump = poly_d(paper.curve(crest, per=4) + paper.curve(under, per=4))
        snow.append(lump)
        if s.side:
            words.append(sans(700).text(d, s.text, x0 + PAD, y0 + s.h / 2 + 9, TEXT, "#ffffff"))
        else:
            words.append(f'<circle cx="{f(x0 + 27)}" cy="{f(y0 + s.h / 2 + 1)}" r="13.5" fill="#ffffff"/>'
                         + sans(700).text(d, str(s.run + 1), x0 + 27, y0 + s.h / 2 + 7.8, 19, T["runs"][s.run], anchor="middle")
                         + display().text(d, s.text, x0 + 50, y0 + s.h / 2 + 10, TITLE, "#ffffff"))
    out = [f'<path d="{"".join(legs)}" stroke="{T["wood_deep"]}" stroke-width="4.4" stroke-linecap="round"/>', paper.cast("".join(outlines), 1)]
    for run, shapes in boards.items():
        c = T["runs"][run]
        out.append(f'<path d="{"".join(shapes)}" fill="{c}"/><path d="{"".join(lips[run])}" fill="{mix(c, paper.INK, 0.34)}"/>')
    white = "".join(snow)
    out.append(f'<path d="{white}" transform="translate(0 1.8)" fill="{T["slope"][0]}"/><path d="{white}" fill="{T["snow"]}"/>')
    return "".join(out) + "".join(words)


def _pistes(T: dict, plan: Layout) -> str:
    """The groomed runs, a little sunk into the snow, each marked down the middle with diamonds
    in its colour. (Dashes with round ends would be less code, but they take six times as long to draw.)"""
    every = "".join("M" + "L".join(f"{f(x, 1)} {f(y, 1)}" for x, y in run) for run in plan.runs)
    style = 'stroke-linejoin="round" stroke-linecap="round"'
    marks = []
    for g, run in enumerate(plan.runs):
        long = sum(math.dist(a, b) for a, b in zip(run, run[1:]))
        d = "".join(f"M{f(x, 1)} {f(y - 3.6, 1)}l3.2 3.6-3.2 3.6-3.2-3.6z" for x, y in evenly(run, round(long / 19))[1:-1])
        marks.append(f'<path d="{d}" fill="{mix(T["snow"], T["runs"][g], 0.55)}"/>')
    return (f'<path d="{every}" transform="translate(0 -1.6)" stroke="{mix(T["slope"][0], T["dawn"][1], 0.3)}" stroke-width="33" {style}/>'
            f'<path d="{every}" stroke="{T["snow"]}" stroke-width="30" {style}/>' + "".join(marks))


def _woods(T: dict, plan: Layout, rng: random.Random, n: int, y0: float, y1: float, keep=()) -> str:
    """Spruces wherever there is room between the runs and the signs, nearer ones bigger."""
    boxes = [(s.x - 20, s.y - 12, s.x + s.w + 20, s.y + s.h + 16) for s in plan.signs + plan.gates] + list(keep)
    track = [p for run in plan.runs for p in run]
    spots: list[tuple[float, float, float]] = []
    for _ in range(n * 60):
        if len(spots) == n:
            break
        x, base = rng.uniform(10, plan.w - 10), rng.uniform(y0, y1)
        h = 30 + 30 * (base - y0) / (y1 - y0) + rng.uniform(-6, 8)
        w = h * 0.32
        if any(a < x + w and x - w < c and b < base and base - h < e for a, b, c, e in boxes):
            continue
        if min((x - px) ** 2 + (base - 6 - py) ** 2 for px, py in track) < (25 + w) ** 2 or \
                min((x - px) ** 2 + (base - h - py) ** 2 for px, py in track) < 26 ** 2:
            continue
        if any((x - px) ** 2 + ((base - py) * 1.6) ** 2 < 25 ** 2 for px, py, _ in spots):
            continue
        spots.append((x, base, h))
    spots.sort(key=lambda s: s[1])
    trees, lit, tips = [], [], []
    for x, base, h in spots:
        w = h * 0.3
        trees.append(tree_d(x, base, h))
        lit.append(poly_d([(x, base - h), (x + w * 0.42, base - h * 0.62), (x + w * 0.24, base - h * 0.62), (x + w * 0.74, base - h * 0.32),
                           (x + w * 0.42, base - h * 0.32), (x + w, base), (x + w * 0.1, base)]))
        for top, wide, deep in ((1.0, 0.36, 0.2), (0.62, 0.52, 0.17), (0.33, 0.62, 0.15)):
            y = base - h * top
            tips.append(poly_d([(x, y - 1), (x + w * wide, y + h * deep), (x + w * wide * 0.45, y + h * deep * 0.78), (x, y + h * deep * 1.1),
                                (x - w * wide * 0.5, y + h * deep * 0.8), (x - w * wide, y + h * deep)]))
    shape = "".join(trees)
    return (f'<path d="{shape}" transform="translate(3 2)" fill="{paper.INK}" fill-opacity=".16"/><path d="{shape}" fill="{T["pine"]}"/>'
            f'<path d="{"".join(lit)}" fill="{T["pine_light"]}"/><path d="{"".join(tips)}" fill="{T["snow"]}"/>')


def evenly(points, n: int) -> list[tuple[float, float]]:
    """n + 1 points the same distance apart along a line."""
    steps = [math.dist(a, b) for a, b in zip(points, points[1:])]
    whole, out, i, done = sum(steps), [points[0]], 0, 0.0
    for k in range(1, n):
        want = whole * k / n
        while done + steps[i] < want:
            done += steps[i]
            i += 1
        t = (want - done) / steps[i]
        (ax, ay), (bx, by) = points[i], points[i + 1]
        out.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    return out + [points[-1]]


def _leaning(points, n: int, size: float) -> list[str]:
    """A transform for each step of the way down, for someone who faces us: leaning into the turns."""
    way = evenly(points, n)
    out = []
    for k, (x, y) in enumerate(way):
        (ax, ay), (bx, by) = way[max(0, k - 1)], way[min(n, k + 1)]
        lean = 13 * (bx - ax) / max(1e-6, math.hypot(bx - ax, by - ay))
        out.append(f"transform:translate({f(x, 1)}px,{f(y, 1)}px) rotate({f(lean, 1)}deg) scale({f(size, 4)})")
    return out


def _downhill(points, n: int, size: float = 1.0) -> list[str]:
    """A transform for each step of the way down, for someone seen from the side: facing where it goes."""
    way = evenly(points, n)
    out, face = [], 1
    for k, (x, y) in enumerate(way):
        ahead = way[min(n, k + 1)][0] - way[max(0, k - 1)][0]
        if abs(ahead) > 1.5:
            face = 1 if ahead > 0 else -1
        out.append(f"transform:translate({f(x, 1)}px,{f(y, 1)}px) scale({f(face * size, 3)},{f(size, 3)})")
    return out


def _skier(T: dict, coat: str, hat: str, scarf: str) -> str:
    """A small skier heading right, skis on (0, 0)."""
    return (f'<path d="M-19 1.5H15Q21 1.5 23 -3" stroke="{T["ink"]}" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M-2 0L3 -9L-3 -16" stroke="{T["ink"]}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-2 -16L6 -28" stroke="{coat}" stroke-width="11.5" stroke-linecap="round"/>'
            f'<path d="M4 -26L15 -20" stroke="{mix(coat, paper.INK, 0.25)}" stroke-width="4.6" stroke-linecap="round"/>'
            f'<path d="M15 -21L-6 -1" stroke="{T["ink"]}" stroke-width="1.7" stroke-linecap="round"/>'
            f'<path d="M7 -32Q-4 -36 -14 -30L-13 -26Q-4 -31 7 -28Z" fill="{scarf}"/>'
            f'<circle cx="10" cy="-38" r="6.4" fill="#f0c9a6"/><path d="M3.6 -38.6A6.8 6.8 0 0 1 16.4 -40.4L17 -38.4L3.4 -36Z" fill="{hat}"/>'
            f'<circle cx="8.4" cy="-46" r="2.9" fill="{T["snow"]}"/>')


def _skiers(d: Doc, T: dict, plan: Layout, riders) -> str:
    """Skiers on their runs, over and over. With motion off each stands somewhere on the way."""
    out = []
    for i, (run, seconds, early, coat, hat, scarf, rest) in enumerate(riders):
        n = max(26, round(len(plan.runs[run]) / 3))
        way = _downhill(plan.runs[run], n)
        gone = way[-1].split(" scale")[0] + " scale(0)"
        d.style(f".ski{i}{{{way[round(rest * n)]};animation:ski{i} {f(seconds)}s linear {f(-early)}s infinite}}"
                + keyframes(f"ski{i}", 1, [(0.93 * k / n, css) for k, css in enumerate(way)] + [(0.96, gone), (1, gone)]))
        out.append(f'<g class="ski{i}">{_skier(T, coat, hat, scarf)}</g>')
    return "".join(out)


def _bucket(color: str, T: dict) -> str:
    """The front of a lift bucket hanging from (0, 0): riders stand behind it."""
    side = [(-27, 72), (27, 72), (22, 102), (-22, 102)]
    return (f'<path d="{poly_d(side)}" fill="{color}"/><path d="{poly_d([(4, 72), (27, 72), (22, 102), (4, 102)])}" fill="{paper.INK}" fill-opacity=".16"/>'
            f'<path d="{poly_d([(-29, 69), (29, 69), (28, 76), (-28, 76)])}" fill="{T["snow"]}"/>')


HOOP = "M0 0V12M-25 72V34Q-25 12 0 12Q25 12 25 34V72"


def _buckets(d: Doc, T: dict, a, b, colors) -> tuple[str, str]:
    """One bucket of each colour on the cable from a to b, evenly spread, each starting over when
    it arrives: (hoops, fronts), so that a rider can be drawn in between."""
    key = d.uid("lift")
    d.style(f"@keyframes {key}{{from{{transform:translate({f(a[0])}px,{f(a[1])}px)}}to{{transform:translate({f(b[0])}px,{f(b[1])}px)}}}}")
    n = len(colors)
    hoops, fronts = [], []
    for k, c in enumerate(colors):
        t = k / n
        style = (f'transform:translate({f(a[0] + (b[0] - a[0]) * t)}px,{f(a[1] + (b[1] - a[1]) * t)}px);'
                 f'animation:{key} {f(n * BUCKET_SECONDS)}s linear {f(-k * BUCKET_SECONDS)}s infinite')
        hoops.append(f'<path d="{HOOP}" stroke="{T["ink"]}" stroke-width="3.2" stroke-linejoin="round" style="{style}"/>')
        fronts.append(f'<g style="{style}">{_bucket(c, T)}</g>')
    return "".join(hoops), "".join(fronts)


def _pylon(T: dict, x: float, top: float, base: float) -> str:
    return (f'<path d="M{f(x)} {f(top)}V{f(base)}M{f(x - 17)} {f(top)}H{f(x + 17)}" stroke="{T["ink"]}" stroke-width="6" stroke-linecap="round"/>'
            f'<path d="M{f(x - 19)} {f(top - 4)}q19 -8 38 0z" fill="{T["snow"]}"/>')


def _station(d: Doc, T: dict, x: float, base: float) -> str:
    """The summit station: a steep-roofed house the lift runs through."""
    wall, top = T["wood"], base - 78
    body = poly_d([(x - 58, base), (x - 58, top), (x + 58, top), (x + 58, base)])
    roof = [(x - 82, top + 8), (x, top - 62), (x + 82, top + 8)]
    d.once("flutter", ".flutter{animation:flutter 1.7s ease-in-out infinite}@keyframes flutter{0%,100%{transform:skewY(-5deg)}50%{transform:skewY(6deg)}}")
    pole = top - 62
    return (f'<path d="M{f(x)} {f(pole + 6)}V{f(pole - 34)}" stroke="{T["ink"]}" stroke-width="3.6" stroke-linecap="round"/>'
            + pivot(x, pole - 26, "flutter", f'<path d="M{f(x + 1)} {f(pole - 34)}L{f(x + 37)} {f(pole - 25)}L{f(x + 1)} {f(pole - 15)}Z" fill="{T["amber"]}"/>')
            + paper.cast(poly_d([(x - 58, base), (x - 58, top + 8), *roof, (x + 58, top + 8), (x + 58, base)]), 2)
            + f'<path d="{body}{poly_d([(x - 58, top + 2), (x, top - 48), (x + 58, top + 2)])}" fill="{wall}"/>'
            + f'<path d="{"".join(f"M{f(x - 58 + 14.5 * k)} {f(top - 4)}V{f(base)}" for k in range(1, 8))}" stroke="{T["wood_deep"]}" stroke-width="2"/>'
            + f'<path d="{poly_d([(x - 40, base), (x - 40, top + 16), (x + 40, top + 16), (x + 40, base)])}" fill="{T["sky"][0]}"/>'
            + f'<path d="{poly_d([(x - 40, top + 16), (x + 40, top + 16), (x + 40, top + 22), (x - 40, top + 22)])}" fill="{T["amber"]}" fill-opacity=".85"/>'
            + f'<circle cx="{f(x)}" cy="{f(top - 16)}" r="11" fill="{T["amber"]}"/><path d="M{f(x)} {f(top - 27)}v22M{f(x - 11)} {f(top - 16)}h22" stroke="{T["wood_deep"]}" stroke-width="2.4"/>'
            + f'<path d="{poly_d([(x - 86, top + 10), (x - 80, top - 2), (x - 5, top - 70), (x + 6, top - 70), (x + 80, top - 2), (x + 86, top + 10), (x + 70, top + 7), (x + 46, top - 8), (x + 22, top - 32), (x, top - 48), (x - 26, top - 30), (x - 44, top - 9), (x - 68, top + 7)])}" fill="{T["snow"]}"/>')


def _backdrop(d: Doc, T: dict, w: float, h: float, rng: random.Random, summit: tuple[float, float], fields) -> str:
    """Sunrise behind the mountains, and the snowfields the runs lie on. Each sheet ends a little
    below the edge of the next: paper nobody sees would still have to be painted on every frame."""
    out = [f'<path class="back" d="M0 110L0 24C0 10.7 10.7 0 24 0L{f(w - 24)} 0C{f(w - 10.7)} 0 {f(w)} 10.7 {f(w)} 24L{f(w)} 110Z" fill="{T["dawn"][0]}"/>']
    clouds = (40, 82, 124, 164)
    for y, below, c in zip(clouds, clouds[1:] + (250,), T["dawn"][1:]):
        n = round(w / 105)
        crest = [(-20 + (w + 40) * k / n, y + rng.uniform(-19, 19)) for k in range(n + 1)]
        out.append(paper.layer(paper.ridge(crest, rng, 13, 1.0), w, below + 26, c, depth=1, lip=0.16))
    d.once("sunrise", ".sunrise{animation:sunrise 24s ease-in-out infinite alternate}@keyframes sunrise{from{transform:translateY(16px)}to{transform:translateY(-10px)}}")
    sx = w * 0.235
    out.append(f'<g class="sunrise"><path d="{paper.circle_d(sx, 142, 62)}" fill="{T["sun"]}" fill-opacity=".22"/><path d="{paper.circle_d(sx, 142, 43)}" fill="{T["sun"]}"/></g>')
    x, y = summit
    for px, py, left, right, base, snow in ((w * 0.04, 128, 150, 130, 300, 0.55), (w * 0.965, 118, 140, 150, 300, 0.55), (w * 0.16, 168, 100, 120, 300, 0.5),
                                            (w * 0.85, 156, 130, 110, 300, 0.5), (w * 0.33, 150, 130, 150, 300, 0.5), (w * 0.69, 146, 150, 140, 300, 0.5), (x + 14, y, 250, 260, 320, 0.7)):
        out.append(peak(T, T["peaks_dawn"], px, py, left, right, base, rng, snow=snow))
    for i, points in enumerate(fields):
        below = max(py for _, py in fields[i + 1]) + 8 if i + 1 < len(fields) else h - 28
        out.append(paper.layer(paper.ridge(points, rng, 13, 1.1), w, below, T["slope"][min(i, 2)], depth=2, lip=0.55))
    return "".join(out)


def _front(d: Doc, T: dict, points, w: float, h: float, rng: random.Random) -> str:
    return paper.layer(paper.ridge(points, rng, 12, 1.2), w, h, T["snow_cool"], depth=3, lip=0.8, corner=24)


# ----- the two maps ------------------------------------------------------------------------------


STORY = ("A ski-trail map at sunrise: {runs}. Skiers slalom past the signs while Grace rides the lift to the summit and skis back down.")


def _title(groups) -> str:
    return "Toolkit. " + " ".join(f"{name}: {', '.join(tools)}." for name, tools in groups)


def trail_map(T: dict, groups) -> str:
    """For a desktop screen: four runs down one mountain."""
    plan = wide_layout(groups)
    w, h = plan.w, plan.h
    d = Doc(w, h, _title(groups), STORY.format(runs="one run for each group of tools"), seed=23)
    rng = d.rng
    girl = grace(d, T, hat="beanie", arm=None, cubes=False)         # first, so that her story below wins over her everyday moves
    summit = (640.0, 176.0)
    fields = ([(-20, 262), (170, 214), (400, 184), (640, 168), (880, 184), (1110, 212), (1300, 260)],
              [(-20, 446), (200, 418), (430, 436), (650, 408), (870, 434), (1090, 416), (1300, 448)],
              [(-20, 626), (210, 604), (420, 622), (640, 596), (860, 620), (1100, 602), (1300, 628)])
    d.add(_backdrop(d, T, w, h, rng, (640, 26), fields))

    # the lift: up from the left to the summit, on to the right
    a, s, b = (640 - 4 * BUCKET_GAP, 96.0), (640.0, 66.0), (640 + 4 * BUCKET_GAP, 92.0)
    colors = [T["runs"][k] for k in (3, 0, 1, 2)]
    left, right = _buckets(d, T, a, s, colors), _buckets(d, T, s, b, colors)
    cable = f'<path d="M{f(a[0])} {f(a[1])}L{f(s[0])} {f(s[1])}L{f(b[0])} {f(b[1])}" stroke="{T["ink"]}" stroke-width="3.4"/>'
    at = lambda t: a[1] + (s[1] - a[1]) * t
    pylons = _pylon(T, 334, at((334 - a[0]) / (s[0] - a[0])), 184) + _pylon(T, 946, s[1] + (b[1] - s[1]) * (946 - 640) / (b[0] - 640), 184)

    # Grace: up in a bucket, then down the third run
    up, down, floor = 0.076, 0.066, 84
    here = lambda x, y, size: f"transform:translate({f(x, 1)}px,{f(y, 1)}px) rotate(0deg) scale({f(size, 4)})"
    n = 34
    track = [(652, 168)] + plan.runs[2]
    way = _leaning(track, n, down)
    t0, t1 = RIDE + 1.0, TRIP - 1.0
    trip = ([(0, here(a[0], a[1] + floor, up)), (RIDE, here(s[0], s[1] + floor, up)), (RIDE + 0.01, here(652, 168, 0)), (t0 - 0.4, here(652, 168, 0))]
            + [(t0 + (t1 - t0) * k / n, css) for k, css in enumerate(way)] + [(TRIP - 0.6, here(*track[-1], 0)), (TRIP, here(*track[-1], 0))])
    rest = 0.5            # where the third bucket hangs
    d.style(f".rider{{{here(a[0] + (s[0] - a[0]) * rest, a[1] + (s[1] - a[1]) * rest + floor, up)};animation:rider {f(TRIP)}s linear infinite}}" + keyframes("rider", TRIP, trip))
    planks = f'<path d="M560 968H790Q826 968 838 930M610 990H850Q886 990 898 952" stroke="{T["runs"][3]}" stroke-width="22" stroke-linecap="round"/>'
    rider = f'<g class="rider"><g transform="translate(-690 -960)">{planks}{girl}</g></g>'

    lodge = [(560, 706, 720, 830)]
    skiers = ((0, 17, 5.0, T["mustard"], T["runs"][1], T["teal"], 0.5), (3, 18, 13.0, T["teal"], T["mustard"], T["aurora"][2], 0.62),
              (1, 12, 7.5, T["aurora"][2], T["teal"], T["mustard"], 0.45), (0, 17, 13.5, T["runs"][3], T["teal_deep"], T["snow"], 0.8),
              (3, 18, 4.0, T["snow_cool"], T["runs"][1], T["mustard"], 0.3))
    d.add(pylons, cable, left[0], right[0], _pistes(T, plan),
          _woods(T, plan, rng, 74, 268, 760, keep=[(560, 60, 730, 214), (560, 706, 720, 830)]),
          paper.snowfall(d, (0, 0, w, h - 10), 46, T["snow"], size=(1.3, 2.8), speed=30),       # behind the words
          _signs(d, T, plan.signs, rng), _skiers(d, T, plan, skiers), rider, left[1], right[1], _station(d, T, 640, 174),
          _signs(d, T, plan.gates, rng),
          _front(d, T, [(-20, 792), (180, 800), (420, 793), (640, 802), (860, 794), (1100, 801), (1300, 792)], w, h, rng),
          cabin(d, T, 640, 816, 124), paper.grain(d, w, h, 0.18, 24))
    return d.render()


def trail_map_phone(T: dict, groups) -> str:
    """For a phone: one long way down past all the gates."""
    plan = phone_layout(groups)
    w, h = plan.w, plan.h
    d = Doc(w, h, _title(groups), STORY.format(runs="one long way down past a gate for each group of tools"), seed=29)
    rng = d.rng
    girl = grace(d, T, hat="beanie", arm=None, cubes=False)
    fields = [[(-20, y + 34), (w * 0.3, y + 6), (w * 0.55, y), (w * 0.8, y + 8), (w + 20, y + 36)] for y in (186, 186 + (h - 330) * 0.36, 186 + (h - 330) * 0.7)]
    d.add(_backdrop(d, T, w, h, rng, (320, 26), fields))
    whole = [p for run in plan.runs for p in run]
    n = 60
    way = _leaning(whole, n, 0.08)
    gone = way[-1].split(" scale")[0] + " scale(0)"
    d.style(f".rider{{{way[2]};animation:rider {f(TRIP)}s linear infinite}}"
            + keyframes("rider", 1, [(0.95 * k / n, css) for k, css in enumerate(way)] + [(0.97, gone), (1, gone)]))
    planks = f'<path d="M560 968H790Q826 968 838 930M610 990H850Q886 990 898 952" stroke="{T["runs"][3]}" stroke-width="22" stroke-linecap="round"/>'
    skiers = ((0, 11, 3.0, T["mustard"], T["runs"][1], T["teal"], 0.5), (1, 9, 5.0, T["aurora"][2], T["teal"], T["mustard"], 0.4),
              (3, 12, 8.0, T["teal"], T["mustard"], T["aurora"][2], 0.55))
    d.add(_pistes(T, plan), _woods(T, plan, rng, 60, 270, h - 76, keep=[(200, 60, 440, 226)]),
          paper.snowfall(d, (0, 0, w, h - 10), 40, T["snow"], size=(1.5, 3.0), speed=34),
          _signs(d, T, plan.signs, rng), _skiers(d, T, plan, skiers), f'<g class="rider"><g transform="translate(-690 -960)">{planks}{girl}</g></g>',
          _signs(d, T, plan.gates, rng), _station(d, T, 320, 190),
          _front(d, T, [(-20, h - 52), (160, h - 42), (330, h - 50), (500, h - 40), (w + 20, h - 52)], w, h, rng),
          cabin(d, T, 440, h - 28, 116), paper.grain(d, w, h, 0.18, 24))
    return d.render()
