"""The banner: a frozen lake under the northern lights. Grace skates "hello" into the ice in one
line, hops and waves, and glides off; then a penguin on an ice resurfacer wipes the ice clean and
it starts again (every LOOP seconds). With animation off, the picture rests at her wave: the
whole word on the ice and Grace beside it.
"""
from __future__ import annotations

from . import paper, skating
from .fit import fit
from .grace import SKATE_SOLE, grace
from .paper import height_at
from .scenery import aurora, cabin, cracks, peak, rounded, scatter, sliver_d, stars, treeline, twigs
from .snowcap import snow_letters
from .svg import Doc, f, keyframes, mix, pivot, poly_d
from .typeset import display, sans

W, H, CORNER = 1280, 560, 24

NAME, NAME_SIZE = "Smit Kohale", 124
ROLES = "DATA ANALYST  ·  DATA ENGINEER  ·  APPLIED ML"
TAGLINE = ("I turn messy, real-world data into systems", "that catch what people miss.")
LEFT, TEXT_RIGHT = 72.0, 700.0

# the story, in seconds
LOOP = 20.0
ENTER, CUT, WORD_END, REST, LEAVE, GONE = 0.0, 0.9, 8.6, 9.3, 14.0, 15.0
HOP = 9.7
WAVE = (10.7, 13.5)
WIPE_FROM, WIPE_TO = 14.8, 19.5

G = 0.19                                 # Grace's size
WORD_X, WORD_Y, WORD_W = 112.0, 509.0, 905.0
STAND = (1112.0, 486.0)                  # where she stops after the word

# edges of the paper sheets, back to front
SKY = ([(-20, 112), (190, 84), (420, 118), (700, 78), (960, 116), (1300, 82)],
       [(-20, 206), (240, 226), (520, 188), (820, 222), (1080, 186), (1300, 214)],
       [(-20, 300), (260, 282), (560, 306), (900, 276), (1300, 300)])
FAR_SHORE = [(-20, 366), (130, 356), (330, 368), (560, 360), (760, 372), (980, 362), (1160, 370), (1300, 358)]
ICE_TOP = [(-20, 394), (220, 390), (520, 396), (860, 391), (1120, 396), (1300, 391)]
BANK = [(-20, 526), (110, 520), (300, 536), (620, 543), (900, 539), (1120, 531), (1300, 520)]


def _name(d: Doc, T: dict) -> str:
    """The name cut from ice, a deeper sheet behind it, with snow that drops onto each letter."""
    fr = display()
    y = 154
    return (fr.text(d, NAME, LEFT + 6, y + 8, NAME_SIZE, paper.INK, attrs='fill-opacity=".45"')
            + fr.text(d, NAME, LEFT + 3, y + 4, NAME_SIZE, T["ice_letter_side"])
            + fr.text(d, NAME, LEFT, y, NAME_SIZE, T["ice_letter"])
            + snow_letters(d, fr, NAME, LEFT, y, NAME_SIZE, T["snow"], T["snow_mid"], fall=True, start=0.5))


def _lake(d: Doc, T: dict, rng) -> tuple[str, str]:
    """The ice, and what lies on top of anything cut into it (cracks and reflections)."""
    edge = paper.ridge(ICE_TOP, rng, step=14, jitter=0.8)
    ice = paper.layer(edge, W, H, T["ice"], depth=1, lip=0.5, corner=CORNER)
    far_light = "".join(sliver_d(x, y, w, h) for x, y, w, h in ((250, 411, 620, 5), (700, 407, 420, 4), (1060, 414, 520, 6), (420, 424, 380, 3)))
    near_deep = "".join(sliver_d(x, y, w, h) for x, y, w, h in ((330, 521, 700, 7), (820, 524, 640, 8), (1120, 512, 360, 5)))
    dust = "".join(sliver_d(x, y, w, h) for x, y, w, h in ((40, 447, 150, 5), (1232, 430, 130, 5), (1052, 523, 170, 5), (470, 528, 230, 5)))
    d.once("glint", ".glint{transform-box:fill-box;transform-origin:center;animation:glint 4.4s ease-in-out infinite}"
                    "@keyframes glint{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.6)}}")
    glow = []
    for k, (cx, colour, a) in enumerate(((760, T["aurora"][1], 0.3), (900, T["aurora"][0], 0.26), (1010, T["aurora"][1], 0.3),
                                         (1180, T["aurora"][0], 0.24))):
        path = "".join(sliver_d(cx + rng.uniform(-26, 26), 405 + 9.5 * i + rng.uniform(-1, 1), rng.uniform(70, 150) * (1 - 0.13 * i), 1.9)
                       for i in range(5))
        glow.append(f'<path class="glint" style="animation-delay:{f(-1.1 * k)}s" d="{path}" fill="{colour}" fill-opacity="{a}"/>')
    lamp = "".join(sliver_d(612 + rng.uniform(-5, 5), 402 + 7.5 * i, 44 - 6 * i, 1.7) for i in range(5))
    glow.append(f'<path class="glint" style="animation-delay:-2s" d="{lamp}" fill="{T["amber"]}" fill-opacity=".6"/>')
    lines = cracks(rng, [(60, 428), (300, 416), (470, 452), (880, 418), (1206, 446), (980, 512), (640, 414)])
    return ice, (f'<path d="{far_light}" fill="{T["ice_light"]}" fill-opacity=".4"/>'
                 f'<path d="{near_deep}" fill="{T["ice_deep"]}" fill-opacity=".45"/>'
                 f'<path d="{lines}" stroke="{T["ice_light"]}" stroke-width="1.4" stroke-opacity=".8"/>'
                 f'<path d="{dust}" fill="{T["snow_cool"]}" fill-opacity=".85"/>' + "".join(glow))


def _hello(d: Doc, T: dict, run: skating.Run) -> str:
    """The word cut into the ice: a bright line of shaved ice with a dark edge under it."""
    whole = run.length
    hide = f"stroke-dashoffset:{f(whole + 12, 1)}"
    frames = [(0, hide), (CUT, hide)]
    frames += [(CUT + (WORD_END - CUT) * s.t, f"stroke-dashoffset:{f(whole - s.drawn, 1)}") for s in run.steps[1:]]
    frames += [(WIPE_TO, "stroke-dashoffset:0"), (WIPE_TO + 0.05, hide), (LOOP, hide)]
    d.style(f".groove{{stroke-dasharray:{f(whole, 1)} {f(whole + 40, 1)};stroke-dashoffset:0;"
            f"animation:groove {f(LOOP)}s linear infinite}}" + keyframes("groove", LOOP, frames))
    p = run.path()
    line = 'stroke-linecap="round" stroke-linejoin="round"'
    return (f'<path class="groove" d="{p}" transform="translate(0 2.6)" stroke="{T["ice_deep"]}" stroke-width="8.5" {line}/>'
            f'<path class="groove" d="{p}" stroke="{T["groove"]}" stroke-width="5.2" {line}/>')


def _skater(d: Doc, T: dict, run: skating.Run) -> str:
    """Grace on skates. The moving group's origin is the point where her blades touch the ice."""
    body = grace(d, T, hat="beanie", arm="skate", cubes=False, skates=True)   # first: the story's CSS must come after hers
    first, last = run.steps[0], run.steps[-1]
    size = lambda near: 0.92 + 0.12 * near
    at = lambda x, y, s: f"transform:translate({f(x, 1)}px,{f(y, 1)}px) scale({f(s, 3)})"
    ease_in, ease_out = ";animation-timing-function:cubic-bezier(.5,0,.8,.5)", ";animation-timing-function:cubic-bezier(.2,.5,.4,1)"
    stand = at(*STAND, size(0.75))
    frames = [(ENTER, at(-130, first.y - 6, size(first.near)) + ease_out)]
    frames += [(CUT + (WORD_END - CUT) * s.t, at(s.x, s.y, size(s.near))) for s in run.steps]
    frames[-1] = (WORD_END, at(last.x, last.y, size(last.near)) + ease_out)
    frames += [(REST, stand), (LEAVE, stand + ease_in), (GONE, at(1430, 474, size(0.7))), (LOOP, at(1430, 474, size(0.7)))]
    lean = lambda a: f"transform:rotate({f(a, 1)}deg)"
    leans = [(ENTER, lean(8)), (CUT, lean(6))]
    leans += [(CUT + (WORD_END - CUT) * s.t, lean(7.5 * s.heading)) for s in run.steps[4:-3:4]]
    leans += [(WORD_END, lean(7)), (REST, lean(-7)), (REST + 0.35, lean(0)), (LEAVE - 0.15, lean(0)), (LEAVE + 0.4, lean(9)), (LOOP, lean(9))]
    hop = lambda y: f"transform:translateY({y}px)"
    arm = lambda a: f"transform:rotate({a}deg)"
    seen = lambda o: f"opacity:{o}"
    # out to the sides and swinging while she skates, then a proper wave
    swing = lambda lo, hi, t0, t1: [(t0 + (t1 - t0) * k / 9, arm(lo if k % 2 else hi)) for k in range(10)]
    waves = [(WAVE[0] + 0.3 + k * 0.42, arm(138 if k % 2 == 0 else 98)) for k in range(6)]
    css = [f".skater{{{stand};animation:skater {f(LOOP)}s linear infinite}}" + keyframes("skater", LOOP, frames),
           f".lean{{animation:lean {f(LOOP)}s ease-in-out infinite}}" + keyframes("lean", LOOP, leans),
           f".g-hop{{animation:ghop2 {f(LOOP)}s ease-in-out infinite}}"
           + keyframes("ghop2", LOOP, [(0, hop(0)), (HOP, hop(0)), (HOP + 0.32, hop(-120)), (HOP + 0.42, hop(-126)), (HOP + 0.75, hop(0)),
                                       (HOP + 0.9, hop(-14)), (HOP + 1.05, hop(0)), (LOOP, hop(0))]),
           f".eyes-happy{{opacity:1;animation:happy2 {f(LOOP)}s infinite}}.eyes-open{{opacity:0;animation:open2 {f(LOOP)}s infinite}}"
           + keyframes("happy2", LOOP, [(0, seen(0)), (HOP + 0.1, seen(0)), (HOP + 0.15, seen(1)), (WAVE[1], seen(1)), (WAVE[1] + 0.05, seen(0)), (LOOP, seen(0))])
           + keyframes("open2", LOOP, [(0, seen(1)), (HOP + 0.1, seen(1)), (HOP + 0.15, seen(0)), (WAVE[1], seen(0)), (WAVE[1] + 0.05, seen(1)), (LOOP, seen(1))]),
           f".arm-r{{{arm(-40)};animation:armr2 {f(LOOP)}s ease-in-out infinite}}"
           + keyframes("armr2", LOOP, swing(-90, -108, 0, REST) + [(HOP + 0.4, arm(-150)), (WAVE[0], arm(-60)), (WAVE[0] + 0.5, arm(-40)),
                                                                    (WAVE[1], arm(-44)), (LEAVE, arm(-92)), (LEAVE + 0.6, arm(-106)), (LOOP, arm(-106))]),
           f".arm-l{{{arm(118)};animation:arml2 {f(LOOP)}s ease-in-out infinite}}"
           + keyframes("arml2", LOOP, swing(86, 104, 0, REST) + [(HOP + 0.4, arm(150)), (WAVE[0], arm(112))] + waves
                       + [(WAVE[1] - 0.1, arm(100)), (LEAVE, arm(88)), (LEAVE + 0.6, arm(102)), (LOOP, arm(102))]),
           # shaved ice flies from her blades while she cuts
           f".chips{{opacity:0;animation:chips {f(LOOP)}s linear infinite}}"
           + keyframes("chips", LOOP, [(0, seen(0)), (CUT, seen(0)), (CUT + 0.05, seen(1)), (WORD_END, seen(1)), (REST, seen(0)), (LOOP, seen(0))]),
           ".chip{animation:chip .55s ease-out infinite}@keyframes chip{0%{transform:translate(0,0)}100%{transform:translate(-26px,-13px)}}"]
    d.style("".join(css))
    chips = "".join(f'<path class="chip" style="animation-delay:{f(-0.14 * k)}s" d="{paper.circle_d(-4 - 5 * k, -2 - (k % 3) * 2, 1.7 - 0.2 * (k % 3))}" '
                    f'fill="{T["groove"]}"/>' for k in range(4))
    # a faint upside-down shape of her in the ice
    mirror = poly_d([(-32, 1), (32, 1), (34, 16), (58, 20), (66, 44), (40, 62), (-38, 62), (-60, 46), (-52, 22), (-34, 16)])
    return (f'<g class="skater"><path d="{mirror}" fill="{T["ice_deep"]}" fill-opacity=".5"/>'
            f'<g class="lean"><g transform="scale({G}) translate(-690 {-SKATE_SOLE})">{body}</g></g><g class="chips">{chips}</g></g>')


def _penguin(T: dict) -> str:
    """The driver, facing left, sitting on (0, 0)."""
    coat, belly = "#1b2433", T["snow"]
    return (f'<path d="M-13 0C-17 -16 -14 -33 0 -40C14 -36 17 -16 13 0Z" fill="{coat}"/>'
            f'<path d="M-13 -1C-16 -14 -13 -24 -4 -26C4 -22 5 -8 2 0Z" fill="{belly}"/>'
            f'<path d="M-12 -31C-10 -25 -4 -25 -2 -30C-3 -35 -9 -36 -12 -31Z" fill="{belly}"/>'
            f'<circle cx="-6.5" cy="-31" r="1.7" fill="{coat}"/>'
            f'<path d="M-11 -29.5L-20 -27L-10.5 -25.5Z" fill="{T["amber_deep"]}"/>'
            f'<path d="M-13 -23Q0 -17 13 -22L12.5 -17.5Q0 -13 -12.5 -18.5Z" fill="{T["teal"]}"/>'
            f'<path class="flutter" d="M11 -21L26 -25L27 -19L12 -17Z" fill="{T["teal_deep"]}"/>'
            f'<path d="M4 -15C-2 -13 -10 -12 -15 -13C-12 -8 -3 -7 5 -8Z" fill="{coat}"/>')


def _resurfacer(d: Doc, T: dict) -> tuple[str, str]:
    """A penguin drives an ice resurfacer from right to left. The clean ice it leaves behind is a
    sheet of the lake's own colour that covers the word. At rest all of it is off the picture.
    Returns (the clean ice, the machine), which move together: the lake's reflections go between."""
    x, y = W + 140.0, 508.0        # its headlight reaches 120 ahead of it
    gone = -(x + 180)
    away = lambda dx: f"transform:translateX({f(dx)}px)"
    d.style(f".resurfacer{{animation:wipe {f(LOOP)}s linear infinite}}"
            + keyframes("wipe", LOOP, [(0, away(0)), (WIPE_FROM, away(0)), (WIPE_TO, away(gone)), (LOOP, away(gone))])
            + ".wheel{animation:wheel 1.1s linear infinite}@keyframes wheel{to{transform:rotate(-360deg)}}"
              ".rumble{animation:rumble .32s ease-in-out infinite}@keyframes rumble{50%{transform:translateY(-1.4px)}}"
              ".flutter{transform-box:fill-box;transform-origin:0 50%;animation:flutter .5s ease-in-out infinite}"
              "@keyframes flutter{0%,100%{transform:skewY(-7deg)}50%{transform:skewY(9deg)}}")
    body, deep, light = T["mustard"], T["mustard_deep"], mix(T["mustard"], "#ffffff", 0.35)
    dark = "#1b2433"
    clean = poly_d([(118, 398 - y), (1400, 398 - y), (1400, 526 - y), (128, 526 - y)])
    wet = poly_d([(118, 398 - y), (140, 398 - y), (156, 526 - y), (128, 526 - y)])

    def wheel(cx, r):
        spokes = "".join(f"M{f(cx)} {f(-r)}L{f(cx + dx)} {f(-r + dy)}" for dx, dy in ((0, -r * 0.7), (r * 0.62, r * 0.35), (-r * 0.62, r * 0.35)))
        return (f'<circle cx="{f(cx)}" cy="{f(-r)}" r="{f(r)}" fill="{dark}"/><circle cx="{f(cx)}" cy="{f(-r)}" r="{f(r * 0.55)}" fill="{T["snow_mid"]}"/>'
                + pivot(cx, -r, "wheel", f'<path d="{spokes}" stroke="{dark}" stroke-width="2.6"/>'))

    outline = poly_d([(6, -16), (2, -50), (16, -82), (72, -78), (76, -52), (128, -48), (134, -14)])
    machine = (paper.cast(outline, 1)
               + f'<path d="{poly_d([(110, -22), (146, -20), (150, -2), (118, -2)])}" fill="{dark}"/>'
               + f'<path d="{poly_d([(6, -14), (2, -50), (126, -48), (134, -14)])}" fill="{body}"/>'
               + f'<path d="{poly_d([(6, -14), (4, -28), (131, -28), (134, -14)])}" fill="{deep}"/>'
               + f'<path d="{poly_d([(4, -50), (16, -82), (72, -78), (76, -50)])}" fill="{light}"/>'
               + f'<path d="{poly_d([(48, -50), (52, -79), (72, -78), (76, -50)])}" fill="{body}"/>'
               + f'<path d="M14 -80C20 -94 32 -90 38 -95C50 -98 58 -90 66 -88C74 -84 74 -76 72 -76L16 -80Z" fill="{T["snow"]}"/>'
               + f'<path d="M88 -48L82 -66M76 -69L89 -64" stroke="{dark}" stroke-width="3" stroke-linecap="round"/>'
               + f'<path d="{poly_d([(94, -48), (126, -48), (128, -72), (121, -72), (119, -55), (94, -55)])}" fill="{T["wood"]}"/>'
               + f'<circle cx="8" cy="-38" r="5" fill="{T["amber"]}"/>'
               + f'<path d="M130 -46V-92" stroke="{dark}" stroke-width="2"/>'
               + f'<path class="flutter" d="M131 -92L156 -85L131 -77Z" fill="{T["teal"]}"/>'
               + f'<g transform="translate(108 -54)">{_penguin(T)}</g>')
    beam = f'<path d="{poly_d([(6, -42), (-120, -20), (-120, 6), (6, -33)])}" fill="{T["amber"]}" fill-opacity=".3"/>'
    move = lambda inner: f'<g class="resurfacer"><g transform="translate({f(x)} {f(y)})">{inner}</g></g>'
    return (move(f'<path d="{clean}" fill="{T["ice"]}"/><path d="{wet}" fill="{T["ice_light"]}" fill-opacity=".8"/>'),
            move(f'<path d="{poly_d([(4, 0), (140, 0), (150, 9), (-6, 9)])}" fill="{paper.INK}" fill-opacity=".25"/>'
                 f'{beam}<g class="rumble">{machine}</g>{wheel(34, 15)}{wheel(102, 15)}'))


def hero(T: dict) -> str:
    d = Doc(W, H, "Smit Kohale: Data Analyst, Data Engineer, Applied ML",
            "A paper-cut winter night: northern lights over folded-paper mountains, a cabin with lit windows, and a "
            "frozen lake. Grace, Smit's robot, skates across the lake in a mustard hat and cuts the word hello into the "
            "ice in one line. She hops and waves; then a penguin on an ice resurfacer wipes the ice clean and she starts again.",
            seed=21)
    rng = d.rng
    fr, bold, text = display(), sans(700), sans(500)
    fit("hero", "the name", fr.width(NAME, NAME_SIZE), TEXT_RIGHT - LEFT)
    fit("hero", "the roles", bold.width(ROLES, 20, 0.14), TEXT_RIGHT - LEFT)
    for line in TAGLINE:
        fit("hero", "a tagline line", text.width(line, 25), TEXT_RIGHT - LEFT)

    s = [rounded(W, H, CORNER) + f' fill="{T["sky"][0]}"/>']
    s += [paper.layer(paper.ridge(e, rng, step=16, jitter=0.9), W, 420, c, depth=1, lip=0.08)
          for e, c in zip(SKY, T["sky"][1:])]
    s.append(stars(d, T, 46, (20, 18, W - 20, 270), avoid=[(60, 42, 706, 292)], gap=34))
    s.append(aurora(d, T, [(-30, 74), (160, 60), (360, 84), (560, 62), (760, 40), (900, 52)],
                    [(-30, 20), (160, 62), (360, 56), (560, 66), (760, 50), (900, 10)], alpha=0.42, seconds=14))
    s.append(aurora(d, T, [(690, 236), (780, 190), (880, 176), (980, 214), (1080, 226), (1170, 160), (1240, 112), (1310, 118)],
                    [(690, 20), (780, 118), (880, 158), (980, 172), (1080, 178), (1170, 146), (1240, 110), (1310, 96)], seconds=11))
    s.append(paper.snowfall(d, (0, 20, W, 390), 34, T["snow_far"], size=(0.9, 1.7), speed=17))

    far, near = T["peaks_far"], T["peaks_near"]
    for x, y, a, b in ((50, 326, 150, 170), (250, 312, 160, 150), (455, 322, 150, 170), (640, 268, 170, 150), (1240, 222, 180, 160)):
        s.append(peak(T, far, x, y, a, b, 392, rng, snow=0.34))
    for x, y, a, b in ((800, 246, 150, 160), (1090, 236, 170, 190), (945, 178, 190, 200)):
        s.append(peak(T, near, x, y, a, b, 392, rng, snow=0.42))

    shore = paper.ridge(FAR_SHORE, rng, step=12, jitter=1)
    spots = [(x + rng.uniform(-6, 6), rng.uniform(24, 48)) for x in list(range(14, 520, 23)) + list(range(700, 1290, 21))]
    s.append(treeline(T, shore, spots, mix(T["pine"], T["sky"][2], 0.35), T["snow_far"]))
    s.append(paper.layer(shore, W, 420, T["snow_mid"], depth=1, lip=0.45))
    s.append(cabin(d, T, 612, height_at(shore, 612) + 13, 82))
    for x, h in ((520, 74), (548, 54), (684, 62), (712, 88)):
        base = height_at(shore, x) + 14
        s.append(paper.cast(paper.pine_outline_d(x, base, h), 1, strength=0.7) + paper.pine(d, T, x, base, h, jitter=0.5))

    run = skating.hello(WORD_X, WORD_Y, WORD_W, flat=0.285)
    ice, on_ice = _lake(d, T, rng)
    clean_ice, machine = _resurfacer(d, T)
    s += [ice, _hello(d, T, run), clean_ice, on_ice, machine, _skater(d, T, run)]

    bank = paper.ridge(BANK, rng, step=11, jitter=1.2)
    for x, base, h in ((10, 534, 182), (62, 535, 98), (1268, 534, 218), (1224, 536, 72)):
        s.append(paper.cast(paper.pine_outline_d(x, base, h), 2) + paper.pine(d, T, x, base, h))
    s.append(paper.layer(bank, W, H, mix(T["snow"], T["snow_cool"], 0.45), depth=2, lip=0.6, corner=CORNER))
    s += [twigs(T, 186, 538, 34, rng), twigs(T, 1010, 546, 28, rng)]

    s.append(_name(d, T))
    s.append(bold.text(d, ROLES, LEFT + 2, 205, 20, T["amber"], tracking=0.14))
    s += [text.text(d, line, LEFT + 2, 248 + 33 * i, 25, T["cream"]) for i, line in enumerate(TAGLINE)]
    s.append(paper.snowfall(d, (0, 0, W, H), 30, T["snow"], size=(1.5, 3.1), speed=36))
    s.append(paper.grain(d, W, H, 0.24, CORNER))
    d.add("".join(s))
    return d.render()
