"""The project cards. The top of each is a small animated paper scene about the project (see
card_scenes.py); the snow in front of it is the sheet the words are printed on.

All sizes are in the card's own units. GitHub shows a project card about 390 px wide on a
desktop screen, so 24 units of text come out at about 15 px and 18 units at about 11 px.
"""
from __future__ import annotations

import random

from . import paper
from .card_scenes import SCENES
from .fit import fit, fit_lines, wrap
from .svg import Doc, f, mix, pivot, poly_d
from .typeset import display, sans

CARD_W, CARD_H = 640, 616
WIDE_W, WIDE_H = 1280, 424
PHONE_H = 764             # the wide card, stacked for a phone
WORDS_X = 582             # where the wide card's words begin
CORNER, PAD = 24, 36
TITLE, KICKER, BODY, NUMBER, LABEL, TOOLS = 46, 18, 24, 44, 18.5, 20
MAX_LINES, PHONE_LINES = 2, 3


def snow_paper(T: dict) -> str:
    """The sheet the words are on: a little bluer than snow, so it shows on a white page and
    doesn't glare on a dark one."""
    return mix(T["snow"], T["snow_cool"], 0.7)


def flag_w(text: str) -> float:
    return sans(700).width(text, 18, 0.08) + 40


def flag(d: Doc, T: dict, text: str, right: float, base: float, live: bool) -> str:
    """The project's status on a pennant planted in the snow, its tip at `right`."""
    d.once("flag", ".flag{animation:flag 2.4s ease-in-out infinite}@keyframes flag{0%,100%{transform:skewY(-2.2deg)}50%{transform:skewY(2.6deg)}}")
    w, h = flag_w(text), 34.0
    x, top = right - w, base - 62
    cloth, words = (mix(T["teal_deep"], paper.INK, 0.12), "#ffffff") if live else (T["amber"], T["ink"])
    shape = poly_d([(x, top), (right, top + 2), (right - 13, top + h / 2), (right, top + h - 2), (x, top + h)])
    return (f'<path d="M{f(x)} {f(base)}V{f(top - 7)}" stroke="{T["wood_deep"]}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<circle cx="{f(x)}" cy="{f(top - 9)}" r="4" fill="{T["mustard"]}"/>'
            + pivot(x, top + h / 2, "flag", paper.cast(shape, 1, strength=0.7) + f'<path d="{shape}" fill="{cloth}"/>'
                    + sans(700).text(d, text, x + 14, top + h / 2 + 6.5, 18, words, tracking=0.08))
            + f'<path d="M{f(x - 20)} {f(base + 3)}Q{f(x - 8)} {f(base - 9)} {f(x)} {f(base - 8)}T{f(x + 20)} {f(base + 3)}Z" fill="{T["snow"]}"/>')


def ski_tracks(T: dict, x0: float, x1: float, y: float) -> str:
    """Two thin parallel tracks across the snow, in place of a ruled line."""
    n = max(2, round((x1 - x0) / 90))
    step = (x1 - x0) / n
    def track(dy):
        return f"M{f(x0)} {f(y + dy)}" + "".join(f"q{f(step / 2)} {f(-4 if k % 2 else 4)} {f(step)} 0" for k in range(n))
    return f'<path d="{track(0)}{track(5)}" stroke="{T["snow_mid"]}" stroke-width="2" stroke-linecap="round"/>'


def _words(d: Doc, T: dict, p: dict, x: float, y: float, w: float, gap: float = 0.0, max_lines: int = MAX_LINES,
           flag_up: float = 0.0) -> str:
    """Title, kicker, tagline, three numbers and the tools, from `y` down, in a column `w` wide.
    `gap` spreads the blocks out. `flag_up` plants the flag higher; from 8 up, the kicker can run
    under it."""
    fr, bold, text = display(), sans(700), sans(500)
    card, right = p["title"], x + w
    status, live = p["status"]
    fit(card, "the title", fr.width(p["title"], TITLE), w - flag_w(status) - 18)
    fit(card, "the kicker", bold.width(p["kicker"], KICKER, 0.12), w if flag_up >= 8 else w - flag_w(status) - 18)
    fit_lines(card, p["tagline"], max_lines)
    for line in p["tagline"]:
        fit(card, "a tagline line", text.width(line, BODY), w)
    tools = "  ·  ".join(p["tags"])
    fit(card, "the row of tags", bold.width(tools, TOOLS), w)
    ink, soft, accent = T["ink"], T["ink_soft"], mix(T["teal_deep"], paper.INK, 0.3)
    y_tag = y + 72 + gap
    y_num = y_tag + 32 * (max_lines - 1) + 60 + gap
    out = [fr.text(d, p["title"], x, y, TITLE, ink),
           bold.text(d, p["kicker"], x + 1, y + 30, KICKER, accent, tracking=0.12),
           flag(d, T, status, right, y + 6 - flag_up, live)]
    out += [text.text(d, line, x, y_tag + 32 * i, BODY, soft) for i, line in enumerate(p["tagline"])]
    # each number gets the width it needs, and the room left over is shared out between them
    label_face = sans(600)
    needs = [max(fr.width(n, NUMBER), label_face.width(label, LABEL)) for n, label in p["stats"]]
    fit(card, "the row of numbers", sum(needs) + 18 * (len(needs) - 1), w)
    space = min(46.0, (w - sum(needs)) / max(1, len(needs) - 1))
    at = x
    for (number, label), need in zip(p["stats"], needs):
        out += [fr.text(d, number, at, y_num, NUMBER, ink), label_face.text(d, label, at + 1, y_num + 26, LABEL, T["muted"])]
        at += need + space
    out += [ski_tracks(T, x, right, y_num + 42 + gap * 0.5), sans(700).text(d, tools, x, y_num + 74 + gap, TOOLS, soft)]
    return "".join(out)


def _open(p: dict, w: float, h: float) -> Doc:
    if p["scene"] not in SCENES:
        raise ValueError(f'{p["title"]}: there is no scene called {p["scene"]!r}; there are {", ".join(SCENES)}')
    draw, story = SCENES[p["scene"]]
    return Doc(w, h, f'{p["title"]}: {p["kicker"].title()}', f'{" ".join(p["tagline"])} In the picture: {story}',
               seed=sum(map(ord, p["title"])))


def _back(T: dict, points: str) -> str:
    """The sheet behind the scene. It reaches only a little way under the snow: dark paper lying
    under the words right to the edge would show as a hairline around them."""
    return f'<path class="back" d="{points}" fill="{T["sky"][0]}"/>'


def _stacked(d: Doc, T: dict, p: dict, h: float, snow: int, scene: str, words) -> str:
    """A card with the scene above and the words on the snow below, which begins at about `snow`."""
    rng = random.Random(len(p["title"]))
    edge = paper.ridge([(-20, snow), (130, snow - 11 + rng.uniform(-6, 4)), (330, snow - 3 + rng.uniform(-5, 5)),
                        (520, snow - 11 + rng.uniform(-5, 5)), (660, snow)], rng, step=11, jitter=1.3)
    under = snow + 7
    d.add(_back(T, f"M0 {under}L0 24C0 10.7 10.7 0 24 0L{CARD_W - 24} 0C{CARD_W - 10.7} 0 {CARD_W} 10.7 {CARD_W} 24L{CARD_W} {under}Z"), scene,
          paper.layer(edge, CARD_W, h, snow_paper(T), depth=3, lip=0.8, corner=CORNER), words(), paper.grain(d, CARD_W, h, 0.2, CORNER))
    return d.render()


def project_card(T: dict, p: dict) -> str:
    """Half the page wide."""
    d = _open(p, CARD_W, CARD_H)
    return _stacked(d, T, p, CARD_H, 311, SCENES[p["scene"]][0](d, T), lambda: _words(d, T, p, PAD, 364, CARD_W - 2 * PAD))


def phone_card(T: dict, p: dict) -> str:
    """The wide card for a phone. Its tagline is broken into narrower lines."""
    d = _open(p, CARD_W, PHONE_H)
    room = CARD_W - 2 * PAD
    narrow = dict(p, tagline=wrap(sans(500), " ".join(p["tagline"]), BODY, room))
    return _stacked(d, T, p, PHONE_H, 418, SCENES[p["scene"]][0](d, T, CARD_W),
                    lambda: _words(d, T, narrow, PAD, 472, room, gap=2, max_lines=PHONE_LINES, flag_up=8))


def wide_card(T: dict, p: dict) -> str:
    """The full page wide: the scene on the left, the words on a snowdrift to its right."""
    d = _open(p, WIDE_W, WIDE_H)
    scene = SCENES[p["scene"]][0](d, T)
    rng = random.Random(len(p["title"]))
    drift = paper.cut_edge(paper.curve([(552, WIDE_H), (528, 372), (544, 280), (520, 190), (538, 96), (514, 0)], per=12), rng, 11, 1.3)
    drift[-1] = (drift[-1][0], 0.0)        # exactly at the top, where the corner's curve begins
    c = CORNER
    sheet = ("M" + "L".join(f"{f(x, 1)} {f(y, 1)}" for x, y in drift)
             + f"H{WIDE_W - c}A{c} {c} 0 0 1 {WIDE_W} {c}V{WIDE_H - c}A{c} {c} 0 0 1 {WIDE_W - c} {WIDE_H}Z")
    line = "M" + "L".join(f"{f(x, 1)} {f(y, 1)}" for x, y in drift)
    shade = "".join(f'<path d="{line}" transform="translate({-dx} 0)" stroke="{paper.INK}" stroke-width="{sw}" stroke-opacity="{a}"/>'
                    for sw, dx, a in ((7, 1.6, 0.2), (18, 4, 0.12), (34, 7, 0.07)))
    d.add(_back(T, f"M519 0L24 0C10.7 0 0 10.7 0 24L0 {WIDE_H - 24}L556 {WIDE_H - 24}L556 300L548 60Z"), scene, shade,
          f'<path d="{sheet}" fill="{snow_paper(T)}"/><path d="{line}" transform="translate(1.1 0)" stroke="{T["snow"]}" stroke-width="2.4"/>',
          _words(d, T, p, WORDS_X, 92, WIDE_W - WORDS_X - PAD, gap=14), paper.grain(d, WIDE_W, WIDE_H, 0.2, CORNER))
    return d.render()
