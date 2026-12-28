"""The end of the page: Grace waves goodnight beside a robot she built from snow, a bucket and a
few branches. She hops, and it wakes up and waves back. Behind them four penguins walk home with
a lantern. With motion off the picture rests on both of them waving.

The story runs on Grace's own ten-second clock (see GRACE_CSS): she waves first and hops at 5.8.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import paper
from .fit import fit
from .grace import grace
from .paper import height_at
from .penguin import penguin
from .scenery import sky_sheet, stars, treeline, twigs
from .snowcap import snow_letters
from .svg import Doc, f, keyframes, mix, pivot, poly_d, smooth_d
from .typeset import display, sans

WORDS, UNDER = "Thanks for stopping by!", "Stay warm out there."
CORNER = 24
LOOP, WAKES, SLEEPS = 10.0, 6.45, 9.7
G = 0.23                                 # Grace's size


@dataclass(frozen=True)
class Lay:
    """Where things stand, for one shape of picture."""
    w: float
    h: float
    lines: tuple[tuple[str, float, float], ...]      # text, left (or None to centre it), baseline
    size: float
    under: tuple[float, float]                       # baseline and size of the line below
    centred: bool
    moon: tuple[float, float, float]
    grace: tuple[float, float]
    robot: tuple[float, float]
    clouds: tuple[float, float]
    far: list
    path: list                                       # the ridge the penguins walk along
    halt: float                                      # and how far the first of them has come when motion is off
    front: list
    pines: tuple[tuple[float, float, float], ...]    # x, foot, height
    stars: int


WIDE = Lay(1280, 384, ((WORDS, 70, 154),), 78, (204, 27), False, (1044, 138, 92), (936, 336), (1118, 340), (96, 190),
           [(-20, 268), (180, 250), (420, 264), (680, 244), (900, 258), (1100, 242), (1300, 256)],
           [(-20, 304), (200, 292), (460, 304), (700, 294), (900, 306), (1100, 300), (1300, 308)], 461,
           [(-20, 350), (200, 342), (480, 352), (740, 342), (900, 326), (1060, 322), (1200, 326), (1300, 336)],
           ((18, 352, 104), (1258, 346, 168)), 34)
PHONE = Lay(640, 600, (("Thanks for", 0, 112), ("stopping by!", 0, 204)), 88, (265, 30), True, (312, 392, 98), (204, 548), (400, 552), (150, 300),
            [(-20, 448), (120, 432), (320, 444), (500, 430), (660, 444)],
            [(-20, 492), (150, 482), (330, 492), (500, 484), (660, 494)], 102,
            [(-20, 552), (140, 540), (320, 534), (500, 538), (660, 550)],
            ((14, 560, 128), (614, 562, 150)), 26)


def _moon(T: dict, x: float, y: float, r: float) -> str:
    face, spot = "#f7ecd0", "#eadcb9"
    craters = "".join(paper.circle_d(x + dx * r, y + dy * r, s * r) for dx, dy, s in ((-0.38, -0.32, 0.17), (0.3, -0.5, 0.1), (0.52, 0.02, 0.14), (-0.1, 0.22, 0.09), (-0.58, 0.2, 0.08)))
    return (f'<path d="{paper.circle_d(x, y, r * 1.36)}" fill="{face}" fill-opacity=".09"/><path d="{paper.circle_d(x, y, r * 1.17)}" fill="{face}" fill-opacity=".13"/>'
            + paper.cast(paper.circle_d(x, y, r), 1) + f'<path d="{paper.circle_d(x, y, r)}" fill="{face}"/><path d="{craters}" fill="{spot}"/>')


def _march(d: Doc, T: dict, lay: Lay, ridge) -> str:
    """Four penguins on their way home, the first with a lantern. They walk behind the next hill."""
    start, stop, rest = lay.w + 40, -190.0, lay.halt
    at = lambda x: f"transform:translate({f(x)}px,{f(height_at(ridge, min(max(x + 50, 0), lay.w)) + 5)}px)"
    n, seconds = 24, (start - stop) / 24
    d.style(f".march{{{at(rest)};animation:march {f(seconds)}s linear {f(-seconds * (start - rest) / (start - stop))}s infinite}}"
            + keyframes("march", 1, [(k / n, at(start + (stop - start) * k / n)) for k in range(n + 1)])
            + ".waddle{animation:waddle .8s ease-in-out infinite}@keyframes waddle{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(5deg)}}")
    scarves = ((T["teal"], T["teal_deep"]), (T["mustard"], T["mustard_deep"]), (T["aurora"][2], T["runs"][1]), (T["snow_mid"], T["snow_far"]))
    out = []
    for k, (size, scarf) in enumerate(zip((0.86, 0.74, 0.78, 0.6), scarves)):
        lantern = (f'<path d="M-14 -12L-30 -34" stroke="{T["bark"]}" stroke-width="2.4" stroke-linecap="round"/><path d="{paper.circle_d(-30, -24, 17)}" fill="{T["amber"]}" fill-opacity=".22"/>'
                   f'<path d="{poly_d([(-35, -31), (-25, -31), (-23, -17), (-37, -17)])}" fill="{T["amber"]}"/><path d="M-36 -31H-24L-30 -36ZM-38 -17H-22" fill="{T["bark"]}" stroke="{T["bark"]}" stroke-width="2"/>') if k == 0 else ""
        out.append(f'<g transform="translate({f(34 * k)} 0) scale({size})"><g class="waddle" style="animation-delay:{f(-0.21 * k)}s">'
                   f'{penguin(d, T, scarf=scarf, feet=True)}{lantern}</g></g>')
    return f'<g class="march">{"".join(out)}</g>'


def _snow_robot(d: Doc, T: dict) -> str:
    """Grace's portrait in snow, bottom centre on (0, 0), about 235 tall: a snow fringe, coal for
    eyes, crossed twigs for cheeks, fir branches for her bow and snowballs for her tail."""
    turn = lambda a: f"transform:rotate({a}deg)"
    lit = lambda v: f"opacity:{v}"
    d.style(f".lamp{{animation:lamp {f(LOOP)}s linear infinite}}"
            + keyframes("lamp", LOOP, [(0, lit(0)), (WAKES, lit(0)), (WAKES + 0.05, lit(1)), (WAKES + 0.16, lit(0.15)), (WAKES + 0.3, lit(1)), (SLEEPS, lit(1)), (SLEEPS + 0.2, lit(0)), (LOOP, lit(0))])
            + f".nod{{animation:nod {f(LOOP)}s ease-in-out infinite}}"
            + keyframes("nod", LOOP, [(0, turn(0)), (WAKES, turn(0)), (WAKES + 0.2, turn(-3)), (WAKES + 0.7, turn(5)), (WAKES + 1.3, turn(-4)), (WAKES + 1.9, turn(4)), (WAKES + 2.5, turn(-2)), (SLEEPS, turn(0)), (LOOP, turn(0))])
            + f".twig{{{turn(-10)};animation:twig {f(LOOP)}s ease-in-out infinite}}"
            + keyframes("twig", LOOP, [(0, turn(64)), (WAKES + 0.35, turn(64))] + [(WAKES + 0.75 + 0.3 * k, turn(-26 if k % 2 == 0 else 6)) for k in range(8)] + [(SLEEPS, turn(64)), (LOOP, turn(64))])
            + f".clump{{opacity:0;animation:clump {f(LOOP)}s linear infinite}}"
            + keyframes("clump", LOOP, [(0, "opacity:0;transform:translateY(0)"), (WAKES + 0.18, "opacity:0;transform:translateY(0)"), (WAKES + 0.2, "opacity:1;transform:translateY(0);animation-timing-function:ease-in"),
                                        (WAKES + 0.75, "opacity:1;transform:translateY(196px)"), (WAKES + 0.9, "opacity:0;transform:translateY(200px)"), (LOOP, "opacity:0;transform:translateY(200px)")]))
    snow, cool, mid, far = T["snow"], T["snow_cool"], T["snow_mid"], T["snow_far"]
    coal, bark, wood, deep = "#232c42", T["bark"], T["wood"], T["wood_deep"]
    soft = lambda pts: smooth_d(pts, tension=0.8)
    rim = mix(mid, far, 0.35)

    tail = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{mid}"/><circle cx="{x - 1.6}" cy="{y - 2}" r="{r - 2.2}" fill="{c}"/>'
                   for x, y, r, c in ((130, -58, 11, T["teal"]), (119, -39, 13, snow), (101, -25, 15.5, snow), (76, -18, 18.5, snow)))
    body = [(-48, -60), (48, -60), (57, -30), (52, 0), (0, 3), (-52, 0), (-57, -30)]
    legs = f'<path d="M-3 -16Q0 -8 3 -16L4 3H-4Z" fill="{rim}"/>'
    head = [(-72, -166), (0, -174), (72, -166), (82, -112), (74, -62), (0, -55), (-74, -62), (-82, -112)]
    shade = [(44, -171), (72, -166), (82, -112), (74, -62), (36, -57), (58, -94), (60, -136)]
    tufts = poly_d([(-72, -152), (-106, -124), (-93, -117), (-110, -92), (-90, -92), (-98, -72), (-72, -86)]) + poly_d([(74, -150), (102, -116), (92, -112), (98, -80), (76, -86)])
    fringe = [(-74, -166), (0, -175), (74, -165), (73, -136), (50, -118), (36, -143), (14, -108), (-6, -142), (-30, -116), (-45, -141), (-70, -118)]

    def frond(angle, long):
        rib = "".join(f"M{f(long * t)} 0l{f(long * 0.2)} {f(-long * 0.24 * (1.15 - t))}M{f(long * t)} 0l{f(long * 0.2)} {f(long * 0.24 * (1.15 - t))}" for t in (0.12, 0.28, 0.44, 0.6, 0.76))
        return (f'<g transform="translate(80 -146) rotate({angle})"><path d="M0 0H{f(long)}{rib}" stroke="{T["pine_light"]}" stroke-width="5.4" stroke-linecap="round"/>'
                f'<path d="M{f(long * 0.3)} -4L{f(long * 0.72)} -2" stroke="{snow}" stroke-width="3.4" stroke-linecap="round"/></g>')

    eyes = "".join(f'<rect class="lamp" x="{x - 18}" y="-121" width="36" height="50" rx="10" fill="{T["amber"]}" fill-opacity=".5"/>'
                   f'<rect x="{x - 13}" y="-116" width="26" height="40" rx="5" fill="{coal}"/>'
                   f'<rect class="lamp" x="{x - 5}" y="-104" width="10" height="21" rx="2.5" fill="{T["amber"]}"/>' for x in (-33, 33))
    cheeks = "".join(f"M{x - 7.5} -72.5L{x + 7.5} -70.5M{x + 1} -79L{x - 1} -64" for x in (-60, 60))
    bucket = [(-36, -210), (30, -213), (43, -166), (-46, -163)]
    bucket_shade = [(12, -212.2), (30, -213), (43, -166), (18, -165)]
    hat = (f'<path d="M14 -210Q22 -232 46 -240" stroke="{bark}" stroke-width="5" stroke-linecap="round"/><path d="M34 -238L62 -252L56 -230Z" fill="{T["teal"]}"/>'
           f'<path d="{poly_d(bucket)}" fill="{wood}"/><path d="{poly_d(bucket_shade)}" fill="{deep}"/>'
           f'<path d="M-39.5 -196.5L33.6 -199.5M-43.4 -178L39.4 -180.5" stroke="{T["snow_far"]}" stroke-width="4"/>'
           f'<path d="{soft([(-41, -209), (-26, -222), (-2, -219), (20, -224), (35, -211), (20, -207), (0, -210), (-20, -205)])}" fill="{snow}"/>')
    clump = f'<path class="clump" d="{soft([(-62, -190), (-48, -199), (-34, -194), (-32, -184), (-48, -180), (-60, -182)])}" fill="{snow}"/>'
    scarf = (f'<path d="{poly_d([(-60, -68), (60, -68), (56, -50), (0, -42), (-56, -50)])}" fill="{T["mustard"]}"/><path d="{poly_d([(-58, -56), (0, -48), (58, -56), (56, -50), (0, -42), (-56, -50)])}" fill="{T["mustard_deep"]}"/>'
             f'<path d="{poly_d([(-44, -52), (-24, -49), (-26, -12), (-32, -15), (-37, -11), (-42, -15), (-48, -12)])}" fill="{T["mustard"]}"/>'
             f'<path d="M0 -66L9 -56L0 -46L-9 -56Z" fill="{T["teal"]}"/>')
    left_arm = f'<path d="M-50 -40Q-70 -34 -86 -14M-74 -28L-92 -30M-80 -22L-80 -6" stroke="{bark}" stroke-width="5" stroke-linecap="round"/>'
    # raised; it hangs down (turned by 64 degrees) until the robot wakes
    right_arm = pivot(50, -44, "twig", f'<path d="M50 -44Q84 -52 112 -84M92 -64L112 -62" stroke="{bark}" stroke-width="5.4" stroke-linecap="round"/>'
                                       f'<path d="{soft([(104, -80), (100, -98), (110, -110), (124, -104), (125, -88), (116, -78)])}" fill="{T["teal"]}"/><path d="M103 -81L119 -76" stroke="{T["teal_deep"]}" stroke-width="5.4" stroke-linecap="round"/>')
    outline = soft(body) + soft(head)
    face = (f'<path d="{tufts}" fill="{cool}"/>' + "".join(frond(a, n) for a, n in ((-34, 54), (4, 60), (42, 50)))
            + f'<path d="{soft(head)}" fill="{mix(snow, cool, 0.9)}"/><path d="{poly_d(paper.curve(shade, per=5))}" fill="{mix(cool, mid, 0.45)}"/>'
            f'<path d="{poly_d(fringe)}" transform="translate(0 3.5)" fill="{mid}"/><path d="{poly_d(fringe)}" fill="{snow}"/>'
            f'{eyes}<path d="{cheeks}" stroke="{bark}" stroke-width="4.4" stroke-linecap="round"/>{hat}')
    return (f'<ellipse cx="14" cy="2" rx="104" ry="9" fill="{paper.INK}" fill-opacity=".2"/>{tail}{left_arm}' + paper.cast(outline, 1)
            + f'<path d="{soft(body)}" fill="{snow}"/><path d="{poly_d([(30, -50), (50, -54), (57, -30), (52, 0), (22, 2), (38, -24)])}" fill="{cool}"/>{legs}'
            + scarf + pivot(0, -56, "nod", face) + right_arm + clump)


def _picture(T: dict, lay: Lay, seed: int) -> str:
    d = Doc(lay.w, lay.h, WORDS, "A winter night under a big moon. Grace, Smit's robot, waves goodnight beside a robot she built from snow, with a "
            "bucket for a hat and branches for arms. She hops, its eyes light up and it waves back. Penguins walk home with a lantern.", seed=seed)
    rng, w, h = d.rng, lay.w, lay.h
    girl = grace(d, T, arms_out=True)      # first: what she rests on comes after her everyday moves
    arm = lambda a: f"transform:rotate({a}deg)"
    swing = lambda t0, n: [(t0 + 0.4 * k, arm(140 if k % 2 == 0 else 100)) for k in range(n)]
    d.style(".eyes-happy{opacity:1}.eyes-open{opacity:0}"
            + f".arm-l{{{arm(128)};animation:arml {f(LOOP)}s ease-in-out infinite}}"
            + keyframes("arml", LOOP, [(0, arm(16)), (0.4, arm(16))] + swing(0.9, 8) + [(4.2, arm(16)), (5.5, arm(16)), (6.0, arm(150))] + swing(6.9, 7) + [(9.8, arm(16)), (LOOP, arm(16))])
            + f".arm-r{{{arm(-34)};animation:armr {f(LOOP)}s ease-in-out infinite}}"
            + keyframes("armr", LOOP, [(0, arm(-14)), (5.5, arm(-14)), (6.0, arm(-150)), (6.6, arm(-34)), (9.4, arm(-34)), (9.8, arm(-14)), (LOOP, arm(-14))]))

    words = display()
    text = []
    for k, (line, left, base) in enumerate(lay.lines):
        wide = words.width(line, lay.size)
        fit("goodnight", f'"{line}"', wide, w - 60 if lay.centred else lay.grace[0] - 80 - left)
        x = (w - wide) / 2 if lay.centred else left
        text.append(words.text(d, line, x + 4, base + 5.5, lay.size, paper.INK, attrs='fill-opacity=".4"') + words.text(d, line, x + 2, base + 3, lay.size, T["ice_letter_side"])
                    + words.text(d, line, x, base, lay.size, T["ice_letter"])
                    + snow_letters(d, words, line, x, base, lay.size, T["snow"], T["snow_mid"], fall=True, start=0.2 + 0.5 * k, step=0.05))
    base, size = lay.under
    text.append(sans(600).text(d, UNDER, w / 2 if lay.centred else lay.lines[0][1] + 3, base, size, T["amber"], anchor="middle" if lay.centred else "start"))

    d.add(sky_sheet(w, lay.far[0][1] + 20, CORNER, T["sky"][0]))
    for y, c in zip(lay.clouds, T["sky"][1:]):
        n = round(w / 180)
        d.add(paper.layer(paper.ridge([(-20 + (w + 40) * k / n, y + rng.uniform(-16, 16)) for k in range(n + 1)], rng, 16, 0.9), w, lay.far[0][1] + 20, c, depth=1, lip=0.08))
    mx, my, mr = lay.moon
    boxes = [(mx - mr * 1.4, my - mr * 1.4, mx + mr * 1.4, my + mr * 1.4)] + ([(0, 36, w, base + 12)] if lay.centred else [(56, 78, 840, base + 12)])
    d.add(stars(d, T, lay.stars, (18, 16, w - 18, lay.far[0][1] - 24), avoid=boxes, gap=30), _moon(T, mx, my, mr))

    far = paper.ridge(lay.far, rng, 13, 1)
    night = lambda c, t: mix(c, T["sky"][3], t)
    trees = [(x + rng.uniform(-6, 6), rng.uniform(20, 42)) for x in range(10, int(w), 21) if rng.random() < 0.8]
    d.add(treeline(T, far, trees, night(T["pine"], 0.3), T["snow_far"]), paper.layer(far, w, lay.path[0][1] + 16, night(T["snow_far"], 0.28), depth=1, lip=0.3))
    path = paper.ridge(lay.path, rng, 12, 1)
    d.add(_march(d, T, lay, path), paper.layer(path, w, max(y for _, y in lay.front) + 12, night(T["snow_mid"], 0.12), depth=2, lip=0.4))
    for x, foot, tall in lay.pines:
        d.add(paper.cast(paper.pine_outline_d(x, foot, tall), 1) + paper.pine(d, T, x, foot, tall))
    d.add(paper.layer(paper.ridge(lay.front, rng, 11, 1.1), w, h, mix(T["snow"], T["snow_cool"], 0.5), depth=3, lip=0.6, corner=CORNER))
    gx, gy = lay.grace
    rx, ry = lay.robot
    d.add(twigs(T, w * 0.62 if not lay.centred else 78, h - 26, 26, rng),
          f'<g transform="translate({f(rx)} {f(ry)}) scale(.82)">{_snow_robot(d, T)}</g>',
          f'<g transform="translate({f(gx)} {f(gy)}) scale({G}) translate(-690 -952)">{girl}</g>',
          "".join(text), paper.snowfall(d, (0, 0, w, h), 34, T["snow"], size=(1.4, 2.9), speed=30), paper.grain(d, w, h, 0.2, CORNER))
    return d.render()


def goodnight(T: dict) -> str:
    return _picture(T, WIDE, 31)


def goodnight_phone(T: dict) -> str:
    return _picture(T, PHONE, 37)
