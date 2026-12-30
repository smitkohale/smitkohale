"""Section headings: the title cut from ice with snow on its letters, standing in a snowdrift that runs
the whole width of the page, and beside it a small scene of its own (heading_scenes.py). They lie
straight on the page, without a background, so each is drawn once for dark pages and once for light ones.

A phone shows the same file a third as wide. A rule in the picture looks at how wide it is shown: on a
narrow screen it draws the title larger and leaves out the part of the scene that stands in its way.

`heading` refuses (ValueError) a title that would run into its scene, on either screen.
"""
from __future__ import annotations

import math
import random

from . import paper
from .fit import fit
from .heading_scenes import H, SCENES, SNOW, W
from .snowcap import snow_letters
from .svg import Doc, f, poly_d
from .typeset import display

SIZE, BASE, LEFT = 56, 103, 4       # the title: its size, baseline and left edge
NARROW, LARGER = 600, 1.42          # shown at most this many pixels wide, the title is this much larger

# the words: their face, and the deeper sheet behind it
LETTERS = {"dark": ("#bfe4f3", "#3d8fb0"), "light": ("#1f6587", "#a9cbe0")}


def _palette(T: dict, mode: str) -> dict:
    """The theme's colours, moved where they would vanish into the page, and a few of the scenes' own."""
    if mode == "dark":
        return dict(T, pine="#1d5660", pine_light="#2f7d87", drift=T["snow"], under=T["snow_mid"], line=T["snow_far"], coat="#5470a3",
                    trousers="#7f97c4", twig="#a8745a", pole=T["snow_mid"], haze="#1b2740", cloud="#26334e")
    return dict(T, snow="#e6eff9", snow_cool="#d6e3f1", snow_mid="#a9c3de", drift="#dbe7f4", under="#a9c3de", line=T["ink_soft"], coat="#22304d",
                trousers="#22304d", twig="#5a3a33", pole=T["ink_soft"], haze="#eef4fb", cloud="#d9e5f2")


def _drift(T: dict, rng: random.Random) -> str:
    """The bank of snow everything stands in."""
    top = paper.ridge(SNOW, rng, 11, 0.8)
    under = paper.ridge([SNOW[-1], (796, 116.5), (640, 119), (430, 118), (210, 118), (50, 116.5), SNOW[0]], rng, 14, 0.8)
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


def heading(T: dict, title: str, mode: str, scene: str) -> str:
    """The heading `title` for a "dark" or a "light" page, with the scene of that name beside it."""
    if scene not in SCENES:
        raise ValueError(f"heading {title!r}: no scene called {scene!r}; there are {', '.join(sorted(SCENES))}")
    what = SCENES[scene]
    face = display()
    fit(f"heading {title!r}", "the title", LEFT + face.width(title, SIZE), what.left)
    fit(f"heading {title!r} on a narrow screen", "the title", LEFT + face.width(title, SIZE) * LARGER, what.left_narrow)
    P = _palette(T, mode)
    front, side = LETTERS[mode]
    d = Doc(W, H, title, what.story, seed=sum(map(ord, title)))
    # larger, but still standing on the same spot
    d.style(f"@media(max-width:{NARROW}px){{.words{{transform:translate({f(LEFT * (1 - LARGER))}px,{f(BASE * (1 - LARGER))}px) scale({LARGER})}}.more{{display:none}}}}")
    beside, rest = what.draw(d, P)
    words = (face.text(d, title, LEFT + 2.4, BASE + 3, SIZE, side) + face.text(d, title, LEFT, BASE, SIZE, front) + _heaps(P, d.rng, title)
             + snow_letters(d, face, title, LEFT, BASE, SIZE, P["snow"], P["snow_mid"], fall=True, start=0.2, step=0.07))
    d.add(f'<g class="more">{beside}</g>', rest, _drift(P, d.rng), f'<g class="words">{words}</g>')
    return d.render()
