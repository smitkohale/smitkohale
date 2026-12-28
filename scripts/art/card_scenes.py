"""The small scenes on the project cards. Each shows, in paper, what its project does.

Every scene is a loop: something is found out, stays on show for a while, and starts over. With
animation off it rests on what was found. The project cards show about the top 300 units of a
640-wide scene, the wide card about the left 540 of a 424-high one; snow covers the rest.
"""
from __future__ import annotations

import math
import random
import re
from dataclasses import dataclass

from . import paper
from .grace import grace
from .paper import height_at
from .scenery import stars
from .svg import Doc, f, keyframes, mix, pivot, poly_d
from .typeset import display_text, sans

W, FLOOR = 640.0, 314.0     # project scenes are drawn down to FLOOR, a little below the snow's edge


def _sky(d: Doc, T: dict, rng: random.Random, w: float = W, h: float = FLOOR, horizon: float = 210.0) -> str:
    """Three sheets of night sky, wavy like the banner's."""
    lift = lambda y: [(-20, y + rng.uniform(-8, 8)), (w * 0.3, y + rng.uniform(-16, 16)), (w * 0.62, y + rng.uniform(-16, 16)), (w + 20, y + rng.uniform(-8, 8))]
    return "".join(paper.layer(paper.ridge(lift(horizon * t), rng, step=16, jitter=0.9), w, h, c, depth=1, lip=0.08)
                   for t, c in ((0.36, T["sky"][1]), (0.72, T["sky"][2]), (1.08, T["sky"][3])))


def _pop(name: str, loop: float, at: float, until: float, extra: str = "") -> str:
    """CSS for something that pops up at `at` and goes again at `until`, every `loop` seconds.
    Without animation it simply shows."""
    scale = lambda s: f"transform:scale({s})"
    frames = [(0, scale(0)), (at, scale(0)), (at + 0.16, scale(1.18)), (at + 0.3, scale(1)), (until, scale(1)), (until + 0.2, scale(0)), (loop, scale(0))]
    return f".{name}{{animation:{name} {f(loop)}s ease-out infinite;{extra}}}" + keyframes(name, loop, frames)


def _show(name: str, loop: float, at: float, until: float, prop: str = "opacity", on: float = 1.0, fade: float = 0.3) -> str:
    """CSS for a single shape that fades in at `at` and out at `until`, every `loop` seconds."""
    p = lambda v: f"{prop}:{f(v, 3)}"
    return (f".{name}{{animation:{name} {f(loop)}s linear infinite}}"
            + keyframes(name, loop, [(0, p(0)), (at, p(0)), (at + fade, p(on)), (until, p(on)), (until + fade, p(0)), (loop, p(0))]))


# ----- APGuard: a lighthouse checks paper boats folded from bills ----------------------------------


@dataclass(frozen=True)
class Bill:
    number: str
    x: float
    y: float          # the waterline
    size: float
    bad: bool = False


LAMP = (556.0, 62.0)
BILLS = (Bill("1039", 76, 234, 0.94), Bill("2041", 196, 260, 1.06), Bill("3307", 318, 235, 0.96), Bill("2041", 434, 263, 1.1, bad=True))
AP_LOOP = 12.0
SWEEP = ((0.8, 10.0), (6.4, 62.0))      # (second, how far the beam points below level)


def _beam_angle(b: Bill) -> float:
    return math.degrees(math.atan2(b.y - 24 - LAMP[1], LAMP[0] - b.x))


def seen_at(b: Bill) -> float:
    """The second at which the lighthouse beam reaches this boat."""
    (t0, a0), (t1, a1) = SWEEP
    return t0 + (_beam_angle(b) - a0) / (a1 - a0) * (t1 - t0)


def _boat(d: Doc, T: dict, b: Bill) -> str:
    """A paper boat folded from a bill: printed lines on the sail, the bill's number on the hull."""
    sheet, shade, inside = "#f6efe1", "#dccfb9", "#c3b59d"
    hull = [(-56, -27), (-25, -14), (0, -10), (25, -14), (56, -27), (35, 14), (-35, 14)]
    sail = [(0, -58), (30, -11), (0, -8), (-30, -11)]
    rows = "".join(f"M{f(-3 - 4.6 * k)} {f(-42 + 8 * k)}h{f(3 + 4.2 * k)}" for k in range(4))
    return (paper.cast(poly_d([(0, -58), (30, -17), (56, -27), (35, 14), (-35, 14), (-56, -27), (-30, -17)]), 1)
            + f'<path d="{poly_d([(-56, -27), (56, -27), (40, 0), (-40, 0)])}" fill="{inside}"/>'
            + f'<path d="{poly_d(sail)}" fill="{sheet}"/><path d="{poly_d([(0, -58), (30, -11), (0, -8)])}" fill="{shade}"/>'
            + f'<path d="{rows}" stroke="{T["muted"]}" stroke-width="2.2"/>'
            + f'<path d="{poly_d(hull)}" fill="{sheet}"/><path d="{poly_d([(0, -10), (25, -14), (56, -27), (35, 14), (0, 14)])}" fill="{shade}" fill-opacity=".45"/>'
            + sans(700).text(d, b.number, 0, 4.5, 18.5, T["ink"], anchor="middle", tracking=0.04))


def tick(T: dict, x: float, y: float, r: float = 16.0) -> str:
    """A teal paper disc with a tick: checked and fine."""
    c = paper.circle_d(x, y, r)
    return (paper.cast(c, 1, strength=0.8) + f'<path d="{c}" fill="{T["teal"]}"/>'
            f'<path d="M{f(x - r * 0.42)} {f(y + r * 0.04)}l{f(r * 0.3)} {f(r * 0.32)}l{f(r * 0.56)} {f(-r * 0.66)}" stroke="#ffffff" '
            f'stroke-width="{f(r * 0.24)}" stroke-linecap="round" stroke-linejoin="round"/>')


def red_tag(d: Doc, T: dict, text: str, x: float, y: float, size: float = 18.0) -> str:
    """A red paper label centred on (x, y): something is wrong here."""
    w, h = sans(700).width(text, size, 0.08) + 26, size * 1.8
    shape = poly_d([(x - w / 2, y - h / 2 + 1), (x + w / 2, y - h / 2 - 1), (x + w / 2 - 1, y + h / 2), (x + 8, y + h / 2), (x, y + h / 2 + 9), (x - 8, y + h / 2), (x - w / 2 + 1, y + h / 2)])
    return (paper.cast(shape, 1) + f'<path d="{shape}" fill="{T["red"]}"/>'
            + sans(700).text(d, text, x, y + size * 0.36, size, "#ffffff", anchor="middle", tracking=0.08))


def _swell(d: Doc, T: dict, y: float, high: float, period: float, color: str, seconds: float, rng: random.Random, start: float = 0.0) -> str:
    """A sheet of sea with a repeating wavy edge that slides sideways without end."""
    one = [(period * k / 8, y - high * (0.5 + 0.5 * math.cos(2 * math.pi * k / 8)) ** 1.6 + rng.uniform(-0.8, 0.8)) for k in range(8)]
    n = math.ceil(W / period) + 2
    edge = paper.curve([(px + period * i - period, py) for i in range(n) for px, py in one] + [(period * (n - 1), one[0][1])], per=3)
    key = f"swell{round(period)}"
    d.once(key, f"@keyframes {key}{{to{{transform:translateX({f(-period)}px)}}}}")
    shifted = [(x + period, py) for x, py in edge]
    return f'<g style="animation:{key} {f(seconds)}s linear {f(-start)}s infinite">{paper.layer(shifted, W, FLOOR, color, depth=1, lip=0.3)}</g>'


def lighthouse(d: Doc, T: dict) -> str:
    rng = d.rng
    lx, ly = LAMP
    d.once("bob", "@keyframes bob{0%,100%{transform:translateY(-2.5px) rotate(-2.6deg)}50%{transform:translateY(3px) rotate(2.8deg)}}")
    turn = lambda a: f"transform:rotate({f(-a, 1)}deg)"
    (t0, a0), (t1, a1) = SWEEP
    last = _beam_angle(BILLS[-1])
    d.style(f".beam{{{turn(last)};animation:beam {f(AP_LOOP)}s linear infinite}}"
            + keyframes("beam", AP_LOOP, [(0, turn(a0 - 4)), (t0, turn(a0)), (t1, turn(a1)), (t1 + 0.7, turn(last)), (AP_LOOP - 1.4, turn(last)), (AP_LOOP, turn(a0 - 4))]))
    beam = "".join(f'<path d="{poly_d([(lx, ly), (lx - 620, ly - s), (lx - 620, ly + s)])}" fill="{T["amber"]}" fill-opacity="{a}"/>'
                   for s, a in ((150, 0.13), (90, 0.18)))
    bills, marks = [], []
    for i, b in enumerate(BILLS):
        inner = f'<g transform="translate({f(b.x)} {f(b.y)}) scale({f(b.size)})">{_boat(d, T, b)}</g>'
        bills.append(pivot(b.x, b.y, "boat", inner, style=f"animation:bob {f(3.4 + 0.5 * i, 1)}s ease-in-out {f(-0.9 * i, 1)}s infinite"))
        d.style(_pop(f"verdict{i}", AP_LOOP, seen_at(b), AP_LOOP - 1.2))
        top = b.y - 82 * b.size
        marks.append(pivot(b.x, top + 20, f"verdict verdict{i}", red_tag(d, T, "DUPLICATE", b.x - 6, top - 2) if b.bad else tick(T, b.x, top)))
    twin, copy = BILLS[1], BILLS[3]
    d.style(_show("pair", AP_LOOP, seen_at(copy) + 0.4, AP_LOOP - 1.3))
    pair = (f'<path class="pair" d="M{f(twin.x + 20)} {f(twin.y - 92)}Q{f((twin.x + copy.x) / 2 - 6)} {f(twin.y - 166)} {f(copy.x - 74)} {f(copy.y - 104)}" '
            f'stroke="{T["red"]}" stroke-width="3.4" stroke-dasharray="1 8.5" stroke-linecap="round"/>')

    # the tower stands on a snowy rock
    tower = lambda y: 15 + (y - 84) * 0.085
    band = lambda y0, y1: poly_d([(lx - tower(y0), y0), (lx + tower(y0), y0), (lx + tower(y1), y1), (lx - tower(y1), y1)])
    rock = paper.cut_edge([(466, 332), (482, 288), (506, 262), (534, 246), (590, 242), (618, 258), (644, 262), (660, 332)], rng, 9, 2)
    snow = paper.cut_edge([(500, 268), (520, 246), (552, 236), (592, 234), (620, 248), (650, 254), (650, 270), (622, 268), (604, 260), (590, 270), (566, 258), (544, 272), (524, 266), (500, 268)], rng, 8, 1.2)
    house = (paper.cast(band(84, 252), 1)
             + f'<path d="{band(84, 252)}" fill="{T["snow"]}"/>'
             + "".join(f'<path d="{band(a, b)}" fill="{T["mustard"]}"/>' for a, b in ((108, 138), (170, 202)))
             + f'<path d="{poly_d([(lx + 3, 84), (lx + tower(84), 84), (lx + tower(252), 252), (lx + 8, 252)])}" fill="{T["sky"][1]}" fill-opacity=".16"/>'
             + f'<rect x="{lx - 5}" y="{146}" width="10" height="15" rx="5" fill="{T["sky"][1]}"/><rect x="{lx - 5}" y="{210}" width="10" height="15" rx="5" fill="{T["sky"][1]}"/>'
             + f'<rect x="{lx - 24}" y="78" width="48" height="8" fill="{T["wood_deep"]}"/>'
             + f'<rect x="{lx - 13}" y="48" width="26" height="30" fill="{T["amber"]}"/><path d="M{lx - 13} 48v30M{lx} 48v30M{lx + 13} 48v30" stroke="{T["wood_deep"]}" stroke-width="3"/>'
             + f'<path d="{poly_d([(lx - 20, 49), (lx, 26), (lx + 20, 49)])}" fill="{T["wood"]}"/>'
             + f'<path d="M{lx - 19} 46Q{lx - 14} 30 {lx} 24Q{lx + 13} 29 {lx + 17} 43Q{lx + 8} 36 {lx + 2} 40T{lx - 9} 41T{lx - 19} 46Z" fill="{T["snow"]}"/>')
    sea = (mix(T["ice_deep"], T["sky"][2], 0.45), mix(T["ice_deep"], T["sky"][2], 0.15), T["ice"])
    swells = [_swell(d, T, 226, 7, 72, sea[0], 9, rng), _swell(d, T, 252, 9, 92, sea[1], 8, rng, 3), _swell(d, T, 284, 11, 116, sea[2], 7, rng, 5)]
    return (_sky(d, T, rng) + stars(d, T, 24, (16, 16, W - 16, 150), avoid=[(510, 10, 610, 260)], gap=36)
            + paper.snowfall(d, (0, 0, W, 300), 20, T["snow_mid"], size=(1.1, 2.1), speed=24)
            + pivot(lx, ly, "beam", beam)
            + swells[0] + bills[0] + bills[2] + swells[1]
            + paper.cast(poly_d(rock), 2) + f'<path d="{poly_d(rock)}" fill="{T["sky"][1]}"/><path d="{poly_d(snow)}" fill="{T["snow_cool"]}"/>' + house
            + bills[1] + bills[3] + swells[2] + pair + "".join(marks))


# ----- Review Authenticity: every paper snowflake is unique, except the fakes ------------------------


def snowflake_d(rng: random.Random, r: float) -> str:
    """A paper snowflake `r` across from middle to tip, centred on (0, 0). Like a real one, it is
    a wedge of folded paper with bites cut out of it, opened up: twelve mirrored copies.
    Draw it with fill-rule="evenodd"; the holes are part of the outline."""
    edge = [(0, 1.0)]                                    # (degrees off the arm, how far out)
    edge.append((rng.uniform(3.5, 6), rng.uniform(0.84, 0.92)))
    if rng.random() < 0.7:
        edge.append((rng.uniform(6.5, 8.5), rng.uniform(0.6, 0.7)))
        edge.append((rng.uniform(12, 16), rng.uniform(0.74, 0.88)))
    edge.append((rng.uniform(17, 20), rng.uniform(0.5, 0.62)))
    edge.append((rng.uniform(22, 25), rng.uniform(0.6, 0.72)))
    edge.append((30, rng.uniform(0.36, 0.5)))

    def opened(points, spoke):
        """A half-wedge shape and its mirror image, on one of the six arms."""
        both = points + [(-a, m) for a, m in reversed(points) if a != 0]
        return [((spoke * 60 + a), m) for a, m in both]

    xy = lambda a, m: (r * m * math.sin(math.radians(a)), -r * m * math.cos(math.radians(a)))
    outline = []
    for spoke in range(6):
        half = edge[:-1] if spoke or True else edge
        outline += [(spoke * 60 - a, m) for a, m in reversed(edge[1:])] + [(spoke * 60 + a, m) for a, m in half]
    parts = [poly_d([xy(a, m) for a, m in outline])]
    diamond = lambda mid, long, wide, at: [(at, mid + long), (at + wide, mid), (at, mid - long), (at - wide, mid)]
    tip, inner = rng.uniform(0.62, 0.7), rng.uniform(0.32, 0.4)
    kinds = [diamond(tip, rng.uniform(0.07, 0.13), rng.uniform(2.6, 4.2), 0)]
    if rng.random() < 0.75:
        kinds.append(diamond(inner, rng.uniform(0.05, 0.1), rng.uniform(6, 10), 0))
    if rng.random() < 0.85:
        kinds.append(diamond(rng.uniform(0.22, 0.27), rng.uniform(0.05, 0.08), rng.uniform(10, 17), 30))
    if rng.random() < 0.6:
        side = rng.uniform(11, 15)
        kinds += [diamond(rng.uniform(0.5, 0.56), 0.05, 3.2, side), diamond(0.53, 0.05, 3.2, -side)]
    for spoke in range(6):
        for hole in kinds:
            parts.append(poly_d([xy(spoke * 60 + a, m) for a, m in hole]))
    if rng.random() < 0.5:
        parts.append(poly_d([xy(60 * k, 0.13) for k in range(6)]))
    return "".join(parts)


REAL = ((50, 190, 34), (222, 88, 41), (282, 236, 28), (424, 72, 33), (468, 232, 35), (592, 208, 32))
FAKE = ((126, 104, 36), (334, 164, 36), (520, 116, 36))
RE_LOOP = 13.0
LENS = 54.0                          # the glass, from middle to rim
# where the magnifier stops to look: (arrives, leaves, flake)
LOOKS = ((1.6, 2.5, FAKE[0]), (3.05, 3.4, REAL[1]), (3.95, 4.8, FAKE[1]), (5.25, 5.55, REAL[3]), (6.15, 7.0, FAKE[2]))
FOUND = tuple(arrives + 0.3 for arrives, _, flake in LOOKS if flake in FAKE)


def snowflakes(d: Doc, T: dict) -> str:
    rng = d.rng
    d.once("sway", "@keyframes hang{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2.2deg)}}")
    red, thread = "#f0837b", mix(T["snow_mid"], T["sky"][2], 0.35)
    tint = lambda c: f"fill:{c}"
    until = RE_LOOP - 1.0
    parts, k = [], 0

    def hang(x, y, r, shape):
        nonlocal k
        k += 1
        inner = (f'<path d="M{f(x)} -6V{f(y - r)}" stroke="{thread}" stroke-width="1.5"/>'
                 f'<g transform="translate({f(x)} {f(y)})">{shape}</g>')
        return pivot(x, -20, "hang", inner, style=f"animation:hang {f(4.6 + 0.37 * (k % 5), 2)}s ease-in-out {f(-0.83 * k, 2)}s infinite")

    # under the magnifier a flake really does look bigger
    grown = lambda v: f"transform:scale({f(v)})"
    for j, (arrives, leaves, (_, _, r)) in enumerate(LOOKS):
        big = (LENS - 5) / r
        d.style(f".near{j}{{animation:near{j} {f(RE_LOOP)}s ease-in-out infinite}}"
                + keyframes(f"near{j}", RE_LOOP, [(0, grown(1)), (arrives - 0.25, grown(1)), (arrives + 0.05, grown(big)), (leaves, grown(big)), (leaves + 0.22, grown(1)), (RE_LOOP, grown(1))]))

    def cutout(flake, shape):
        """The paper, its shadow, and the room to grow when the magnifier comes."""
        look = [j for j, (_, _, seen) in enumerate(LOOKS) if seen == flake]
        d_ = re.search(r'\sd="([^"]*)"', shape)[1]
        both = f'<path d="{d_}" transform="translate(1.6 2.8)" fill="{paper.INK}" fill-opacity=".34" fill-rule="evenodd"/>{shape}'
        return f'<g class="near{look[0]}">{both}</g>' if look else both

    for flake in REAL:
        x, y, r = flake
        parts.append(hang(x, y, r, cutout(flake, f'<path class="flake" d="{snowflake_d(rng, r)}" fill="{T["snow"]}" fill-rule="evenodd"/>')))
    copied = snowflake_d(random.Random(8), FAKE[0][2])
    rings, tags = [], []
    for i, ((x, y, r), t) in enumerate(zip(FAKE, FOUND)):
        d.style(f".fake{i}{{{tint(red)};animation:fake{i} {f(RE_LOOP)}s linear infinite}}"
                + keyframes(f"fake{i}", RE_LOOP, [(0, tint(T["snow"])), (t, tint(T["snow"])), (t + 0.2, tint(red)), (until, tint(red)), (until + 0.4, tint(T["snow"])), (RE_LOOP, tint(T["snow"]))]))
        parts.append(hang(x, y, r, cutout((x, y, r), f'<g class="fake{i}"><path class="fake" d="{copied}" fill-rule="evenodd"/></g>')))
        ping = lambda s, o: f"transform:scale({s});opacity:{o}"
        d.style(f".ping{i}{{opacity:0;animation:ping{i} {f(RE_LOOP)}s ease-out infinite}}"
                + keyframes(f"ping{i}", RE_LOOP, [(0, ping(0.5, 0)), (t, ping(0.6, 0)), (t + 0.05, ping(0.7, 1)), (t + 0.8, ping(1.7, 0)), (RE_LOOP, ping(1.7, 0))]))
        rings.append(pivot(x, y, "", f'<g transform="translate({f(x)} {f(y)})"><circle class="ping{i}" r="{f(r + 6)}" stroke="{T["red"]}" stroke-width="4"/></g>').replace('<g class="">', "<g>"))
        d.style(_pop(f"copy{i}", RE_LOOP, FOUND[-1] + 1.3 + 0.22 * i, until))
        tags.append(pivot(x, y + r + 14, f"copy copy{i}", red_tag(d, T, "COPY", x, y + r + 20, 17)))

    # red string from fake to fake: a ring of reviewers, drawn as a graph
    (ax, ay, _), (bx, by, _), (cx, cy, _) = FAKE
    whole = math.dist((ax, ay), (bx, by)) + math.dist((bx, by), (cx, cy)) + math.dist((cx, cy), (ax, ay))
    off = lambda v: f"stroke-dashoffset:{f(v, 1)}"
    t = FOUND[-1] + 0.3
    d.style(f".ring{{stroke-dasharray:{f(whole, 1)} {f(whole + 10, 1)};{off(0)};animation:ring {f(RE_LOOP)}s linear infinite}}"
            + keyframes("ring", RE_LOOP, [(0, off(whole + 4)), (t, off(whole + 4)), (t + 1.1, off(0)), (until, off(0)), (until + 0.4, off(-whole - 4)), (RE_LOOP, off(-whole - 4))]))
    ring = f'<path class="ring" d="M{ax} {ay}L{bx} {by}L{cx} {cy}Z" stroke="{T["red"]}" stroke-width="3.6" stroke-linejoin="round"/>'

    # the magnifier visits the flakes and stops at each fake
    at = lambda x, y: f"transform:translate({f(x)}px,{f(y)}px)"
    ease = ";animation-timing-function:cubic-bezier(.45,0,.3,1)"
    home = (178.0, 254.0)
    stops = [(0, home), (0.5, home)] + [(t, flake[:2]) for look in LOOKS for t, flake in ((look[0], look[2]), (look[1], look[2]))] + [(7.9, home), (RE_LOOP, home)]
    d.style(f".lens{{{at(*home)};animation:lens {f(RE_LOOP)}s infinite}}" + keyframes("lens", RE_LOOP, [(s, at(*p) + ease) for s, p in stops]))
    rim, r = T["mustard"], f(LENS)
    handle = poly_d([(35, 43), (43, 35), (88, 79), (79, 89)])
    lens = (f'<g class="lens">' + paper.cast(handle, 1) + f'<circle r="{r}" cy="4" stroke="{paper.INK}" stroke-width="13" stroke-opacity=".2"/>'
            + f'<circle r="{r}" fill="{T["star"]}" fill-opacity=".16" stroke="{rim}" stroke-width="9"/>'
            + f'<path d="M-41 -17A44 44 0 0 1 -15 -41" stroke="#ffffff" stroke-width="4" stroke-opacity=".8" stroke-linecap="round"/>'
            + f'<path d="{handle}" fill="{T["wood"]}"/><path d="{poly_d([(35, 43), (43, 35), (51, 43), (43, 51)])}" fill="{T["mustard_deep"]}"/></g>')
    return (_sky(d, T, rng) + stars(d, T, 18, (16, 16, W - 16, 280), gap=44) + ring + "".join(parts) + "".join(rings) + "".join(tags)
            + paper.snowfall(d, (0, 0, W, 300), 12, T["snow_mid"], size=(1.1, 2.0), speed=20) + lens)


# ----- SentraScope: a satellite reads a mountain made of paper contour lines ---------------------------


SS_LOOP = 14.0
PASS = (1.0, 7.4)                      # the satellite crosses from left to right in this time
ORBIT = (70.0, 560.0)                  # and between these places
CONTOURS = 8


def _over(x: float) -> float:
    """The second at which the satellite is above `x`."""
    return PASS[0] + (x - ORBIT[0]) / (ORBIT[1] - ORBIT[0]) * (PASS[1] - PASS[0])


def contour(rng: random.Random, cx: float, cy: float, rx: float, ry: float, wobble) -> list[tuple[float, float]]:
    """One hand-cut contour: an ellipse pushed in and out by the slow waves in `wobble`."""
    pts = []
    for k in range(56):
        a = 2 * math.pi * k / 56
        push = 1 + sum(amp * math.sin(n * a + phase) for n, amp, phase in wobble)
        pts.append((cx + rx * push * math.cos(a) + rng.uniform(-0.9, 0.9), cy + ry * push * math.sin(a) + rng.uniform(-0.6, 0.6)))
    return pts


def _flame(T: dict) -> str:
    return (f'<path d="M0 -17C3 -9 11 -6 11 3C11 10 6 14 0 14C-6 14 -11 10 -11 3C-11 -2 -7 -4 -6 -9C-3 -7 -1 -10 0 -17Z" fill="{T["amber_deep"]}"/>'
            f'<path d="M1 -5C2 0 6 2 6 6C6 10 3 12 0 12C-3 12 -6 10 -6 7C-6 3 -1 1 1 -5Z" fill="{T["amber"]}"/>')


def _haze(T: dict) -> str:
    c = T["sky"][2]
    return "".join(f'<path d="M{x0} {y}h{w}" stroke="{c}" stroke-width="4.4" stroke-linecap="round"/>' for x0, y, w in ((-10, -8, 15), (-6, 0, 17), (-11, 8, 14)))


def _sun(T: dict) -> str:
    rays = "".join(f"M{f(9.5 * math.cos(a))} {f(9.5 * math.sin(a))}L{f(14.5 * math.cos(a))} {f(14.5 * math.sin(a))}" for a in [k * math.pi / 4 for k in range(8)])
    return f'<circle r="6.6" fill="{T["mustard"]}"/><path d="{rays}" stroke="{T["mustard"]}" stroke-width="3.2" stroke-linecap="round"/>'


def map_pin(T: dict, x: float, y: float, inner: str) -> str:
    """A paper map pin with its point at (x, y)."""
    shape = "M0 0C-5 -13 -25 -21 -25 -42A25 25 0 0 1 25 -42C25 -21 5 -13 0 0Z"
    return (f'<g transform="translate({f(x)} {f(y)})">{paper.cast(shape, 1)}<path d="{shape}" fill="{T["snow"]}"/>'
            f'<g transform="translate(0 -41)">{inner}</g></g>')


def _house(T: dict, x: float, y: float, s: float, wall: str) -> str:
    """A small paper house standing on (x, y)."""
    out = poly_d([(-13, 0), (-13, -17), (-17, -17), (0, -33), (17, -17), (13, -17), (13, 0)])
    return (f'<g transform="translate({f(x)} {f(y)}) scale({f(s)})">{paper.cast(out, 1)}<path d="{poly_d([(-13, 0), (-13, -17), (0, -30), (13, -17), (13, 0)])}" fill="{wall}"/>'
            f'<path d="{poly_d([(-18, -16), (0, -34), (18, -16), (13, -14), (0, -27), (-13, -14)])}" fill="{T["snow"]}"/>'
            f'<path d="{poly_d([(-4, -13), (4, -13), (4, -5), (-4, -5)])}" fill="{T["amber"]}"/></g>')


def satellite(d: Doc, T: dict) -> str:
    rng = d.rng
    cx, foot = 262.0, 262.0
    wobble = [(2, 0.07, rng.uniform(0, 6)), (3, 0.06, rng.uniform(0, 6)), (5, 0.03, rng.uniform(0, 6))]
    low, high = T["ice_deep"], T["snow"]
    land = []
    for i in range(CONTOURS):
        t = i / (CONTOURS - 1)
        size = (1 - t) ** 0.86 + 0.09
        pts = contour(rng, cx + 26 * math.sin(2.2 * t), foot - 21.5 * i, 236 * size, 84 * size, [(n, a * (1 + 0.5 * t), p + 0.5 * t) for n, a, p in wobble])
        shape = poly_d(pts)
        color = mix(low, T["ice_light"], t / 0.45) if t < 0.45 else mix(T["ice_light"], high, (t - 0.45) / 0.55)
        thick = f'<path d="{shape}" transform="translate(0 5)" fill="{mix(color, paper.INK, 0.42)}"/>'
        shadow = f'<path d="{shape}" transform="translate(2 11)" fill="{paper.INK}" fill-opacity=".2"/>'
        land.append(shadow + thick + f'<path d="{shape}" fill="{color}"/>')

    # what the satellite finds: fire, haze and sun on the mountain, a town growing beside it
    until = SS_LOOP - 1.2
    pins = []
    for k, (x, y, art) in enumerate(((118, 226, _haze(T)), (232, 158, _flame(T)), (352, 214, _sun(T)))):
        d.style(_pop(f"pin{k}", SS_LOOP, _over(x), until))
        pins.append(pivot(x, y, f"pin{k}", map_pin(T, x, y, art)))
    town = ((512, 260, 0.9), (554, 254, 0.95), (597, 262, 0.92), (531, 290, 1.0), (574, 292, 1.04), (615, 294, 0.94), (488, 291, 0.88))
    walls = (T["wood"], T["mustard"], T["teal_deep"], T["aurora"][2])
    homes = []
    for k, (x, y, s) in enumerate(town):
        house = _house(T, x, y, s, walls[k % 4])
        if k >= 2:   # two houses were always there; the rest are new
            d.style(_pop(f"home{k}", SS_LOOP, _over(500) + 0.28 * (k - 2), until))
            house = pivot(x, y, f"home{k}", house)
        homes.append((y, house))
    field = paper.cast(poly_d(contour(rng, 552, 282, 112, 38, wobble)), 2) + f'<path d="{poly_d(contour(rng, 552, 282, 112, 38, wobble))}" fill="{T["snow_mid"]}"/>'

    sky_y = 54.0
    at = lambda x, y: f"transform:translate({f(x, 1)}px,{f(y, 1)}px)"
    ease = ";animation-timing-function:cubic-bezier(.4,0,.6,1)"
    arc = lambda u: (ORBIT[0] + (ORBIT[1] - ORBIT[0]) * u, sky_y - 16 * math.sin(math.pi * u))
    trip = [(PASS[0] + (PASS[1] - PASS[0]) * k / 8, at(*arc(k / 8))) for k in range(9)]
    back = [(until - 0.6 + (SS_LOOP - until + 0.6) * k / 5, at(*arc(1 - k / 5))) for k in range(6)]
    d.style(f".sat{{{at(*arc(0.76))};animation:sat {f(SS_LOOP)}s linear infinite}}"
            + keyframes("sat", SS_LOOP, [(0, at(*arc(0)))] + trip + [(until - 0.61, at(*arc(1)))] + back)
            + _show("scan", SS_LOOP, PASS[0] - 0.3, PASS[1] + 0.1)
            + ".tiltsat{animation:tiltsat 5s ease-in-out infinite}@keyframes tiltsat{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(5deg)}}"
            + ".blip{animation:blip 1.2s steps(1) infinite}@keyframes blip{0%{opacity:1}50%{opacity:.15}}")
    cells = lambda x0: "".join(f"M{x0 + 12 * i} -13v26" for i in range(1, 4)) + f"M{x0} 0h48"
    wing = lambda x0: (f'<path d="{poly_d([(x0, -14), (x0 + 48, -14), (x0 + 48, 14), (x0, 14)])}" fill="{T["teal_deep"]}"/>'
                       f'<path d="{cells(x0)}" stroke="{T["aurora"][1]}" stroke-width="1.6" stroke-opacity=".75"/>')
    craft = (paper.cast(poly_d([(-72, -14), (72, -14), (72, 14), (-72, 14)]), 1) + f'<path d="M-24 0H24" stroke="{T["snow_mid"]}" stroke-width="5"/>'
             + wing(-72) + wing(24)
             + f'<path d="{poly_d([(-17, -18), (17, -18), (17, 16), (-17, 16)])}" fill="{T["snow"]}"/><path d="{poly_d([(4, -18), (17, -18), (17, 16), (4, 16)])}" fill="{T["snow_mid"]}"/>'
             + f'<path d="M-9 16L-13 25H13L9 16Z" fill="{T["mustard"]}"/><path d="M0 -18V-28" stroke="{T["snow_mid"]}" stroke-width="2.6"/>'
             + f'<circle class="blip" cx="0" cy="-30" r="3.6" fill="{T["amber"]}"/>')
    scan = "".join(f'<path class="scan" d="{poly_d([(-8, 22), (8, 22), (s, 258), (-s, 258)])}" fill="{T["aurora"][0]}" fill-opacity="{a}"/>' for s, a in ((58, 0.16), (30, 0.18)))
    return (_sky(d, T, rng) + stars(d, T, 26, (16, 14, W - 16, 170), gap=38)
            + paper.snowfall(d, (0, 0, W, 300), 16, T["snow_mid"], size=(1.1, 2.0), speed=22)
            + field + "".join(land) + "".join(h for _, h in sorted(homes, key=lambda t: t[0]))
            + f'<g class="sat">{scan}</g>' + "".join(pins)
            + f'<g class="sat"><g class="tiltsat">{craft}</g></g>')


# ----- Grace: she pulls a sled of rules past igloos that wake up ---------------------------------------


GR_LOOP = 14.0
IGLOOS = ((100.0, 296.0), (288.0, 300.0), (476.0, 296.0))
RIDGE = [(-20, 176), (110, 166), (300, 154), (470, 160), (660, 174)]
WALK = (0.2, 6.4)                      # she crosses the ridge in this time ...
PATH = (-190.0, 548.0)                 # ... between these places, and stops just past the last igloo
FALL = 1.0                             # how long a rule takes to float down


def _drop_at(x: float) -> float:
    """The second at which a rule leaves the sled for the igloo at `x`: the load is behind Grace."""
    return WALK[0] + (x + 58 - PATH[0]) / (PATH[1] - PATH[0]) * (WALK[1] - WALK[0])


def _igloo(d: Doc, T: dict, k: int, x: float, y: float, wakes: float, until: float, fine: bool) -> str:
    """An igloo that is an AI: a dark visor with two eyes that open when its rule lands."""
    rx, ry = 74.0, 68.0
    dome = f"M{f(-rx)} 0A{f(rx)} {f(ry)} 0 0 1 {f(rx)} 0Z"
    seams = []
    for i, t in enumerate((0.26, 0.52, 0.78)):
        yy, half = -ry * t, rx * math.sqrt(1 - t * t)
        seams.append(f"M{f(-half)} {f(yy)}Q0 {f(yy - 5)} {f(half)} {f(yy)}")
        below = -ry * (t - 0.26)
        for j in range(-3, 4):
            sx = (j + (0.5 if i % 2 else 0)) * rx * 0.36
            if abs(sx) < half * 0.94:
                seams.append(f"M{f(sx * 1.03)} {f(below - 3)}L{f(sx)} {f(yy - 4)}")
    eye = T["aurora"][0] if fine else T["amber"]
    open_ = lambda v: f"transform:scaleY({v})"
    d.style(f".wake{k}{{animation:wake{k} {f(GR_LOOP)}s ease-out infinite}}"
            + keyframes(f"wake{k}", GR_LOOP, [(0, open_(0.14)), (wakes, open_(0.14)), (wakes + 0.12, open_(1.2)), (wakes + 0.25, open_(1)), (until, open_(1)), (until + 0.3, open_(0.14)), (GR_LOOP, open_(0.14))]))
    eyes = f'<path d="{poly_d([(-27, -48), (-11, -48), (-11, -28), (-27, -28)])}{poly_d([(11, -48), (27, -48), (27, -28), (11, -28)])}" fill="{eye}"/>'
    top = {0: f'<path d="M0 {f(-ry)}v-13" stroke="{T["snow_far"]}" stroke-width="3.4"/><circle cy="{f(-ry - 16)}" r="5" fill="{eye}"/>',
           1: f'<path d="M-9 {f(-ry + 1)}l-9 -14M9 {f(-ry + 1)}l9 -14" stroke="{T["snow_far"]}" stroke-width="3.4"/><circle cx="-18" cy="{f(-ry - 15)}" r="4.2" fill="{eye}"/><circle cx="18" cy="{f(-ry - 15)}" r="4.2" fill="{eye}"/>',
           2: f'<path d="M0 {f(-ry)}v-8" stroke="{T["snow_far"]}" stroke-width="3.4"/><path d="M-13 {f(-ry - 18)}A13 13 0 0 0 13 {f(-ry - 18)}Z" transform="rotate(-24 0 {f(-ry - 12)})" fill="{T["snow_mid"]}"/>'}[k]
    face = pivot(0, -38, f"wake{k}", eyes)
    return (f'<g transform="translate({f(x)} {f(y)})">{top}{paper.cast(dome, 2)}<path d="{dome}" fill="{T["snow_cool"]}"/>'
            f'<path d="M0 {f(-ry)}A{f(rx)} {f(ry)} 0 0 1 {f(rx)} 0H22Q52 -30 0 {f(-ry)}Z" fill="{T["snow_mid"]}" fill-opacity=".75"/>'
            f'<path d="{"".join(seams)}" stroke="{T["snow_far"]}" stroke-width="1.7" stroke-opacity=".8"/>'
            f'<rect x="-40" y="-56" width="80" height="36" rx="12" fill="{T["sky"][0]}"/>{face}'
            f'<path d="M-15 0V-6A15 11 0 0 1 15 -6V0Z" fill="{T["sky"][1]}"/></g>')


def _parachute(T: dict, stripe: str) -> str:
    """A sheet of rules hanging from a paper parachute; its foot is at (0, 0)."""
    lines = "".join(f"M-7 {-19 + 5 * i}h{(14, 10, 12)[i]}" for i in range(3))
    return (f'<path d="M-22 -50L-9 -25M22 -50L9 -25M0 -50V-25" stroke="{T["snow_mid"]}" stroke-width="1.3"/>'
            f'<path d="M-24 -48A24 23 0 0 1 24 -48Q16 -53 8 -48Q0 -53 -8 -48Q-16 -53 -24 -48Z" fill="{stripe}"/>'
            f'<path d="M-8 -48Q-9 -64 0 -70.5Q9 -64 8 -48Q0 -53 -8 -48Z" fill="{T["snow"]}"/>'
            f'<path d="{poly_d([(-11, -25), (11, -25), (11, 0), (-11, 0)])}" fill="{T["snow"]}"/><path d="{lines}" stroke="{T["muted"]}" stroke-width="2"/>')


def sled(d: Doc, T: dict) -> str:
    rng = d.rng
    until = GR_LOOP - 1.4
    ridge = paper.ridge(RIDGE, rng, step=11, jitter=1.1)
    (t0, t1), (x0, x1) = WALK, PATH
    foot = lambda x: height_at(ridge, max(-20.0, min(660.0, x))) + 3
    at = lambda x, y=None: f"transform:translate({f(x, 1)}px,{f(foot(x) if y is None else y, 1)}px)"
    steps = 14
    walk = [(t0 + (t1 - t0) * k / steps, at(x0 + (x1 - x0) * k / steps)) for k in range(steps + 1)]
    leave = [(until - 0.6 + 1.7 * k / 4, at(x1 + (900 - x1) * k / 4)) for k in range(5)]
    tilt = lambda a: f"transform:rotate({a}deg)"
    strides = [(t0 + (t1 - t0) * k / 22, tilt(3.6 if k % 2 else -3.6)) for k in range(23)]
    d.style(f".hike{{{at(390)};animation:hike {f(GR_LOOP)}s linear infinite}}" + keyframes("hike", GR_LOOP, [(0, at(x0))] + walk + leave + [(GR_LOOP, at(900))])
            + f".stride{{animation:stride {f(GR_LOOP)}s ease-in-out infinite}}"
            + keyframes("stride", GR_LOOP, [(0, tilt(0))] + strides + [(t1 + 0.25, tilt(0)), (until - 0.6, tilt(0)), (until - 0.3, tilt(3.6)), (until, tilt(-3.6)), (until + 0.3, tilt(3.6)), (GR_LOOP, tilt(0))]))

    crate = [(-150, -44), (-78, -44), (-80, -13), (-148, -13)]
    goes = [_drop_at(x) for x, _ in IGLOOS]
    for k, go in enumerate(goes):
        d.style(f".roll{k}{{animation:roll{k} {f(GR_LOOP)}s steps(1) infinite}}" + keyframes(f"roll{k}", GR_LOOP, [(0, "visibility:visible"), (go, "visibility:hidden"), (GR_LOOP, "visibility:hidden")]))
    rolls = "".join(f'<g class="roll{k}"><path d="{poly_d([(x, -46), (x + 15, -46), (x + 15 + lean, -46 - h), (x + lean, -46 - h)])}" fill="{T["snow"]}"/>'
                    f'<path d="{poly_d([(x + lean * 0.42, -46 - h * 0.42), (x + 15 + lean * 0.42, -46 - h * 0.42), (x + 15 + lean * 0.62, -46 - h * 0.62), (x + lean * 0.62, -46 - h * 0.62)])}" fill="{c}"/></g>'
                    for k, (x, h, lean, c) in enumerate(((-144, 24, -5, T["teal"]), (-126, 33, 1, T["mustard"]), (-107, 26, 5, T["aurora"][2]))))
    load = (f'<path d="M-72 -30Q-46 -22 -16 -34" stroke="{T["mustard"]}" stroke-width="2.4"/>'
            f'<path d="M-156 -3H-72Q-58 -4 -60 -17" stroke="{T["wood_deep"]}" stroke-width="4" stroke-linecap="round"/><path d="M-142 -3V-13M-90 -3V-13" stroke="{T["wood_deep"]}" stroke-width="3.6"/>'
            + rolls + paper.cast(poly_d(crate), 1) + f'<path d="{poly_d(crate)}" fill="{T["wood"]}"/><path d="M-149 -34H-79" stroke="{T["wood_deep"]}" stroke-width="2"/>'
            + sans(700).text(d, "RULES", -114, -17.5, 16.5, T["snow"], anchor="middle", tracking=0.08))
    size = 0.118
    girl = grace(d, T, hat="beanie", arm=None, cubes=False)
    hop = lambda y: f"transform:translateY({y}px)"
    lost = t1 + 0.9
    d.style(f".g-hop{{animation:ghop3 {f(GR_LOOP)}s ease-in-out infinite}}" + keyframes("ghop3", GR_LOOP, [(0, hop(0)), (lost, hop(0)), (lost + 0.25, hop(-130)), (lost + 0.55, hop(0)), (lost + 0.7, hop(-20)), (lost + 0.85, hop(0)), (GR_LOOP, hop(0))])
            + ".eyes-happy{animation:none}.eyes-open{animation:none}")
    hiker = f'<g class="hike">{load}<g class="stride"><g transform="scale({size}) translate(-690 -954)">{girl}</g></g></g>'

    homes, drops, marks = [], [], []
    for k, ((x, y), colour) in enumerate(zip(IGLOOS, (T["teal"], T["mustard"], T["aurora"][2]))):
        fine = k < 2
        go = goes[k]
        land = go + FALL
        homes.append(_igloo(d, T, k, x, y, land, until, fine))
        start, end = foot(x) - 26, y - 82
        fall = lambda yy, s, r: f"transform:translateY({f(yy, 1)}px) rotate({r}deg) scale({s})"
        d.style(f".drop{k}{{transform:scale(0);animation:drop{k} {f(GR_LOOP)}s linear infinite}}"
                + keyframes(f"drop{k}", GR_LOOP, [(0, fall(0, 0, 0)), (go, fall(0, 0, 0)), (go + 0.16, fall(3, 1, 0)), (go + 0.4, fall((end - start) * 0.35, 1, 7)),
                                                  (go + 0.75, fall((end - start) * 0.72, 1, -6)), (land, fall(end - start, 1, 0)), (land + 0.14, fall(end - start, 0, 0)), (GR_LOOP, fall(0, 0, 0))]))
        drops.append(f'<g transform="translate({f(x)} {f(start)})"><g class="drop{k}">{_parachute(T, colour)}</g></g>')
        when = land + 0.35 if fine else lost
        d.style(_pop(f"got{k}", GR_LOOP, when, until))
        marks.append(pivot(x, y - 92, f"got{k}", tick(T, x, y - 106) if fine else red_tag(d, T, "1 RULE LOST", x, y - 107, 17)))
    near = paper.ridge([(-20, 262), (160, 270), (330, 262), (520, 268), (660, 258)], rng, step=11, jitter=1.1)
    trees = "".join(paper.cast(paper.pine_outline_d(x, b, h), 1, strength=0.7) + paper.pine(d, T, x, b, h, jitter=0.5) for x, b, h in ((14, 268, 84), (194, 268, 70), (383, 266, 78), (578, 267, 74), (622, 266, 98)))
    return (_sky(d, T, rng, horizon=170) + stars(d, T, 24, (16, 14, W - 16, 140), gap=36)
            + paper.layer(ridge, W, FLOOR, T["snow_far"], depth=2, lip=0.4) + hiker
            + trees + paper.layer(near, W, FLOOR, T["snow_mid"], depth=2, lip=0.4) + "".join(homes) + "".join(drops) + "".join(marks)
            + paper.snowfall(d, (0, 0, W, 310), 18, T["snow"], size=(1.2, 2.4), speed=30))


# ----- Fern & Fable: a linen shop on a snowy night (the wide card) -------------------------------------


SHOP_W, SHOP_H = 560.0, 424.0


def _fern(x: float, y: float, h: float, lean: float = 0.0) -> str:
    """A fern frond standing on (x, y): path data for one stroke."""
    out = [f"M{f(x)} {f(y)}Q{f(x + lean * 0.3)} {f(y - h * 0.6)} {f(x + lean)} {f(y - h)}"]
    for k in range(1, 7):
        t = k / 7
        px, py = x + lean * t * t * 0.9, y - h * t
        reach = h * 0.24 * (1.05 - t)
        out.append(f"M{f(px)} {f(py)}q{f(-reach * 0.6)} {f(-reach * 0.15)} {f(-reach)} {f(-reach * 0.75)}M{f(px)} {f(py)}q{f(reach * 0.6)} {f(-reach * 0.15)} {f(reach)} {f(-reach * 0.75)}")
    return "".join(out)


def _linen(x: float, y: float, w: float, h: float, cloth: str, ink: str, kind: int) -> str:
    """A length of block-printed linen hanging from (x, y)."""
    shade = mix(cloth, "#000000", 0.12)
    prints = []
    if kind == 0:
        prints.append(f'<path d="{"".join(_fern(x + w * (0.3 + 0.4 * (i % 2)), y + 34 + 30 * i, 25, 3 if i % 2 else -3) for i in range(3))}" stroke="{ink}" stroke-width="2.2" stroke-linecap="round"/>')
    elif kind == 1:
        cells = [(x + w * (0.25 + 0.5 * (c % 2)), y + 17 + 21 * r) for r in range(4) for c in range(2)]
        prints.append(f'<path d="{"".join(poly_d([(cx, cy - 8), (cx + 7, cy), (cx, cy + 8), (cx - 7, cy)]) + poly_d([(cx, cy - 3.4), (cx - 3, cy), (cx, cy + 3.4), (cx + 3, cy)]) for cx, cy in cells)}" fill="{ink}" fill-rule="evenodd"/>')
    else:
        prints.append(f'<path d="{"".join(f"M{f(x + 5)} {f(y + 14 + 13 * r)}h{f(w - 10)}" for r in range(6))}" stroke="{ink}" stroke-width="3" stroke-dasharray="7 5"/>')
    hem = "".join(f"M{f(x + 3 + 5 * k)} {f(y + h)}v5" for k in range(int(w // 5)))
    return (f'<path d="{poly_d([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])}" fill="{cloth}"/><path d="{poly_d([(x + w * 0.82, y), (x + w, y), (x + w, y + h), (x + w * 0.86, y + h)])}" fill="{shade}"/>'
            + "".join(prints) + f'<path d="{hem}" stroke="{cloth}" stroke-width="1.6"/>')


def _turning_block(d: Doc, T: dict, x: float, y: float, side: float) -> str:
    """A printed linen block turning on a stand, like the 3D hero of the real theme. Two faces are
    enough: as one turns away the next comes round, and a quarter turn later it looks the same."""
    n = 12
    frames_a, frames_b = [], []
    for k in range(n + 1):
        a = math.pi / 2 * k / n
        c, s = math.cos(a), math.sin(a)
        left = -(c + s) / 2 * side
        frames_a.append((k / n, f"transform:translateX({f(left + side * s, 2)}px) scaleX({f(max(c, 0.001), 3)})"))
        frames_b.append((k / n, f"transform:translateX({f(left, 2)}px) scaleX({f(max(s, 0.001), 3)})"))
    d.style(f".face-a{{{frames_a[4][1]};animation:facea 3.6s linear infinite}}" + keyframes("facea", 1, frames_a)
            + f".face-b{{{frames_b[4][1]};animation:faceb 3.6s linear infinite}}" + keyframes("faceb", 1, frames_b))

    def face(fill, ink):
        return (f'<path d="{poly_d([(0, -side), (side, -side), (side, 0), (0, 0)])}" fill="{fill}"/>'
                f'<path d="{_fern(side / 2, -4, side * 0.86)}" stroke="{ink}" stroke-width="2.6" stroke-linecap="round"/>')
    return (f'<path d="{poly_d([(x - 25, y), (x + 25, y), (x + 20, y + 8), (x - 20, y + 8)])}{poly_d([(x - 5, y + 8), (x + 5, y + 8), (x + 9, y + 26), (x - 9, y + 26)])}" fill="{T["wood_deep"]}"/>'
            f'<g transform="translate({f(x)} {f(y)})"><g class="face-a">{face("#f1e6d2", T["teal_deep"])}</g><g class="face-b">{face("#d9c9ac", T["teal_deep"])}</g></g>')


def shop(d: Doc, T: dict, across: float = SHOP_W) -> str:
    """The shop, SHOP_W wide. When the picture is wider `across`, it stands in the middle and the
    street goes on to both sides."""
    rng = d.rng
    side = (across - SHOP_W) / 2
    here = lambda parts: f'<g transform="translate({f(side)} 0)">{"".join(parts)}</g>' if side else "".join(parts)
    wall, wall_deep, trim = "#1f5a5c", "#17464a", "#f1e6d2"
    sky = _sky(d, T, rng, across, SHOP_H - 28, horizon=250) + stars(d, T, 20, (16, 14, across - 40, 190), avoid=[(80 + side, 40, 500 + side, 400)], gap=34)
    out = []
    # roofs further up the street
    roofs = poly_d([(-10, 400), (-10, 250), (18, 226), (46, 250), (46, 272), (70, 272), (70, 400)]) + poly_d([(486, 400), (486, 236), (520, 204), (556, 236), (556, 400)])
    out.append(paper.cast(roofs, 1) + f'<path d="{roofs}" fill="{mix(T["sky"][2], T["wood_deep"], 0.25)}"/>'
               + f'<path d="{poly_d([(-14, 252), (18, 222), (50, 252), (46, 256), (18, 232), (-10, 256)])}{poly_d([(482, 238), (520, 200), (560, 238), (556, 243), (520, 210), (487, 243)])}" fill="{T["snow_mid"]}"/>'
               + f'<path d="{poly_d([(10, 288), (26, 288), (26, 308), (10, 308)])}{poly_d([(512, 262), (530, 262), (530, 284), (512, 284)])}" fill="{T["amber_deep"]}"/>')
    # the shop front
    x0, x1, top, ground = 84.0, 480.0, 74.0, 392.0
    front = poly_d([(x0, top), (x1, top), (x1, ground), (x0, ground)])
    planks = "".join(f"M{f(x0 + 18 * k)} {top + 70}V{ground}" for k in range(1, 22))
    cornice = poly_d([(x0 - 14, top - 4), (x1 + 14, top - 4), (x1 + 8, top + 12), (x0 - 8, top + 12)])
    snow_top = paper.ridge([(x0 - 20, top - 8), (x0 + 30, top - 24), (190, top - 19), (300, top - 27), (420, top - 18), (x1 - 12, top - 24), (x1 + 20, top - 8)], rng, 9, 1)
    out.append(paper.cast(front, 2) + f'<path d="{front}" fill="{wall}"/><path d="{planks}" stroke="{wall_deep}" stroke-width="2"/>'
               + f'<path d="{cornice}" fill="{trim}"/>'
               + f'<path d="{poly_d(snow_top + [(x1 + 16, top - 2), (400, top + 3), (330, top - 1), (240, top + 4), (150, top), (x0 - 16, top - 2)])}" fill="{T["snow"]}"/>')
    # the sign, in the shop's own lettering
    board = poly_d([(x0 + 30, top + 20), (x1 - 30, top + 20), (x1 - 30, top + 66), (x0 + 30, top + 66)])
    out.append(paper.cast(board, 1) + f'<path d="{board}" fill="{T["wood_deep"]}"/>'
               + display_text().text(d, "Fern & Fable", (x0 + x1) / 2, top + 54, 35, trim, anchor="middle"))
    # the lit window
    wx0, wx1, wy0, wy1 = 112.0, 366.0, 196.0, 346.0
    d.once("lamp", ".lamp{animation:lamp 5s ease-in-out infinite}@keyframes lamp{0%,100%{fill-opacity:1}44%{fill-opacity:.86}50%{fill-opacity:1}56%{fill-opacity:.9}}")
    glass = poly_d([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)])
    out.append(f'<path d="{glass}" fill="{T["amber_deep"]}"/><path class="lamp" d="{glass}" fill="{T["amber"]}"/>'
               + f'<path d="{poly_d([(wx0, wy1), (wx0, wy1 - 34), (wx1, wy1 - 34), (wx1, wy1)])}" fill="{T["amber_deep"]}" fill-opacity=".45"/>')
    d.once("breeze", "@keyframes breeze{0%,100%{transform:skewX(-1.6deg)}50%{transform:skewX(2deg)}}")
    rod = wy0 + 24
    out.append(f'<path d="M{wx0 + 8} {rod}H{wx1 - 8}" stroke="{T["wood_deep"]}" stroke-width="4.5" stroke-linecap="round"/>')
    for k, (lx, w, h, cloth, ink) in enumerate(((128, 44, 100, "#f4ead8", T["teal_deep"]), (180, 42, 88, "#c76f4c", "#f4ead8"), (230, 40, 96, "#8fb0a2", "#f4ead8"))):
        out.append(pivot(lx, rod, "", _linen(lx, rod, w, h, cloth, ink, k), style=f"animation:breeze {f(4.2 + 0.6 * k, 1)}s ease-in-out {f(-1.3 * k, 1)}s infinite"))
    out.append(_turning_block(d, T, 316, wy1 - 28, 40))
    # a cat asleep on the sill, its tail still busy
    d.once("tailcat", ".tailcat{animation:tailcat 3s ease-in-out infinite}@keyframes tailcat{0%,60%,100%{transform:rotate(0)}70%{transform:rotate(-16deg)}80%{transform:rotate(6deg)}}")
    cat = "#2a2f45"
    out.append(pivot(236, wy1 - 4, "tailcat", f'<path d="M236 {wy1 - 5}Q256 {wy1 - 2} 258 {wy1 - 18}" stroke="{cat}" stroke-width="5.5" stroke-linecap="round"/>')
               + f'<path d="M188 {wy1}Q186 {wy1 - 24} 212 {wy1 - 25}Q240 {wy1 - 24} 241 {wy1}Z" fill="{cat}"/>'
               + f'<path d="M178 {wy1}Q174 {wy1 - 13} 180 {wy1 - 19}L181 {wy1 - 27}L188 {wy1 - 21}Q193 {wy1 - 22} 197 {wy1 - 20}L203 {wy1 - 26}L204 {wy1 - 16}Q207 {wy1 - 6} 200 {wy1}Z" fill="{cat}"/>'
               + f'<path d="M183 {wy1 - 10}q3 2.4 6 0M194 {wy1 - 10}q3 2.4 6 0" stroke="{T["amber"]}" stroke-width="1.5" stroke-linecap="round"/>')
    frame = "".join(f"M{f(x)} {wy0}V{wy1}" for x in (wx0, (wx0 + wx1) / 2 + 42, wx1)) + f"M{wx0 - 3} {wy0}H{wx1 + 3}"
    out.append(f'<path d="{frame}" stroke="{trim}" stroke-width="7"/><path d="{poly_d([(wx0 - 12, wy1 - 1), (wx1 + 12, wy1 - 1), (wx1 + 8, wy1 + 11), (wx0 - 8, wy1 + 11)])}" fill="{trim}"/>'
               + f'<path d="M{wx0 - 12} {wy1 - 1}Q{wx0 + 40} {wy1 - 9} 200 {wy1 - 2}T{wx1 + 12} {wy1 - 1}V{wy1 + 3}H{wx0 - 12}Z" fill="{T["snow"]}"/>')
    # the door, with a sign that swings
    door = poly_d([(394, 200), (456, 200), (456, ground), (394, ground)])
    out.append(f'<path d="{poly_d([(387, 193), (463, 193), (463, ground), (387, ground)])}" fill="{trim}"/><path d="{door}" fill="{T["wood"]}"/>'
               + f'<path d="{poly_d([(403, 212), (447, 212), (447, 300), (403, 300)])}" fill="{T["amber"]}"/><path d="M425 212V300M403 256H447" stroke="{T["wood"]}" stroke-width="4"/><circle cx="449" cy="322" r="3.4" fill="{T["mustard"]}"/>')
    d.once("swing", ".swing{animation:swing 3.4s ease-in-out infinite}@keyframes swing{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}")
    label = poly_d([(400, 238), (450, 238), (450, 261), (400, 261)])
    out.append(pivot(425, 222, "swing", f'<path d="M425 222L406 239M425 222L444 239" stroke="{T["ink"]}" stroke-width="1.6"/>' + paper.cast(label, 1)
                     + f'<path d="{label}" fill="{T["snow"]}"/>' + sans(700).text(d, "OPEN", 425, 255, 15.5, wall_deep, anchor="middle", tracking=0.06)))
    # a striped awning under a load of snow; now and then a lump slides off
    n, ax0, ax1 = 12, x0 + 12, x1 - 12
    step = (ax1 - ax0) / n
    stripes = {0: [], 1: []}
    for k in range(n):
        a, b = ax0 + step * k, ax0 + step * (k + 1)
        stripes[k % 2].append(f"M{f(a + (240 - a) * 0.05)} 152L{f(b + (240 - b) * 0.05)} 152L{f(b)} 186A{f(step / 2)} {f(step / 2)} 0 0 1 {f(a)} 186Z")
    hood = poly_d([(ax0 + 8, 152), (ax1 - 12, 152), (ax1, 186), (ax1, 196), (ax0, 196), (ax0, 186)])
    load = paper.ridge([(ax0 + 2, 158), (ax0 + 40, 142), (200, 146), (290, 139), (380, 145), (ax1 - 26, 141), (ax1 - 6, 158)], rng, 9, 1)
    d.once("slide", ".slide{opacity:0;animation:slide 9s ease-in infinite}@keyframes slide{0%,58%{transform:translate(0,0);opacity:0}59%{transform:translate(0,0);opacity:1}66%{transform:translate(-3px,30px)}"
                    "78%{transform:translate(-5px,226px);opacity:1}79%,100%{transform:translate(-5px,226px);opacity:0}}")
    out.append(f'<path class="slide" d="M{ax0 + 40} 168q12 -13 30 -6q16 -4 20 8q-8 11 -26 9q-18 3 -24 -11z" fill="{T["snow"]}"/>'
               + paper.cast(hood, 2, strength=0.8) + f'<path d="{"".join(stripes[0])}" fill="{T["mustard"]}"/><path d="{"".join(stripes[1])}" fill="{trim}"/>'
               + f'<path d="{poly_d(load + [(ax1 - 4, 166), (400, 160), (330, 168), (250, 161), (180, 169), (ax0 + 30, 162), (ax0 + 2, 167)])}" fill="{T["snow"]}"/>')
    # street lamp
    out.append(f'<path d="{paper.circle_d(44, 176, 44)}" fill="{T["amber"]}" fill-opacity=".1"/><path d="{paper.circle_d(44, 176, 29)}" fill="{T["amber"]}" fill-opacity=".16"/>'
               + f'<path d="M44 {ground + 6}V196" stroke="#1b2433" stroke-width="6"/><path d="{poly_d([(31, 160), (57, 160), (52, 194), (36, 194)])}" fill="{T["amber"]}"/>'
               + f'<path d="{poly_d([(27, 161), (61, 161), (52, 148), (36, 148)])}" fill="#1b2433"/><path d="M29 158Q32 144 44 141Q57 144 60 158Q50 152 44 155T29 158Z" fill="{T["snow"]}"/>')
    street = paper.ridge([(-20, 388), (120, 394), (260, 386), (420, 393), (across + 40, 384)], rng, 11, 1.2)
    street = paper.layer(street, across + 100, SHOP_H, T["snow_cool"], depth=2, lip=0.6, corner=0 if side else 24)
    light = (f'<path d="{poly_d([(wx0, ground + 6), (wx1, ground + 6), (wx1 + 34, SHOP_H - 4), (wx0 - 20, SHOP_H - 4)])}{poly_d([(400, ground + 6), (450, ground + 6), (474, SHOP_H - 4), (404, SHOP_H - 4)])}" fill="{T["amber"]}" fill-opacity=".34"/>')
    return sky + here(out) + street + here([light]) + paper.snowfall(d, (0, 0, across, SHOP_H - 6), 34, T["snow"], size=(1.3, 2.8), speed=32)


SCENES = {
    "lighthouse": (lighthouse, "a lighthouse sweeps its beam over paper boats folded from bills and catches one bill that sails twice."),
    "snowflakes": (snowflakes, "paper snowflakes, every one different, until a magnifier finds three identical copies tied together by red string."),
    "satellite": (satellite, "a satellite scans a mountain made of paper contour layers and marks haze, fire and sun, while a town beside it grows."),
    "sled": (sled, "Grace pulls a sled of rules along a ridge and drops one to each igloo below; two wake up fine, and she spots the one whose rule got lost."),
    "shop": (shop, "a linen shop on a snowy night: printed cloths in the lit window, a block turning on a stand and a sleeping cat."),
}
