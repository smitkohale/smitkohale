"""Section headings: the title cut from ice with snow on its letters, standing in a snowdrift, and
beside it a small scene of its own. They lie straight on the page, without a background, so each
is drawn once for dark pages and once for light ones.

`heading` refuses (ValueError) a title that would run into its scene.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable

from . import paper
from .card_scenes import snowflake_d
from .fit import fit
from .penguin import penguin
from .scenery import cabin
from .snowcap import snow_letters
from .svg import Doc, f, keyframes, mix, pivot, poly_d
from .travel import evenly, facing
from .typeset import display

W, H = 600, 124
SIZE, BASE, LEFT = 56, 103, 4       # the title: its size, baseline and left edge
FLOOR = 102.0                       # things stand here; the drift's edge covers their feet

# the words: their face, and the deeper sheet behind it
LETTERS = {"dark": ("#bfe4f3", "#3d8fb0"), "light": ("#1f6587", "#a9cbe0")}


def _palette(T: dict, mode: str) -> dict:
    """The theme's colours, moved where they would vanish into the page."""
    if mode == "dark":
        return dict(T, pine="#1d5660", pine_light="#2f7d87", drift=T["snow"], under=T["snow_mid"], line=T["snow_far"], coat="#5470a3")
    return dict(T, snow="#e6eff9", snow_cool="#d6e3f1", snow_mid="#a9c3de", drift="#dbe7f4", under="#a9c3de", line=T["ink_soft"], coat="#22304d")


def _drift(T: dict, rng: random.Random) -> str:
    """The bank of snow everything stands in."""
    top = paper.ridge([(0, 112), (9, 104), (36, 99.5), (130, 97.5), (262, 99), (380, 97), (490, 98.5), (566, 102), (W, 111)], rng, 11, 0.8)
    under = paper.ridge([(W, 111), (552, 116), (400, 119), (210, 118), (50, 116.5), (0, 112)], rng, 14, 0.8)
    body = poly_d(top + under)
    return (f'<path d="{body}" transform="translate(0 3.4)" fill="{T["under"]}"/><path d="{body}" fill="{T["drift"]}"/>')


def _heaps(T: dict, rng: random.Random, title: str) -> str:
    """Little heaps of snow against the letters' feet, leaving out letters that reach below the line."""
    face = display()
    low = "gjpqy"
    white, edge = [], []
    for i, ch in enumerate(title):
        if ch in " " + low or (i % 2 and rng.random() < 0.45):
            continue
        spill = 0 if any(c in low for c in title[max(0, i - 1):i + 2]) else 5
        x0 = max(10.0, LEFT + face.width(title[:i], SIZE) - spill)
        x1 = LEFT + face.width(title[:i + 1], SIZE) + spill
        n, high = 7, rng.uniform(4.5, 8)
        crest = [(x0 + (x1 - x0) * k / n, BASE + 3 - high * math.sin(math.pi * k / n) ** 0.8 * rng.uniform(0.8, 1.1)) for k in range(n + 1)]
        white.append(poly_d(crest + [(x1 - 2, BASE + 5), (x0 + 2, BASE + 5)]))
        edge.append(poly_d(crest[1:-1]))            # a shaded rim, but not out along the flat ends
    return (f'<path d="{"".join(edge)}" transform="translate(0 -1.3)" fill="{T["under"]}"/>'
            f'<path d="{"".join(white)}" fill="{T["drift"]}"/>')


# ----- About me: a cabin, and someone comes out to say hello ------------------------------------------


def _cabin(d: Doc, T: dict) -> str:
    loop, home, spot = 11.0, 474.0, 392.0
    at = lambda x, up=0.0, face=1: f"transform:translate({f(x)}px,{f(FLOOR - up)}px) scale({f(0.94 * face, 3)},.94)"
    d.style(f".guest{{{at(spot)};animation:guest {f(loop)}s ease-in-out infinite}}"
            + keyframes("guest", loop, [(0, at(home)), (0.6, at(home)), (2.7, at(spot)), (3.2, at(spot)), (3.42, at(spot, 11)), (3.64, at(spot)), (3.84, at(spot, 9)),
                                        (4.04, at(spot)), (6.6, at(spot)), (6.66, at(spot, 0, -1)), (8.8, at(home, 0, -1)), (loop, at(home, 0, -1))])
            + ".waddle{animation:waddle .5s ease-in-out infinite}@keyframes waddle{0%,100%{transform:rotate(-4.5deg)}50%{transform:rotate(4.5deg)}}")
    guest = f'<g class="guest"><g class="waddle">{penguin(d, T, coat=T["coat"], feet=True, flippers="wave")}</g></g>'
    return (paper.pine(d, T, 318, FLOOR, 44, jitter=0.4) + paper.pine(d, T, 344, FLOOR + 1, 68, jitter=0.4) + guest
            + cabin(d, T, 490, FLOOR, 96, rise=22)
            + paper.pine(d, T, 566, FLOOR, 62, jitter=0.4) + paper.pine(d, T, 586, FLOOR + 1, 38, jitter=0.4))


# ----- Experience: up the mountain, step by step ------------------------------------------------------


SUMMIT = (500.0, 37.0)
LIT = [SUMMIT, (480, 48), (461, 62), (442, 69), (420, 86), (398, 90), (374, 104)]
SHADE = [SUMMIT, (513, 51), (531, 58), (547, 78), (567, 87), (592, 104)]
CREASE = [SUMMIT, (495, 53), (509, 67), (498, 84), (514, 104)]
ROUTE = [(332, 101), (372, 101), (412, 97), (452, 95), (486, 91), (470, 85), (443, 81), (470, 75), (494, 69), (478, 62), (482, 54), (492, 44), (493, 40)]


def _climber(T: dict) -> str:
    """Heading right, feet on (0, 0)."""
    ink = "#22304d"
    return (f'<path d="M-3.4 0L0 -9L4.4 0" stroke="{ink}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-11 -21L-4 -23L-2 -11L-9.5 -10Z" fill="{T["teal"]}"/>'
            f'<path d="M0 -10L2.6 -19.5" stroke="{T["mustard"]}" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M3 -18L10.5 -13.5" stroke="{T["mustard_deep"]}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="M10.5 -17L12.5 0" stroke="{ink}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<circle cx="4" cy="-27" r="4.5" fill="#f0c9a6"/><path d="M-0.8 -27.6A4.8 4.8 0 0 1 8.7 -28.6L9 -27L-0.8 -25.8Z" fill="{T["teal_deep"]}"/>'
            f'<circle cx="3" cy="-32.6" r="2" fill="{T["snow"]}"/>')


def _climb(d: Doc, T: dict) -> str:
    loop, starts, arrives = 15.0, 0.4, 9.0
    lit, shade = mix(T["peaks_near"][0], T["snow_far"], 0.45), mix(T["peaks_near"][1], T["snow_far"], 0.18)
    outline = poly_d(LIT[::-1] + SHADE[1:])
    cap_lit = [SUMMIT, (480, 48), (461, 62), (467, 64), (472, 71), (479, 60), (486, 68), (492, 57), (495, 53)]
    cap_shade = [SUMMIT, (513, 51), (524, 55), (519, 60), (513, 69), (508, 61), (502, 65), (495, 53)]
    mountain = (paper.cast(outline, 1) + f'<path d="{outline}" fill="{lit}"/><path d="{poly_d(SHADE + CREASE[:0:-1])}" fill="{shade}"/>'
                f'<path d="{poly_d([(442, 69), (420, 86), (452, 90), (440, 104), (474, 104), (462, 82)])}" fill="{mix(lit, shade, 0.45)}"/>'
                f'<path d="{poly_d(cap_lit)}" fill="{T["snow"]}"/><path d="{poly_d(cap_shade)}" fill="{T["snow_mid"]}"/>')

    n = 40
    way = facing(ROUTE, n)
    end = way[-1].split(" scale")[0] + " scale(1,1)"
    gone = lambda css: css.split(" scale")[0] + " scale(0,0)"
    x, y = ROUTE[-1]
    up = lambda h: f"transform:translate({f(x)}px,{f(y - h)}px) scale(1,1)"
    down = [f"transform:translate({f(px)}px,{f(py + 1)}px) scale(1,1)" for px, py in SHADE[1:]]
    slide = [(13.0 + 0.24 * k, css) for k, css in enumerate(down)]
    cheers = [(arrives + 0.7 + 0.5 * k, up(0 if k % 2 == 0 else 8)) for k in range(5)]
    d.style(f".climber{{{end};animation:climber {f(loop)}s linear infinite}}"
            + keyframes("climber", loop, [(0, gone(way[0])), (starts, way[0])] + [(starts + (arrives - starts) * k / n, css) for k, css in enumerate(way)][1:-1]
                        + [(arrives, end)] + cheers + [(12.7, end)] + slide + [(slide[-1][0] + 0.2, gone(down[-1])), (loop, gone(down[-1]))])
            + ".trudge{animation:trudge .56s ease-in-out infinite}@keyframes trudge{0%,100%{transform:translateY(0) rotate(-2deg)}50%{transform:translateY(-1.6px) rotate(3deg)}}"
            # each footprint shows as the climber passes and is snowed in later
            + ".print{animation:print " + f(loop) + "s linear infinite}@keyframes print{0%{opacity:0}1%{opacity:1}42%{opacity:1}56%{opacity:0}100%{opacity:0}}"
            + f".flag{{animation:flag {f(loop)}s ease-out infinite}}"
            + keyframes("flag", loop, [(0, "transform:scaleY(0)"), (arrives + 0.1, "transform:scaleY(0)"), (arrives + 0.5, "transform:scaleY(1.12)"),
                                       (arrives + 0.7, "transform:scaleY(1)"), (loop - 0.6, "transform:scaleY(1)"), (loop - 0.2, "transform:scaleY(0)"), (loop, "transform:scaleY(0)")])
            + ".wave{animation:wave 1.3s ease-in-out infinite}@keyframes wave{0%,100%{transform:skewY(-7deg)}50%{transform:skewY(8deg)}}")
    steps = evenly(ROUTE, 30)
    prints = "".join(f'<path class="print" style="animation-delay:{f(starts + (arrives - starts) * k / 30 - loop)}s" '
                     f'd="M{f(px - 2.4, 1)} {f(py + (0.4 if k % 2 else 2.4), 1)}h3.6" stroke="{T["cream"] if py < 98 else T["line"]}" stroke-width="2.3" stroke-linecap="round"/>'
                     for k, (px, py) in enumerate(steps) if 0 < k < 29)
    fx, fy = 506.0, 41.0
    pole = (f'<path d="M{f(fx)} {f(fy)}V{f(fy - 36)}" stroke="{T["line"]}" stroke-width="2.6" stroke-linecap="round"/>'
            + pivot(fx, fy - 30, "wave", f'<path d="M{f(fx + 1)} {f(fy - 36)}L{f(fx + 30)} {f(fy - 29)}L{f(fx + 1)} {f(fy - 20)}Z" fill="{T["amber"]}"/>'))
    return (mountain + prints + pivot(fx, fy, "flag", pole)
            + f'<g class="climber"><g class="trudge">{_climber(T)}</g></g>')


# ----- Featured work: a snow globe that shows one project after another --------------------------------


GX, GY, GR = 488.0, 50.0, 42.0      # the glass
GROUND = 72.0                       # the snow inside
EACH = 4.0                          # seconds for each project


def _minis(d: Doc, T: dict) -> list[str]:
    """A tiny model for each project, bottom centre on (0, 0)."""
    cream, dark = T["cream"], T["wood_deep"]
    lighthouse = (f'<path d="M-5 -37L-32 -47V-24Z" fill="{T["amber"]}" fill-opacity=".45"/>'
                  f'<path d="{poly_d([(-8, 0), (-5, -33), (5, -33), (8, 0)])}" fill="{cream}"/>'
                  f'<path d="{poly_d([(-7.3, -8), (-6.7, -15), (6.7, -15), (7.3, -8)])}{poly_d([(-6, -22), (-5.4, -29), (5.4, -29), (6, -22)])}" fill="{T["teal_deep"]}"/>'
                  f'<path d="M-5 -41H5V-33H-5Z" fill="{T["amber"]}"/><path d="M-8 -41L0 -49L8 -41Z" fill="{T["teal_deep"]}"/>')
    flake = f'<path d="{snowflake_d(random.Random(4), 20)}" transform="translate(0 -23)" fill="{cream}" fill-rule="evenodd"/>'
    panel = lambda x: f'<path d="{poly_d([(x, -31), (x + 17, -31), (x + 17, -18), (x, -18)])}" fill="{T["aurora"][2]}"/><path d="M{f(x + 5.7)} -31V-18M{f(x + 11.4)} -31V-18" stroke="{cream}" stroke-width="1"/>'
    satellite = (f'<g transform="rotate(-16 0 -24)"><path d="M-10 -24.5H10" stroke="{T["snow_mid"]}" stroke-width="2.4"/>{panel(-27)}{panel(10)}'
                 f'<path d="{poly_d([(-7, -33), (7, -33), (7, -16), (-7, -16)])}" fill="{T["amber"]}"/><path d="M-6 -14Q0 -8 6 -14Z" fill="{cream}"/></g>'
                 f'<path d="M-3 -5Q0 -3 3 -5M-7 -2Q0 2 7 -2" stroke="{T["aurora"][0]}" stroke-width="1.8" stroke-linecap="round"/>')
    sled = (f'<path d="M-23 -2H17Q25 -2 24 -11M-15 -2V-8M10 -2V-8" stroke="{dark}" stroke-width="3" stroke-linecap="round"/>'
            f'<path d="M-22 -11H19V-7H-22Z" fill="{T["wood"]}"/><path d="M-18 -31H-1V-11H-18Z" fill="{T["mustard"]}"/><path d="M2 -26H16V-11H2Z" fill="{T["teal"]}"/>'
            f'<path d="M-14.5 -26H-5M-14.5 -21.5H-5M-14.5 -17H-8M5 -21H13M5 -16.5H11" stroke="{cream}" stroke-width="1.7" stroke-linecap="round"/>')
    stripes = "".join(poly_d([(-22 + 11 * k, -22), (-16.5 + 11 * k, -22), (-14 + 9 * k, -32), (-18 + 9 * k, -32)]) for k in range(4))
    shop = (f'<path d="M-18 -24H18V0H-18Z" fill="{T["wood"]}"/><path d="M-13 -18H1V-5H-13Z" fill="{T["amber"]}"/><path d="M5 -18H13V0H5Z" fill="{dark}"/>'
            f'<path d="{poly_d([(-22, -22), (22, -22), (18, -32), (-18, -32)])}" fill="{cream}"/><path d="{stripes}" fill="{T["teal"]}"/>'
            f'<path d="M-20 -32Q-10 -40 0 -37Q12 -41 20 -32Z" fill="{T["snow_cool"]}"/>')
    return [lighthouse, flake, satellite, sled, shop]


def _globe(d: Doc, T: dict) -> str:
    minis = _minis(d, T)
    loop = EACH * len(minis)
    early = EACH - 0.35             # each shake begins a little before the change
    turn = lambda a: f"transform:rotate({a}deg)"
    size = lambda s: f"transform:scale({s})"
    d.style(f".mini{{{size(0)};animation:mini {f(loop)}s linear infinite}}.mini0{{{size(1)}}}"
            + keyframes("mini", loop, [(0, size(0)), (0.14, size(1.16)), (0.28, size(1)), (EACH - 0.08, size(1)), (EACH, size(0)), (loop, size(0))])
            + f".globe{{animation:globe {f(EACH)}s ease-in-out {f(-early)}s infinite}}"
            + keyframes("globe", EACH, [(0, turn(0)), (0.1, turn(-6)), (0.24, turn(6)), (0.38, turn(-5)), (0.52, turn(4)), (0.66, turn(-2)), (0.8, turn(0)), (EACH, turn(0))])
            # the snow whirls up at the shake and settles
            + "".join(f".whirl{k}{{animation:whirl{k} {f(EACH)}s cubic-bezier(.08,.6,.3,1) {f(-early)}s infinite}}@keyframes whirl{k}{{to{{transform:rotate({a}deg)}}}}"
                      for k, a in ((0, 720), (1, -360))))
    rng = d.rng
    # inside the glass, away from its rim
    spots = [(rng.uniform(0, 2 * math.pi), GR * 0.86 * math.sqrt(rng.random())) for _ in range(40)]
    flakes = ["".join(f"M{f(r * math.cos(a), 1)} {f(r * math.sin(a), 1)}l1.5 1.5-1.5 1.5-1.5-1.5z" for a, r in spots[k::2]) for k in range(2)]
    models = "".join(pivot(GX, GROUND, f"mini mini{i}", f'<g transform="translate({f(GX)} {f(GROUND)})">{m}</g>', style=f"animation-delay:{f(EACH * i - loop)}s" if i else "")
                     for i, m in enumerate(minis))
    half = math.sqrt(GR ** 2 - (GROUND - 4 - GY) ** 2)
    y = GROUND - 4
    snow = f"M{f(GX - half)} {f(y)}Q{f(GX - half * 0.45)} {f(y - 6)} {f(GX)} {f(y - 1)}T{f(GX + half)} {f(y)}A{f(GR)} {f(GR)} 0 0 1 {f(GX - half)} {f(y)}Z"
    ball = paper.circle_d(GX, GY, GR)
    base = [(GX - 31, 84), (GX + 31, 84), (GX + 40, FLOOR + 2), (GX - 40, FLOOR + 2)]
    whole = (paper.cast(ball + poly_d(base), 1)
             + f'<path d="{ball}" fill="{T["sky"][2]}"/>'
             f'<path d="M{f(GX - 38)} 34Q{f(GX - 16)} 22 {f(GX + 4)} 31T{f(GX + 39)} 35L{f(GX + 41)} 45Q{f(GX + 20)} 50 {f(GX)} 42T{f(GX - 41)} 46Z" fill="{T["aurora"][1]}" fill-opacity=".3"/>'
             f'<path d="{snow}" fill="{T["snow"]}"/>{models}'
             + "".join(pivot(0, 0, f"whirl{k}", f'<path d="{p}" fill="#ffffff"/>').replace('translate(0 0)', f'translate({f(GX)} {f(GY)})', 1) for k, p in enumerate(flakes))
             + f'<circle cx="{f(GX)}" cy="{f(GY)}" r="{f(GR)}" stroke="{T["snow_mid"]}" stroke-width="2.6"/>'
             f'<path d="M{f(GX - 32)} {f(GY - 8)}A33 33 0 0 1 {f(GX - 12)} {f(GY - 31)}" stroke="#ffffff" stroke-opacity=".75" stroke-width="4" stroke-linecap="round"/>'
             f'<path d="{poly_d(base)}" fill="{T["wood"]}"/><path d="{poly_d([(GX - 31, 84), (GX + 31, 84), (GX + 33, 88.5), (GX - 33, 88.5)])}" fill="{mix(T["wood"], "#ffffff", 0.22)}"/>'
             f'<path d="{poly_d([(GX - 13, 91), (GX + 13, 91), (GX + 13.5, 97), (GX - 13.5, 97)])}" fill="{T["amber"]}"/>')
    trees = paper.pine(d, T, 416, FLOOR + 1, 34, jitter=0.4) + paper.pine(d, T, 566, FLOOR, 46, jitter=0.4) + paper.pine(d, T, 586, FLOOR + 1, 30, jitter=0.4)
    return trees + pivot(GX, FLOOR, "globe", whole)


# ----- Toolkit: a cable car, on its way to the trail map ----------------------------------------------


STATIONS, CABLE = (272.0, 552.0), 37.0


def _car(d: Doc, T: dict, color: str, rider: bool) -> str:
    """A cabin hanging from the cable at (0, 0)."""
    body = [(-22, 14), (22, 14), (24, 20), (22, 42), (-22, 42), (-24, 20)]
    inside = f'<path d="M-18 18H18V33H-18Z" fill="{T["sky"][1]}"/>'
    who = f'<g transform="translate(3 43) scale(.62)">{penguin(d, T, scarf=(T["mustard"], T["mustard_deep"]))}</g>' if rider else ""
    return (f'<path d="M-7 0H7M0 0V13" stroke="{T["line"]}" stroke-width="3" stroke-linecap="round"/>'
            + paper.cast(poly_d(body), 1) + inside + who
            + f'<path d="{poly_d(body)}M-17 19V32H-2V19ZM2 19V32H17V19Z" fill="{color}" fill-rule="evenodd"/>'
            f'<path d="{poly_d([(-23, 35), (23, 35), (22, 42), (-22, 42)])}" fill="{mix(color, paper.INK, 0.28)}"/>'
            f'<path d="M-23 15Q-12 7 0 9.5Q13 6 23 15Q10 17 0 15.5Q-12 18 -23 15Z" fill="{T["snow"]}"/>')


def _cable_car(d: Doc, T: dict) -> str:
    a, b = STATIONS
    ride, stop = 8.0, 1.6
    loop = 2 * (ride + stop)
    x = lambda v: f"transform:translateX({f(v)}px)"
    d.style("".join(f".car{k}{{{x(rest)};animation:car{k} {f(loop)}s ease-in-out {f(-loop * 0.21 * k)}s infinite}}"
                    + keyframes(f"car{k}", loop, [(0, x(p)), (stop / 2, x(p)), (stop / 2 + ride, x(q)), (stop * 1.5 + ride, x(q)), (loop - stop / 2, x(p)), (loop, x(p))])
                    for k, p, q, rest in ((0, a, b, a + 96), (1, b, a, a + 196)))
            + ".swing{animation:swing 2.6s ease-in-out infinite}@keyframes swing{0%,100%{transform:rotate(-3.5deg)}50%{transform:rotate(3.5deg)}}")
    car = lambda k, y, color, rider: (f'<g class="car{k}"><g transform="translate(0 {f(y)})"><g class="swing" style="animation-delay:{f(-1.1 * k)}s">'
                                      f'{_car(d, T, color, rider)}</g></g></g>')

    def station(sx):
        body = poly_d([(sx - 31, FLOOR), (sx - 31, 38), (sx, 19), (sx + 31, 38), (sx + 31, FLOOR)])
        planks = "".join(f"M{f(sx - 31 + 10.3 * i)} 40V{f(FLOOR)}" for i in range(1, 6))
        roof = [(sx - 42, 46), (sx - 38, 36), (sx - 4, 9), (sx + 5, 9), (sx + 38, 36), (sx + 42, 46), (sx + 27, 40), (sx, 20), (sx - 28, 40)]
        return (paper.cast(body, 1) + f'<path d="{body}" fill="{T["wood"]}"/><path d="{planks}" stroke="{T["wood_deep"]}" stroke-width="1.8"/>'
                f'<path d="M{f(sx - 9)} {f(FLOOR)}V72H{f(sx + 9)}V{f(FLOOR)}Z" fill="{T["wood_deep"]}"/>'
                f'<path d="M{f(sx - 9)} 48H{f(sx + 9)}V62H{f(sx - 9)}Z" fill="{T["amber"]}"/><path d="M{f(sx)} 48V62" stroke="{T["wood_deep"]}" stroke-width="2"/>'
                f'<path d="{poly_d(roof)}" fill="{T["snow"]}"/>')

    mid = (a + b) / 2
    pylon = (f'<path d="M{f(mid)} {f(FLOOR)}V{f(CABLE - 10)}M{f(mid - 11)} {f(CABLE - 5)}H{f(mid + 11)}" stroke="{T["line"]}" stroke-width="4" stroke-linecap="round"/>'
             f'<path d="M{f(mid - 12)} {f(CABLE - 7)}q12 -7 24 0z" fill="{T["snow"]}"/>')
    trees = "".join(paper.pine(d, T, tx, FLOOR + dy, h, jitter=0.4) for tx, dy, h in ((336, 0, 40), (358, 1, 28), (378, 0, 46), (446, 1, 32), (466, 0, 50), (490, 1, 34)))
    wires = f'<path d="M{f(a)} {f(CABLE - 5)}H{f(b)}M{f(a)} {f(CABLE)}H{f(b)}" stroke="{T["line"]}" stroke-width="1.8"/>'
    return (wires + car(1, CABLE - 5, T["runs"][1], False) + pylon + trees + car(0, CABLE, T["mustard"], True) + station(a) + station(b))


# ----- Certifications: first place --------------------------------------------------------------------


def _podium(d: Doc, T: dict) -> str:
    hop = lambda y: f"transform:translateY({f(y)}px)"
    d.style(".champ{animation:champ 2.4s ease-in-out infinite}"
            + keyframes("champ", 2.4, [(0, hop(0)), (0.22, hop(-11)), (0.44, hop(0)), (0.62, hop(-7)), (0.8, hop(0)), (2.4, hop(0))])
            + ".fan{animation:fan .72s ease-in-out infinite}@keyframes fan{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
            + ".bit{transform-box:fill-box;transform-origin:center;animation:bit 3.6s linear infinite}"
              "@keyframes bit{from{transform:translateY(var(--from)) rotate(0)}to{transform:translateY(var(--to)) rotate(540deg)}}")
    blocks = []
    for x0, x1, top, place in ((436, 483, 73, "2"), (531, 578, 81, "3"), (483, 531, 58, "1")):
        body = poly_d([(x0, FLOOR + 2), (x0, top), (x1, top), (x1, FLOOR + 2)])
        lip = [(x0 - 3, top + 2), (x0 - 1, top - 3), ((x0 + x1) / 2, top - 5), (x1 + 1, top - 3), (x1 + 3, top + 2), (x1 - 9, top + 5), ((x0 + x1) / 2 + 3, top + 2), (x0 + 11, top + 5.5)]
        size = {"1": 27, "2": 21, "3": 16}[place]
        blocks.append(paper.cast(body, 1) + f'<path d="{body}" fill="{T["ice"]}"/><path d="{poly_d([(x1 - 9, FLOOR + 2), (x1 - 9, top), (x1, top), (x1, FLOOR + 2)])}" fill="{T["ice_deep"]}"/>'
                      f'<path d="{poly_d(lip)}" fill="{T["snow"]}"/>'
                      + display().text(d, place, (x0 + x1) / 2 - 3, (top + FLOOR) / 2 + size * 0.36 + 1, size, "#ffffff", anchor="middle"))
    medal = (f'<path d="M-9.5 -21L-6.5 -12L-1.5 -20" stroke="{T["runs"][1]}" stroke-width="2.6"/><circle cx="-6.2" cy="-9.6" r="5.4" fill="{T["amber"]}"/>'
             f'<circle cx="-6.2" cy="-9.6" r="3" fill="{T["amber_deep"]}"/>')
    champ = pivot(507, 56, "champ", f'<g transform="translate(507 56) scale(1.02)">{penguin(d, T, coat=T["coat"], feet=True, flippers="wave")}{medal}</g>')
    grey = mix(T["coat"], "#ffffff", 0.32)
    fan = lambda x, delay, face, scarf: (f'<g transform="translate({x} {f(FLOOR - 3)}) scale({f(-0.7 * face)} .7)"><g class="fan" style="animation-delay:{delay}s">'
                                         f'{penguin(d, T, coat=grey, scarf=scarf, feet=True, flippers="wave")}</g></g>')
    fans = fan(376, -0.2, 1, (T["mustard"], T["mustard_deep"])) + fan(408, -0.55, 1, (T["aurora"][2], T["runs"][1]))
    rng = d.rng
    colours = (T["amber"], T["teal"], T["aurora"][2], T["mustard"], T["ice_light"])
    bits = []
    for k in range(20):
        x, y = 372 + 11.2 * k + rng.uniform(-6, 6), rng.uniform(6, 92)
        bits.append(f'<path class="bit" style="--from:{f(-y - 8)}px;--to:{f(104 - y)}px;animation-delay:{f(-3.6 * ((k * 0.618) % 1))}s;animation-duration:{f(rng.uniform(3, 4.6), 1)}s" '
                    f'd="M{f(x, 1)} {f(y, 1)}l5.4 1.4-1.2 3.8-5.4-1.4z" fill="{colours[k % 5]}"/>')
    return "".join(blocks) + champ + fans + "".join(bits)


@dataclass(frozen=True)
class Scene:
    draw: Callable[[Doc, dict], str]
    left: float                     # where the scene begins: the title must end before it
    story: str


SCENES = {
    "cabin": Scene(_cabin, 296, "A log cabin with smoke rising from its chimney; a penguin waddles out to wave hello."),
    "climb": Scene(_climb, 318, "A climber leaves footprints up a snowy mountain, plants a flag on the summit and slides down the other side."),
    "globe": Scene(_globe, 398, "A snow globe. Every few seconds it shakes, and a small model of another project appears in the snow."),
    "cable car": Scene(_cable_car, 228, "Two cable cars travel between two snowy stations, one with a penguin on board."),
    "podium": Scene(_podium, 352, "A penguin with a medal hops on the top step of a podium while two others cheer and confetti falls."),
}


def heading(T: dict, title: str, mode: str, scene: str) -> str:
    """The heading `title` for a "dark" or a "light" page, with the scene of that name beside it."""
    if scene not in SCENES:
        raise ValueError(f"heading {title!r}: no scene called {scene!r}; there are {', '.join(sorted(SCENES))}")
    what = SCENES[scene]
    face = display()
    fit(f"heading {title!r}", "the title", LEFT + face.width(title, SIZE), what.left)
    P = _palette(T, mode)
    front, side = LETTERS[mode]
    d = Doc(W, H, title, what.story, seed=sum(map(ord, title)))
    drawing = what.draw(d, P)
    d.add(drawing, _drift(P, d.rng),
          face.text(d, title, LEFT + 2.4, BASE + 3, SIZE, side), face.text(d, title, LEFT, BASE, SIZE, front),
          _heaps(P, d.rng, title),
          snow_letters(d, face, title, LEFT, BASE, SIZE, P["snow"], P["snow_mid"], fall=True, start=0.2, step=0.07))
    return d.render()
