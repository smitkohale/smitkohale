"""The links under the banner: wooden signs hanging from a nail, swaying a little."""
from __future__ import annotations

import math

from . import paper
from .icons import ICONS, icon
from .svg import Doc, f, mix, pivot, poly_d
from .typeset import sans

SHOWN = 48                              # how tall the page shows them, in pixels: three fit side by side on a phone
H, NAIL, TOP, PLANK_H = 77.0, 7.0, 26.0, 43.0
SIZE, ICON, PAD, MARGIN = 23.0, 25.0, 12.0, 5.0
PLANK, WORDS = "wood", "cream"          # palette names


def link_sign(T: dict, label: str, icon_name: str) -> str:
    if icon_name not in ICONS:
        raise ValueError(f"sign {label!r}: no icon called {icon_name!r}; there are {', '.join(sorted(ICONS))}")
    face = sans(700)
    wide = PAD + ICON + 9 + face.width(label, SIZE) + PAD
    w = round(wide + 2 * MARGIN)
    d = Doc(w, H, label, f"A small wooden sign with snow on top: {label}.", seed=sum(map(ord, label)))
    rng = d.rng
    mid, x0, x1 = w / 2, MARGIN, w - MARGIN
    j = lambda: rng.uniform(-1.1, 1.1)
    board = [(x0 + 1.5, TOP + j()), (mid, TOP + j() * 0.6), (x1 - 1, TOP + j()), (x1 + 0.6, TOP + PLANK_H * 0.45), (x1 - 1.5, TOP + PLANK_H + j() * 0.6),
             (mid, TOP + PLANK_H + j() * 0.6), (x0 + 1, TOP + PLANK_H + j() * 0.6), (x0 - 0.6, TOP + PLANK_H * 0.55)]
    wood, deep = T[PLANK], T["wood_deep"]
    # the grain of the wood: a few long strokes
    lines = "".join(f"M{f(x0 + rng.uniform(4, wide * 0.3), 1)} {f(TOP + y, 1)}q{f(wide * 0.2, 1)} {f(rng.uniform(-1.6, 1.6), 1)} {f(wide * rng.uniform(0.36, 0.6), 1)} 0"
                    for y in (11.5, 20, 29.5, 36))
    n = max(6, round(wide / 15))
    crest = [(x0 - 1.5 + (wide + 3) * k / n, TOP - (0.5 if k in (0, n) else rng.uniform(3.4, 6.6))) for k in range(n + 1)]
    under = [(x0 - 1.5 + (wide + 3) * k / n, TOP + (1 if k in (0, n) else rng.uniform(1.4, 6.4) if k % 2 else rng.uniform(1, 2.6))) for k in range(n, -1, -1)]
    snow = poly_d(paper.curve(crest, per=4) + paper.curve(under, per=4))
    grip = wide * 0.3
    string = f"M{f(mid - grip)} {f(TOP + 5)}L{f(mid)} {f(NAIL)}L{f(mid + grip)} {f(TOP + 5)}"
    d.once("hang", "@keyframes hang{0%,100%{transform:rotate(-1.9deg)}50%{transform:rotate(1.9deg)}}.hang{animation:hang 3.8s ease-in-out infinite}")
    sign = (f'<path d="{string}" stroke="{T["snow_far"]}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>'
            + paper.cast(poly_d(board), 1)
            + f'<path d="{poly_d(board)}" fill="{wood}"/>'
            f'<path d="{poly_d([(x0 + 0.6, TOP + PLANK_H - 5), (x1 - 0.8, TOP + PLANK_H - 5), (x1 - 1.5, TOP + PLANK_H + 0.4), (x0 + 1, TOP + PLANK_H + 0.4)])}" fill="{deep}"/>'
            f'<path d="{lines}" stroke="{mix(wood, deep, 0.6)}" stroke-width="1.5" stroke-linecap="round"/>'
            f'<path d="{snow}" transform="translate(0 1.7)" fill="{T["snow_mid"]}"/><path d="{snow}" fill="{T["snow"]}"/>'
            + icon(d, icon_name, T["amber"], x0 + PAD - 4, TOP + PLANK_H / 2 - ICON / 2 - 0.5, ICON + 3)
            + face.text(d, label, x0 + PAD + ICON + 8, TOP + PLANK_H / 2 + SIZE * 0.34, SIZE, T[WORDS]))
    start = -math.fmod(sum(map(ord, label)) * 0.37, 3.8)       # so that they don't sway in step
    d.add(pivot(mid, NAIL, "hang", sign, style=f"animation-delay:{f(start)}s"),
          f'<circle cx="{f(mid)}" cy="{f(NAIL)}" r="4.2" fill="{T["snow_far"]}"/><circle cx="{f(mid - 1)}" cy="{f(NAIL - 1.2)}" r="1.6" fill="{T["snow"]}"/>')
    return d.render()
