"""The scenes beside the section headings: small stories on one bank of snow, from the end of the title to
the right edge of the page.

Each function returns two pieces of markup: what stands next to the title, and the rest. A narrow screen
shows only the rest, because the title is drawn larger there (see headings.py).
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Callable

from . import paper
from .card_scenes import snowflake_d
from .penguin import penguin
from .scenery import cabin
from .svg import Doc, f, keyframes, mix, pivot, poly_d
from .travel import evenly, facing
from .typeset import display

W, H = 846, 124
FLOOR = 102.0                       # things stand here; the edge of the snow covers their feet
SNOW = [(0, 112), (9, 104), (36, 99.5), (130, 97.5), (262, 99), (390, 97), (520, 98.5), (650, 97), (740, 98.5), (808, 99), (835, 103), (W, 112)]
FRAMES = "#22304d"                  # dark lines on people and snowmen


def _foot(x: float) -> float:
    """Where something at x stands: deep enough for the snow to cover its foot."""
    return max(FLOOR, paper.height_at(SNOW, x) + 3)


def _pines(d: Doc, T: dict, *trees) -> str:
    """Pines as (x, height), every other one a little lower, so that they don't stand in a row."""
    return "".join(paper.pine(d, T, x, _foot(x) + (k % 2), h, jitter=0.4) for k, (x, h) in enumerate(trees))


def _cloud_d(x: float, y: float, k: float) -> str:
    """A paper cloud with a flat bottom, its left end on (x, y)."""
    arc = lambda r, dx, dy: f"a{f(r * k)} {f(r * k)} 0 0 1 {f(dx * k)} {f(dy * k)}"
    return f"M{f(x)} {f(y)}{arc(7, 5, -11)}{arc(12, 21, -5)}{arc(9, 16, 6)}{arc(6.5, 6, 10)}Z"


# ----- About me: a cabin, and someone comes out to say hello ------------------------------------------


def _snowman(d: Doc, T: dict, x: float, loop: float, lifts: float, lowers: float) -> str:
    """He wears glasses, holds a chart, and lifts his hat between these two moments of the loop."""
    hat = lambda dx, dy, a: f"transform:translate({dx}px,{dy}px) rotate({a}deg)"
    down, up = hat(0, 0, 0), hat(4, -9, 13)
    d.style(f".hat{{{up};animation:hat {f(loop)}s ease-in-out infinite}}"
            + keyframes("hat", loop, [(0, down), (lifts, down), (lifts + 0.35, up), (lowers - 0.35, up), (lowers, down), (loop, down)]))

    def ball(cy, r):    # lit from the left; the crescent on its right lies in shade
        a, b = math.radians(-58), math.radians(122)
        (ax, ay), (bx, by) = ((r * math.cos(t), cy + r * math.sin(t)) for t in (a, b))
        return (f'<path d="{paper.circle_d(0, cy, r)}" fill="{T["snow"]}"/>'
                f'<path d="M{f(ax)} {f(ay)}A{f(r)} {f(r)} 0 0 1 {f(bx)} {f(by)}A{f(r * 1.07)} {f(r * 1.07)} 0 0 0 {f(ax)} {f(ay)}Z" fill="{T["snow_mid"]}"/>')

    stick = lambda path, w=2.2: f'<path d="{path}" stroke="{T["twig"]}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    chart = (paper.cast(poly_d([(-39, -52), (-22, -54.5), (-20, -41), (-37, -38.5)]), 1)
             + f'<path d="{poly_d([(-39, -52), (-22, -54.5), (-20, -41), (-37, -38.5)])}" fill="{T["cream"]}"/>'
             + "".join(f'<path d="M{f(bx)} {f(by)}l{f(-tall * 0.15)} {f(-tall)}l3.1 -.4l{f(tall * 0.15)} {f(tall)}Z" fill="{c}"/>'
                       for bx, by, tall, c in ((-34.6, -40.6, 5, T["teal"]), (-30.1, -41.3, 8, T["amber_deep"]), (-25.6, -42, 10.5, T["aurora"][2]))))
    body = "".join(ball(cy, r) for cy, r in ((-14, 17), (-37.5, 12.4), (-55.5, 9.6)))
    outline = "".join(paper.circle_d(0, cy, r) for cy, r in ((-14, 17), (-37.5, 12.4), (-55.5, 9.6)))
    face = (f'<path d="M3.5 -54.5L17 -51.6L3.8 -50.6Z" fill="{T["amber_deep"]}"/>'
            f'<path d="M-3.6 -49.4Q0 -46.6 3.6 -48.6" stroke="{FRAMES}" stroke-width="1.3" stroke-linecap="round"/>'
            f'<path d="{paper.circle_d(-2.2, -56.6, 1.3)}{paper.circle_d(5.2, -56.6, 1.3)}{paper.circle_d(1, -36, 1.3)}{paper.circle_d(1.4, -30.5, 1.3)}" fill="{FRAMES}"/>'
            f'<path d="{paper.circle_d(-2.2, -56.6, 3.3)}{paper.circle_d(5.2, -56.6, 3.1)}M-5.4 -57L-9 -58" stroke="{FRAMES}" stroke-width="1.2" stroke-linecap="round"/>')
    scarf = (f'<path d="M-10 -48.5Q0 -43.4 10 -47.6L10.4 -43.4Q0 -38.8 -10.6 -44Z" fill="{T["mustard"]}"/>'
             f'<path d="M-7.6 -44L-2.8 -42.4L-5 -29.6L-10.4 -31Z" fill="{T["mustard_deep"]}"/>')
    top = (f'<path d="{poly_d([(-6.6, -64), (-6, -76.6), (6.4, -77), (6.8, -64)])}" fill="{FRAMES}"/><path d="{poly_d([(-6.6, -64.4), (-6.4, -67.8), (6.7, -67.8), (6.8, -64.4)])}" fill="{T["teal"]}"/>'
           f'<path d="{poly_d([(-11, -62.4), (-10.6, -65), (10.8, -65), (11.2, -62.4)])}" fill="{mix(FRAMES, "#ffffff", 0.12)}"/><path d="M-6 -76.6Q0 -81 6.4 -77Q3 -74.6 0 -75.4Q-4 -74.4 -6 -76.6Z" fill="{T["snow_cool"]}"/>')
    return (f'<g transform="translate({f(x)} {f(FLOOR)}) scale(.94)">' + paper.cast(outline, 1)
            + stick("M-10 -38L-22 -45M-17 -42L-18.6 -48") + chart
            + pivot(11, -40, "hat", stick("M7 -36L17 -50L10.6 -63.4M13.8 -56.6L18.4 -58"))
            + body + face + scarf + pivot(11, -40, "hat", top) + "</g>")


def _oranges(T: dict, x: float) -> str:
    """A crate of them on a sled: Smit comes from Nagpur, the Orange City."""
    peel, dark = "#f28c2b", "#cf6a17"
    fruit = "".join(f'<path d="{paper.circle_d(fx, fy, 4.4)}" fill="{peel}" stroke="{dark}" stroke-width=".9"/>'
                    for fy, row in ((-31.2, (-2.6, 4.6)), (-27, (-7, 0.4, 7.8)), (-22.6, (-10.6, -3.4, 4, 11.2))) for fx in row)
    shine = "".join(paper.circle_d(fx - 1.4, fy - 1.5, 1) for fy, row in ((-31.2, (-2.6, 4.6)), (-27, (-7, 0.4, 7.8))) for fx in row)
    leaves = "M-2.6 -35.4Q-1 -40 4 -39.4Q2.4 -35.4 -2.6 -35.4ZM7.8 -31.2Q11 -35 14.6 -33Q12 -30 7.8 -31.2Z"
    crate = poly_d([(-16, -21), (17, -21), (16, -7), (-15, -7)])
    return (f'<g transform="translate({f(x)} {f(FLOOR - 4.5)})">' + paper.cast(crate, 1) + fruit
            + f'<path d="{shine}" fill="#ffd08a"/><path d="{leaves}" fill="{T["pine_light"]}"/>'
            f'<path d="{crate}" fill="{T["wood_deep"]}"/>'
            f'<path d="M-16.6 -21.4H17.6L17.2 -17.4H-16.2ZM-16 -16H17L16.6 -12.2H-15.6ZM-15.5 -10.8H16.4L16 -7H-15.1Z" fill="{mix(T["wood"], "#ffffff", 0.2)}"/>'
            f'<path d="M-22 -1.5H17Q25 -1.5 24.4 -10M-14 -2V-6M14 -2V-6" stroke="{T["line"]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-20 -7.4H20V-4.4H-20Z" fill="{T["wood"]}"/></g>')


def _washing(d: Doc, T: dict, x0: float, x1: float, y: float) -> str:
    """Woollies drying in the wind."""
    d.style(".flap{animation:flap 2.4s ease-in-out infinite}@keyframes flap{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(9deg)}}")
    mid, half, sag = (x0 + x1) / 2, (x1 - x0) / 2, 11.0
    rope = lambda x: y + sag * (1 - ((x - mid) / half) ** 2)
    cream = T["cream"]
    mitten = "h7v7.6a3.5 3.6 0 0 1-7 0v-2.2l-2 1a1.8 1.8 0 0 1-1.6-3.2l3.6-1.8z"
    mittens = (f'<path d="M-8.6 3.6{mitten}M3.4 3.6{mitten}" fill="{T["mustard"]}"/><path d="M-9 0h7.8v3.8h-7.8zM3 0h7.8v3.8H3z" fill="{cream}"/>')
    jumper = (f'<path d="M-9 0L-3.6 0Q0 3.6 3.6 0L9 0L15.4 15.6L11 17.6L8 9.6V24H-8V9.6L-11 17.6L-15.4 15.6Z" fill="{T["teal"]}"/>'
              f'<path d="M-8 14.4l4 -4 4 4 4 -4 4 4" stroke="{cream}" stroke-width="2" stroke-linejoin="round"/><path d="M-8 21.4H8V24H-8Z" fill="{T["teal_deep"]}"/>')
    sock = (f'<path d="M-4.4 0H4.4V13.6L11 17.4A3.9 3.9 0 0 1 8.4 24.2L-1 21.4Q-4.4 20 -4.4 16Z" fill="{T["aurora"][2]}"/><path d="M-5 0H5V4H-5Z" fill="{cream}"/>'
            f'<path d="M7.6 15.4L11 17.4A3.9 3.9 0 0 1 8.4 24.2L5.4 23.3Z" fill="{cream}"/>')
    hung = "".join(pivot(x, rope(x), "flap", f'<g transform="translate({f(x)} {f(rope(x) - 0.6)})">{thing}</g>', style=f"animation-delay:{delay}s")
                   for x, thing, delay in ((x0 + 18, mittens, -0.2), (mid + 1, jumper, -1.1), (x1 - 18, sock, -0.6)))
    post = lambda x: (f'<path d="M{f(x)} {f(_foot(x))}V{f(y - 5)}" stroke="{T["wood"]}" stroke-width="4.4" stroke-linecap="round"/>'
                      f'<path d="M{f(x - 5)} {f(y - 4)}Q{f(x - 3.4)} {f(y - 9.6)} {f(x + 0.6)} {f(y - 9.2)}T{f(x + 5)} {f(y - 4)}Z" fill="{T["snow"]}"/>')
    return post(x0) + post(x1) + f'<path d="M{f(x0)} {f(y)}Q{f(mid)} {f(y + 2 * sag)} {f(x1)} {f(y)}" stroke="{T["line"]}" stroke-width="1.6"/>' + hung


def _cabin(d: Doc, T: dict) -> tuple[str, str]:
    loop, home, spot = 13.0, 612.0, 466.0
    there, back = 3.9, 8.0          # when the penguin arrives, and when it sets off home
    at = lambda x, up=0.0, face=1: f"transform:translate({f(x)}px,{f(FLOOR - up)}px) scale({f(0.94 * face, 3)},.94)"
    d.style(f".guest{{{at(spot)};animation:guest {f(loop)}s ease-in-out infinite}}"
            + keyframes("guest", loop, [(0, at(home)), (0.4, at(home) + ";animation-timing-function:linear"), (there, at(spot)), (there + 0.4, at(spot)), (there + 0.62, at(spot, 11)),
                                        (there + 0.84, at(spot)), (there + 1.04, at(spot, 9)), (there + 1.24, at(spot)), (back - 0.06, at(spot)),
                                        (back, at(spot, 0, -1) + ";animation-timing-function:linear"), (back + 3.5, at(home, 0, -1)), (loop, at(home, 0, -1))])
            + ".waddle{animation:waddle .5s ease-in-out infinite}@keyframes waddle{0%,100%{transform:rotate(-4.5deg)}50%{transform:rotate(4.5deg)}}")
    guest = f'<g class="guest"><g class="waddle">{penguin(d, T, coat=T["coat"], feet=True, flippers="wave")}</g></g>'
    return (_pines(d, T, (258, 46), (283, 72), (308, 40)),
            _pines(d, T, (346, 50), (364, 32), (536, 44), (556, 30)) + _snowman(d, T, 410, loop, there + 0.7, back - 0.9) + guest
            + cabin(d, T, 632, FLOOR, 97, rise=17) + _washing(d, T, 752, 834, 60) + _oranges(T, 714))


# ----- Experience: up the mountain, camp by camp ------------------------------------------------------


SUMMIT = (690.0, 36.0)
RIDGE = [(404, 104), (444, 92), (472, 80), (506, 77), (534, 75), (558, 67), (580, 56), (614, 52.5), (644, 50), (668, 46), SUMMIT]
SHADE = [SUMMIT, (704, 50), (724, 57), (742, 75), (766, 84), (800, 104)]
CREASE = [SUMMIT, (684, 54), (701, 68), (688, 85), (708, 104)]
CAMPS = [(490.0, 79.0), (598.0, 54.5)]              # one for each job so far
LEGS = [[(388, 101), (408, 101), (446, 90), (473, 79), CAMPS[0]],
        [CAMPS[0], (534, 74.5), (559, 66), (581, 55.5), CAMPS[1]],
        [CAMPS[1], (644, 49.5), (668, 45.5), (683, 38)]]


def _climber(T: dict) -> str:
    """Heading right, feet on (0, 0)."""
    return (f'<path d="M-3.4 0L0 -9L4.4 0" stroke="{T["trousers"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-11 -21L-4 -23L-2 -11L-9.5 -10Z" fill="{T["teal"]}"/>'
            f'<path d="M0 -10L2.6 -19.5" stroke="{T["mustard"]}" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M3 -18L10.5 -13.5" stroke="{T["mustard_deep"]}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="M10.5 -17L12.5 0" stroke="{T["trousers"]}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<circle cx="4" cy="-27" r="4.5" fill="#f0c9a6"/><path d="M-0.8 -27.6A4.8 4.8 0 0 1 8.7 -28.6L9 -27L-0.8 -25.8Z" fill="{T["teal_deep"]}"/>'
            f'<circle cx="3" cy="-32.6" r="2" fill="{T["snow"]}"/>')


def _tent(T: dict, x: float, y: float, colour: str) -> str:
    """A small tent with a lamp inside."""
    side = poly_d([(-16, 0), (0, -20), (16, 0)])
    return (f'<g transform="translate({f(x)} {f(y)})">' + paper.cast(side, 1, strength=0.55) + f'<path d="M-2.6 -23.4L1 -18M2.6 -23.4L-1 -18" stroke="{T["twig"]}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<path d="{side}" fill="{colour}"/><path d="M0 -20L16 0H8Z" fill="{mix(colour, paper.INK, 0.3)}"/><path d="M-6.4 0L-.6 -13.6L5.4 0Z" fill="{T["amber"]}"/>'
            f'<path d="M-4.6 -14.2L0 -20.6L4.8 -14Q2 -15.6 .4 -13.4Q-2 -15.8 -4.6 -14.2Z" fill="{T["snow"]}"/></g>')


def _climb(d: Doc, T: dict) -> tuple[str, str]:
    rng = d.rng
    lit, shade = mix(T["peaks_near"][0], T["snow_far"], 0.45), mix(T["peaks_near"][1], T["snow_far"], 0.18)

    # the mountain: a lit side with two shoulders, a side in shade, and snow all along the ridge
    outline = poly_d(RIDGE + SHADE[1:])
    snow, x = [], RIDGE[-1][0] - 4.0
    while x > RIDGE[0][0] + 22:
        deep = 4 + 7 * (len(snow) % 2) + rng.uniform(0, 3.5) + 15 * max(0.0, (x - 652) / 40) * (0.55 + 0.45 * (len(snow) % 2))
        snow.append((x, paper.height_at(RIDGE, x) + deep))
        x -= rng.uniform(7, 13)
    cap_shade = [SUMMIT, (704, 50), (715, 54), (712, 64), (705, 60), (699, 72), (694, 63), (686, 62), (684, 54)]
    folds = [[(506, 77), (486, 104), (534, 104), (523, 90)], [(614, 52.5), (585, 80), (596, 104), (640, 104), (622, 78)], [(668, 58), (650, 82), (662, 104), (688, 104), (676, 84)]]
    mountain = (paper.cast(outline, 1) + f'<path d="{outline}" fill="{lit}"/><path d="{poly_d(SHADE + CREASE[:0:-1])}" fill="{shade}"/>'
                f'<path d="{"".join(map(poly_d, folds))}" fill="{mix(lit, shade, 0.42)}"/>'
                f'<path d="{poly_d(RIDGE + [CREASE[1]] + snow)}" fill="{T["snow"]}"/><path d="{poly_d(cap_shade)}" fill="{T["snow_mid"]}"/>')

    def far(points, crease):    # paler, behind it
        top = max(range(len(points)), key=lambda i: -points[i][1])
        pale = [mix(c, T["haze"], 0.42) for c in (lit, shade)]
        cap = [points[top - 1], points[top], points[top + 1], (points[top + 1][0] - 5, points[top + 1][1] + 7), (points[top][0] + 1, points[top][1] + 9), (points[top - 1][0] + 6, points[top - 1][1] + 8)]
        return (f'<path d="{poly_d(points)}" fill="{pale[0]}"/><path d="{poly_d(points[top:] + crease)}" fill="{pale[1]}"/>'
                f'<path d="{poly_d(cap)}" fill="{mix(T["snow_mid"], T["haze"], 0.12)}"/>')

    range_ = (far([(716, 104), (738, 84), (757, 66), (770, 53), (784, 66), (806, 80), (840, 104)], [(778, 104), (764, 80)])
              + far([(396, 104), (420, 88), (436, 76), (451, 87), (474, 104)], [(440, 104), (432, 90)]))

    # up, with a rest at each camp; each leg as (its points, when it starts, when it ends)
    loop, pace, rest = 18.0, 31.0, 0.9
    legs, t = [], 0.4
    for leg in LEGS:
        takes = sum(math.dist(a, b) for a, b in zip(leg, leg[1:])) / pace
        legs.append((leg, t, t + takes))
        t += takes + rest
    arrives = legs[-1][2]
    size = 0.86
    place = lambda css: css.replace("scale(1,1)", f"scale({size})").replace("scale(-1,1)", f"scale(-{size},{size})")
    way = [(when, place(css)) for leg, a, b in legs for when, css in facing(leg, 14, a, b)]
    x, y = LEGS[-1][-1]
    stand = lambda px, py, k=size: f"transform:translate({f(px)}px,{f(py)}px) scale({k})"
    down = [stand(px, py + 1) for px, py in SHADE[1:]]
    slides = arrives + 3.4
    slide = [(slides + 0.24 * k, css) for k, css in enumerate(down)]
    cheers = [(arrives + 0.7 + 0.5 * k, stand(x, y - 7 * (k % 2))) for k in range(5)]
    flag = lambda k, when: (f".flag{k}{{animation:flag{k} {f(loop)}s ease-out infinite}}"
                            + keyframes(f"flag{k}", loop, [(0, "transform:scaleY(0)"), (when, "transform:scaleY(0)"), (when + 0.4, "transform:scaleY(1.12)"), (when + 0.6, "transform:scaleY(1)"),
                                                           (loop - 0.6, "transform:scaleY(1)"), (loop - 0.2, "transform:scaleY(0)"), (loop, "transform:scaleY(0)")]))
    d.style(f".climber{{{stand(x, y)};animation:climber {f(loop)}s linear infinite}}"
            + keyframes("climber", loop, [(0, stand(*LEGS[0][0], 0))] + way + cheers + [(slides - 0.3, stand(x, y))] + slide
                        + [(slide[-1][0] + 0.2, stand(*SHADE[-1], 0)), (loop, stand(*SHADE[-1], 0))])
            + ".trudge{animation:trudge .56s ease-in-out infinite}@keyframes trudge{0%,100%{transform:translateY(0) rotate(-2deg)}50%{transform:translateY(-1.6px) rotate(3deg)}}"
            # each footprint shows as the climber passes; all are snowed in before the next climb
            + "".join(f".print{k}{{animation:print{k} {f(loop)}s linear infinite}}"
                      + keyframes(f"print{k}", loop, [(0, "opacity:0"), (0.2, "opacity:1"), (loop - b - 2, "opacity:1"), (loop - b - 0.3, "opacity:0"), (loop, "opacity:0")])
                      for k, (_, _, b) in enumerate(legs))
            + "".join(flag(k, when) for k, when in enumerate((legs[0][2] - 0.1, legs[1][2] - 0.1, arrives + 0.1)))
            + ".wave{animation:wave 1.3s ease-in-out infinite}@keyframes wave{0%,100%{transform:skewY(-7deg)}50%{transform:skewY(8deg)}}"
            + ".cloud{animation:cloud 16s ease-in-out infinite alternate}@keyframes cloud{from{transform:translateX(-9px)}to{transform:translateX(13px)}}")
    prints = []
    for i, (leg, a, b) in enumerate(legs):
        n = 11
        for k, (px, py) in list(enumerate(evenly(leg, n)))[1:-1]:
            prints.append(f'<path class="print{i}" style="animation-delay:{f(a + (b - a) * k / n - loop)}s" d="M{f(px - 2.4, 1)} {f(py + (1 if k % 2 else 3), 1)}h3.8" '
                          f'stroke="{T["line"]}" stroke-width="2.2" stroke-linecap="round"/>')

    def pennant(k, px, py, tall, long, colour):
        cloth = f'<path d="M{f(px + 1)} {f(py - tall)}L{f(px + long)} {f(py - tall + long * 0.24)}L{f(px + 1)} {f(py - tall + long * 0.55)}Z" fill="{colour}"/>'
        return pivot(px, py, f"flag{k}", f'<path d="M{f(px)} {f(py)}V{f(py - tall)}" stroke="{T["pole"]}" stroke-width="{f(1.8 + long * 0.025)}" stroke-linecap="round"/>'
                     + pivot(px, py - tall + 5, "wave", cloth, style=f"animation-delay:{f(-0.4 * k)}s"))

    camps = "".join(_tent(T, cx + 3, cy + 1, colour) + pennant(k, cx + 24, cy, 25, 15, colour)
                    for k, ((cx, cy), colour) in enumerate(zip(CAMPS, (T["aurora"][2], mix(T["runs"][2], "#ffffff", 0.14)))))
    clouds = "".join(f'<path class="cloud" style="animation-delay:{delay}s" d="{_cloud_d(cx, cy, k)}" fill="{T["cloud"]}"/>' for cx, cy, k, delay in ((532, 40, 0.86, -5), (736, 34, 1.0, -12)))
    post = (f'<path d="M331 {f(FLOOR)}V44" stroke="{T["wood"]}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M322 49H346L354 55.5L346 62H322Z" fill="{T["mustard"]}"/><path d="M324 66H343L350 71.5L343 77H324Z" fill="{T["teal"]}"/>'
            f'<path d="M320.6 50Q326 43.6 333 45.6T346.4 50Z" fill="{T["snow"]}"/>')
    return (_pines(d, T, (292, 52), (311, 74), (366, 40)) + post,
            clouds + range_ + mountain + "".join(prints) + camps + pennant(2, 696, 42, 36, 29, T["amber"])
            + f'<g class="climber"><g class="trudge">{_climber(T)}</g></g>' + _pines(d, T, (812, 34), (832, 50)))


# ----- Featured work: a snow globe for each project ----------------------------------------------------


GLOBES = [(391, 0.7), (475, 0.86), (571, 1.0), (667, 0.86), (751, 0.7)]     # centre and size
GR, GROUND = 42.0, -30.0            # in a globe that stands on (0, 0): its glass, and the snow inside


def _minis(d: Doc, T: dict) -> list[str]:
    """A tiny model for each project, in their order, bottom centre on (0, 0)."""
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


def _globe(d: Doc, T: dict, model: str, glow: str, delay: str) -> str:
    """One globe, standing on (0, 0)."""
    rng, cy = d.rng, -52.0
    spots = [(rng.uniform(0, 2 * math.pi), GR * 0.86 * math.sqrt(rng.random())) for _ in range(36)]      # inside the glass, away from its rim
    whirls = "".join(pivot(0, cy, f"whirl{k}", f'<path d="{"".join(f"M{f(r * math.cos(a), 1)} {f(cy + r * math.sin(a), 1)}l1.6 1.6-1.6 1.6-1.6-1.6z" for a, r in spots[k::2])}" fill="#ffffff"/>', style=delay)
                     for k in range(2))
    y = GROUND - 4
    half = math.sqrt(GR ** 2 - (y - cy) ** 2)
    snow = f"M{f(-half)} {f(y)}Q{f(-half * 0.45)} {f(y - 6)} 0 {f(y - 1)}T{f(half)} {f(y)}A{f(GR)} {f(GR)} 0 0 1 {f(-half)} {f(y)}Z"
    ball, base = paper.circle_d(0, cy, GR), [(-31, -18), (31, -18), (40, 2), (-40, 2)]
    whole = (paper.cast(ball + poly_d(base), 1) + f'<path d="{ball}" fill="{T["sky"][2]}"/>'
             f'<path d="M-38 {f(cy - 16)}Q-16 {f(cy - 28)} 4 {f(cy - 19)}T39 {f(cy - 15)}L41 {f(cy - 5)}Q20 {f(cy)} 0 {f(cy - 8)}T-41 {f(cy - 4)}Z" fill="{glow}" fill-opacity=".34"/>'
             f'<path d="{snow}" fill="{T["snow"]}"/>' + pivot(0, GROUND, "mini", f'<g transform="translate(0 {f(GROUND)})">{model}</g>', style=delay) + whirls
             + f'<circle cy="{f(cy)}" r="{f(GR)}" stroke="{T["snow_mid"]}" stroke-width="2.6"/>'
             f'<path d="M-32 {f(cy - 8)}A33 33 0 0 1 -12 {f(cy - 31)}" stroke="#ffffff" stroke-opacity=".75" stroke-width="4" stroke-linecap="round"/>'
             f'<path d="{poly_d(base)}" fill="{T["wood"]}"/><path d="{poly_d([(-31, -18), (31, -18), (33, -13.5), (-33, -13.5)])}" fill="{mix(T["wood"], "#ffffff", 0.22)}"/>'
             f'<path d="{poly_d([(-13, -11), (13, -11), (13.5, -5), (-13.5, -5)])}" fill="{T["amber"]}"/>')
    return f'<g class="globe" style="{delay}">{whole}</g>'


def _globes(d: Doc, T: dict) -> tuple[str, str]:
    loop, each = 10.0, 1.5
    turn, hop = lambda a: f"transform:rotate({a}deg)", lambda y: f"transform:translateY({y}px)"
    d.style(f".globe{{animation:globe {f(loop)}s ease-in-out infinite}}"
            + keyframes("globe", loop, [(0, turn(0)), (0.1, turn(-7)), (0.24, turn(7)), (0.38, turn(-5)), (0.52, turn(4)), (0.66, turn(-2)), (0.8, turn(0)), (loop, turn(0))])
            + f".mini{{animation:mini {f(loop)}s ease-in-out infinite}}"
            + keyframes("mini", loop, [(0, hop(0)), (0.18, hop(-8)), (0.38, hop(0)), (0.54, hop(-5)), (0.7, hop(0)), (loop, hop(0))])
            # the snow whirls up at the shake and settles
            + "".join(f".whirl{k}{{animation:whirl{k} {f(loop)}s infinite}}"
                      + keyframes(f"whirl{k}", loop, [(0, turn(0) + ";animation-timing-function:cubic-bezier(.08,.6,.3,1)"), (6, turn(a)), (loop, turn(a))]) for k, a in ((0, 720), (1, -360))))
    glows = (T["aurora"][1], T["ice_light"], T["aurora"][2], T["amber"], T["aurora"][0])
    row = [f'<g transform="translate({x} {f(FLOOR - 10 * (1 - size))}) scale({size})">{_globe(d, T, model, glow, f"animation-delay:{f(0.4 + each * k)}s")}</g>'
           for k, ((x, size), model, glow) in enumerate(zip(GLOBES, _minis(d, T), glows))]
    return "".join(row[:2]), "".join(row[2:]) + _pines(d, T, (800, 36), (824, 62))


# ----- Toolkit: a cable car, on its way to the trail map ----------------------------------------------


STOPS = [(300.0, 46.0), (458.0, 41.0), (616.0, 36.0), (776.0, 32.0)]        # where the cable is held up: a station, two pylons, a station
HILL = [(640, 105), (676, 98), (716, 91), (752, 87.5), (800, 87), (824, 92), (843, 105)]


def _cable(x: float) -> float:
    """How high the cable hangs at x: it sags between its supports."""
    for (ax, ay), (bx, by) in zip(STOPS, STOPS[1:]):
        if ax <= x <= bx:
            u = (x - ax) / (bx - ax)
            return ay + (by - ay) * u + 18 * u * (1 - u)
    return STOPS[0][1] if x < STOPS[0][0] else STOPS[-1][1]


def _car(d: Doc, T: dict, colour: str, scarf: tuple[str, str] | None = None, ahead: bool = True) -> str:
    """A cabin hanging from the cable at (0, 0), perhaps with a passenger at the front window."""
    body = [(-22, 14), (22, 14), (24, 20), (22, 42), (-22, 42), (-24, 20)]
    inside = f'<path d="M-18 18H18V33H-18Z" fill="{T["sky"][1]}"/>'
    who = f'<g transform="translate({5 if ahead else -5} 41.4) scale({-0.6 if ahead else 0.6} .6)">{penguin(d, T, scarf=scarf)}</g>' if scarf else ""
    return (f'<path d="M-7 0H7M0 0V13" stroke="{T["line"]}" stroke-width="3" stroke-linecap="round"/>'
            + paper.cast(poly_d(body), 1) + inside + who
            + f'<path d="{poly_d(body)}M-17 19V32H-2V19ZM2 19V32H17V19Z" fill="{colour}" fill-rule="evenodd"/>'
            f'<path d="{poly_d([(-23, 35), (23, 35), (22, 42), (-22, 42)])}" fill="{mix(colour, paper.INK, 0.28)}"/>'
            f'<path d="M-23 15Q-12 7 0 9.5Q13 6 23 15Q10 17 0 15.5Q-12 18 -23 15Z" fill="{T["snow"]}"/>')


def _database(T: dict) -> str:
    """Also on its way up: a database, in a sling."""
    side, lid, dark = T["teal"], mix(T["teal"], "#ffffff", 0.35), T["teal_deep"]
    drum = "M-16 19V40A16 5 0 0 0 16 40V19Z"
    return (f'<path d="M-7 0H7M0 0V5M-15 19L0 5L15 19" stroke="{T["line"]}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
            + paper.cast(drum, 1) + f'<path d="{drum}" fill="{side}"/><path d="M4 23.7A16 5 0 0 0 16 19V40A16 5 0 0 1 4 44.6Z" fill="{dark}"/>'
            f'<path d="M-16 26.4A16 5 0 0 0 16 26.4M-16 33.4A16 5 0 0 0 16 33.4" stroke="{T["cream"]}" stroke-width="2"/>'
            f'<path d="{paper.circle_d(-10, 26.4, 1.2)}{paper.circle_d(-10, 33.6, 1.2)}{paper.circle_d(-10, 40.4, 1.2)}" fill="{T["amber"]}"/>'
            f'<ellipse cy="19" rx="16" ry="5" fill="{lid}"/><path d="M-13 18.4Q-8 13.4 0 14.6Q9 12.8 13 18.4Q6 21.4 0 20.4Q-7 21.8 -13 18.4Z" fill="{T["snow"]}"/>')


def _cable_car(d: Doc, T: dict) -> tuple[str, str]:
    (ax, _), (bx, _) = STOPS[0], STOPS[-1]
    ride, n = 15.0, 24
    x_at = lambda k: ax + (bx - ax) * k / n
    at = lambda x, lift: f"transform:translate({f(x, 1)}px,{f(_cable(x) - lift, 1)}px)"
    d.style("".join(f".{name}{{animation:{name} {f(ride)}s linear infinite}}"
                    + keyframes(name, ride, [(ride * k / n, at(x_at(k if ahead else n - k), lift)) for k in range(n + 1)])
                    for name, ahead, lift in (("ahead", True, 0), ("back", False, 6)))
            + ".swing{animation:swing 2.6s ease-in-out infinite}@keyframes swing{0%,100%{transform:rotate(-3.5deg)}50%{transform:rotate(3.5deg)}}")

    def ridden(name, share, lift, what):
        """`what` on one of the two cables, `share` of the way along it at first."""
        x = x_at(n * (share if name == "ahead" else 1 - share))
        return (f'<g class="{name}" style="{at(x, lift)};animation-delay:{f(-ride * share)}s">'
                f'<g class="swing" style="animation-delay:{f(-2.6 * share)}s">{what}</g></g>')

    def station(sx, base, k=0.86):
        body = poly_d([(-31, 0), (-31, -64), (0, -83), (31, -64), (31, 0)])
        planks = "".join(f"M{f(-31 + 10.3 * i)} -62V0" for i in range(1, 6))
        roof = [(-42, -56), (-38, -66), (-4, -93), (5, -93), (38, -66), (42, -56), (27, -62), (0, -82), (-28, -62)]
        return (f'<g transform="translate({f(sx)} {f(base)}) scale({k})">' + paper.cast(body, 1) + f'<path d="{body}" fill="{T["wood"]}"/><path d="{planks}" stroke="{T["wood_deep"]}" stroke-width="1.8"/>'
                f'<path d="M-9 0V-30H9V0Z" fill="{T["wood_deep"]}"/><path d="M-9 -54H9V-40H-9Z" fill="{T["amber"]}"/><path d="M0 -54V-40" stroke="{T["wood_deep"]}" stroke-width="2"/>'
                f'<path d="{poly_d(roof)}" fill="{T["snow"]}"/></g>')

    def pylon(px, py):
        return (f'<path d="M{f(px)} {f(FLOOR)}V{f(py - 12)}M{f(px - 11)} {f(py - 6)}H{f(px + 11)}" stroke="{T["line"]}" stroke-width="4" stroke-linecap="round"/>'
                f'<path d="M{f(px - 12)} {f(py - 9)}q12 -7 24 0z" fill="{T["snow"]}"/>')

    points = [ax + (bx - ax) * k / 60 for k in range(61)]
    wire = lambda lift: poly_d([(x, _cable(x) - lift) for x in points], close=False)
    hill = poly_d(paper.ridge(HILL, d.rng, 11, 0.7))
    scarves = [(T["teal"], T["teal_deep"]), (T["mustard"], T["mustard_deep"])]
    behind = _pines(d, T, (352, 36), (374, 56), (398, 34), (494, 32), (514, 54), (536, 36), (650, 42), (670, 30))
    before = _pines(d, T, (424, 28), (566, 30), (586, 40))
    return (_pines(d, T, (196, 44), (219, 66), (243, 34)),
            f'<path d="{wire(6)}" stroke="{T["line"]}" stroke-width="1.8"/>' + ridden("back", 0.2, 6, _car(d, T, T["runs"][1], scarves[1], ahead=False)) + ridden("back", 0.7, 6, _car(d, T, T["runs"][2]))
            + behind + pylon(*STOPS[1]) + pylon(*STOPS[2]) + f'<path d="{wire(0)}" stroke="{T["line"]}" stroke-width="1.8"/>'
            + ridden("ahead", 0.25, 0, _car(d, T, T["mustard"], scarves[0])) + ridden("ahead", 0.75, 0, _database(T)) + before
            + station(ax, FLOOR) + paper.pine(d, T, 822, 97, 42, jitter=0.4) + station(bx, 91)
            + f'<path d="{hill}" transform="translate(0 -1.3)" fill="{T["under"]}"/><path d="{hill}" fill="{T["drift"]}"/>')


# ----- Certifications: first place --------------------------------------------------------------------


def _podium(d: Doc, T: dict) -> tuple[str, str]:
    hop = lambda y: f"transform:translateY({f(y)}px)"
    d.style(".champ{animation:champ 2.4s ease-in-out infinite}"
            + keyframes("champ", 2.4, [(0, hop(0)), (0.22, hop(-11)), (0.44, hop(0)), (0.62, hop(-7)), (0.8, hop(0)), (2.4, hop(0))])
            + ".fan{animation:fan .72s ease-in-out infinite}@keyframes fan{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
            + ".flags{animation:flags 2.8s ease-in-out infinite}@keyframes flags{0%,100%{transform:skewX(-9deg)}50%{transform:skewX(10deg)}}"
            + ".bit{transform-box:fill-box;transform-origin:center;animation:bit 3.6s linear infinite}"
              "@keyframes bit{from{transform:translate(0,-8px) rotate(0)}to{transform:translate(0,106px) rotate(540deg)}}")
    cx, blocks, face = 640.0, [], display()
    for x0, x1, top, place in ((cx - 71, cx - 24, 72, "2"), (cx + 24, cx + 71, 78, "3"), (cx - 24, cx + 24, 58, "1")):
        body = poly_d([(x0, FLOOR + 2), (x0, top), (x1, top), (x1, FLOOR + 2)])
        lip = [(x0 - 3, top + 2), (x0 - 1, top - 3), ((x0 + x1) / 2, top - 5), (x1 + 1, top - 3), (x1 + 3, top + 2), (x1 - 9, top + 5), ((x0 + x1) / 2 + 3, top + 2), (x0 + 11, top + 5.5)]
        size = {"1": 27, "2": 22, "3": 18}[place]
        high = [y * size / face.upm for outline in face.contours(face.glyph(place)) for _, y in outline]
        line = (top + 4 + FLOOR - 5) / 2 + (min(high) + max(high)) / 2
        blocks.append(paper.cast(body, 1) + f'<path d="{body}" fill="{T["ice"]}"/><path d="{poly_d([(x1 - 9, FLOOR + 2), (x1 - 9, top), (x1, top), (x1, FLOOR + 2)])}" fill="{T["ice_deep"]}"/>'
                      f'<path d="{poly_d(lip)}" fill="{T["snow"]}"/>'
                      + face.text(d, place, (x0 + x1) / 2 - 3, line, size, "#ffffff", anchor="middle"))
    medal = (f'<path d="M-9.5 -21L-6.5 -12L-1.5 -20" stroke="{T["runs"][1]}" stroke-width="2.6"/><circle cx="-6.2" cy="-9.6" r="5.4" fill="{T["amber"]}"/>'
             f'<circle cx="-6.2" cy="-9.6" r="3" fill="{T["amber_deep"]}"/>')
    champ = pivot(cx, 56, "champ", f'<g transform="translate({f(cx)} 56) scale(1.02)">{penguin(d, T, coat=T["coat"], feet=True, flippers="wave")}{medal}</g>')

    # penguins in the snow on both sides, all looking at the winner
    grey = mix(T["coat"], "#ffffff", 0.32)
    scarves = [(T["mustard"], T["mustard_deep"]), (T["aurora"][2], T["runs"][1]), (T["teal"], T["teal_deep"])]
    crowd = lambda spots: "".join(
        f'<g transform="translate({x} {f(FLOOR - 1 - 3 * (k % 2))}) scale({f(size if x > cx else -size)} {size})"><g class="fan" style="animation-delay:{f(-0.72 * (k * 0.382 % 1))}s">'
        f'{penguin(d, T, coat=T["coat"] if k % 3 == 1 else grey, scarf=scarves[k % 3], feet=True, flippers="wave", breeze=False)}</g></g>' for k, x, size in spots)

    colours = (T["amber"], T["teal"], T["aurora"][2], T["mustard"], T["ice_light"])

    def garland(x0, x1, y=27.0, sag=13.0):
        """Pennants on a string between two poles. They sway in two groups, which costs far less than one by one."""
        mid, n = (x0 + x1) / 2, 7
        string = lambda x: y + sag * (1 - ((x - mid) / (x1 - x0) * 2) ** 2)
        cloths = ["", ""]
        for k in range(n):
            x = x0 + (x1 - x0) * (k + 0.5) / n
            cloths[k % 2] += f'<path d="M{f(x - 5.6)} {f(string(x - 5.6))}L{f(x + 5.6)} {f(string(x + 5.6))}L{f(x)} {f(string(x) + 13)}Z" fill="{colours[k % 5]}"/>'
        return (f'<path d="M{f(x0)} {f(y)}Q{f(mid)} {f(y + 2 * sag)} {f(x1)} {f(y)}" stroke="{T["line"]}" stroke-width="1.5"/>'
                + "".join(pivot(mid, y + sag * 0.7, "flags", c, style=f"animation-delay:{f(-1.2 * k - x0 / 100)}s") for k, c in enumerate(cloths)))

    pole = lambda x: (f'<path d="M{f(x)} {f(_foot(x))}V25" stroke="{T["wood"]}" stroke-width="4" stroke-linecap="round"/><circle cx="{f(x)}" cy="22" r="4" fill="{T["amber"]}"/>')

    def confetti(x0, x1, n):
        """Every piece takes the same way down, each at its own time and pace."""
        out = []
        for k in range(n):
            x, y = x0 + (x1 - x0) * (k + d.rng.uniform(0.1, 0.9)) / n, d.rng.uniform(8, 84)
            out.append(f'<path class="bit" style="transform:translate(0,{f(y)}px) rotate({d.rng.randrange(180)}deg);animation-delay:{f(-3.6 * ((k * 0.618) % 1))}s;'
                       f'animation-duration:{f(d.rng.uniform(3, 4.6), 1)}s" d="M{f(x, 1)} 0l5.4 1.4-1.2 3.8-5.4-1.4z" fill="{colours[k % 5]}"/>')
        return "".join(out)

    return (pole(352) + garland(352, 464) + crowd(((0, 378, 0.66), (1, 409, 0.74), (2, 439, 0.64))) + confetti(346, 452, 5),
            pole(464) + pole(556) + pole(724) + pole(834) + garland(464, 556) + garland(724, 834) + "".join(blocks) + champ
            + crowd(((3, 484, 0.72), (4, 513, 0.66), (5, 541, 0.74), (6, 744, 0.7), (7, 776, 0.76), (8, 808, 0.66))) + confetti(462, 842, 19))


@dataclass(frozen=True)
class Scene:
    draw: Callable[[Doc, dict], tuple[str, str]]
    left: float                     # where the scene begins: the title must end before it
    left_narrow: float              # and where it begins on a narrow screen
    story: str


SCENES = {
    "cabin": Scene(_cabin, 244, 330, "A penguin waddles out of a snowy log cabin and waves to a snowman with glasses, who lifts his hat. "
                                     "A crate of oranges stands on a sled, and woollies dry on a line in the wind."),
    "climb": Scene(_climb, 276, 380, "A climber leaves footprints up a snowy mountain, stops at two camps, plants a flag on the summit and slides down the other side."),
    "globe": Scene(_globes, 356, 520, "Five snow globes, one for each project. They are shaken one after another, and snow whirls around the small model in each."),
    "cable car": Scene(_cable_car, 182, 258, "Cable cars glide over a snowy forest between two stations, with penguins on board and a database in a sling."),
    "podium": Scene(_podium, 342, 456, "A penguin with a medal hops on the top step of a podium. Others cheer on both sides under strings of pennants, and confetti falls."),
}
