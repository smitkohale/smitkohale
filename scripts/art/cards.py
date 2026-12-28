"""The project cards. The top of each is a small animated paper scene about the project (see
card_scenes.py); the snow in front of it is the sheet the words are printed on.

All sizes are in the card's own units. On a desktop the page has to show a project card SHOWN px
wide (24 units of text come out at 15 px; see DESK); on a phone it is as wide as the column, which
is only 309 px. So phones get cards of their own, with bigger words (see PHONE) and a line for each
number.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from . import paper
from .card_scenes import SCENES
from .fit import fit, fit_lines, wrap
from .svg import Doc, f, mix, pivot, poly_d
from .typeset import display, sans

CARD_W, CARD_H = 640, 616
WIDE_W, WIDE_H = 1280, 424
WORDS_X = 582             # where the wide card's words begin
CORNER, PAD = 24, 36
SHOWN, WIDE_SHOWN = 404, 820             # px on the page. With their room, two cards and a space are as wide as the wide card.
BESIDE = 4                               # px of room on either side of a project card, for the page to give ...
PHONE_SHARE = 97                         # ... so on a phone, a card is this many % of the column wide
BELOW, PHONE_BELOW = 12.7, 21.5          # room under a card, part of the picture: 8 px on a desktop, 10 px on a phone
SNOW = {"shop": 418}      # where the snow begins in front of a scene on a stacked card; 311 in front of the others


@dataclass(frozen=True)
class Print:
    """The sizes of the words on a card."""
    title: float
    kicker: float
    flag: float
    body: float
    step: float           # from one line of the tagline to the next
    lines: int            # how many it may have
    number: float
    label: float
    tools: float


DESK = Print(title=46, kicker=18, flag=18, body=24, step=32, lines=2, number=44, label=18.5, tools=20)
PHONE = Print(title=49, kicker=23, flag=22.5, body=28, step=37, lines=3, number=42, label=26, tools=24)


def snow_paper(T: dict) -> str:
    """The sheet the words are on: a little bluer than snow, so it shows on a white page and
    doesn't glare on a dark one."""
    return mix(T["snow"], T["snow_cool"], 0.7)


def flag_w(text: str, size: float) -> float:
    return sans(700).width(text, size, 0.08) + 40 * size / 18


def flag(d: Doc, T: dict, text: str, right: float, base: float, live: bool, size: float) -> str:
    """The project's status on a pennant planted in the snow, its tip at `right`."""
    d.once("flag", ".flag{animation:flag 2.4s ease-in-out infinite}@keyframes flag{0%,100%{transform:skewY(-2.2deg)}50%{transform:skewY(2.6deg)}}")
    k = size / 18
    w, h = flag_w(text, size), 34.0 * k
    x, top = right - w, base - 62 * k
    cloth, words = (mix(T["teal_deep"], paper.INK, 0.12), "#ffffff") if live else (T["amber"], T["ink"])
    shape = poly_d([(x, top), (right, top + 2), (right - 13, top + h / 2), (right, top + h - 2), (x, top + h)])
    return (f'<path d="M{f(x)} {f(base)}V{f(top - 7)}" stroke="{T["wood_deep"]}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<circle cx="{f(x)}" cy="{f(top - 9)}" r="4" fill="{T["mustard"]}"/>'
            + pivot(x, top + h / 2, "flag", paper.cast(shape, 1, strength=0.7) + f'<path d="{shape}" fill="{cloth}"/>'
                    + sans(700).text(d, text, x + 14 * k, top + h / 2 + 6.5 * k, size, words, tracking=0.08))
            + f'<path d="M{f(x - 20)} {f(base + 3)}Q{f(x - 8)} {f(base - 9)} {f(x)} {f(base - 8)}T{f(x + 20)} {f(base + 3)}Z" fill="{T["snow"]}"/>')


def ski_tracks(T: dict, x0: float, x1: float, y: float) -> str:
    """Two thin parallel tracks across the snow, in place of a ruled line."""
    n = max(2, round((x1 - x0) / 90))
    step = (x1 - x0) / n
    def track(dy):
        return f"M{f(x0)} {f(y + dy)}" + "".join(f"q{f(step / 2)} {f(-4 if k % 2 else 4)} {f(step)} 0" for k in range(n))
    return f'<path d="{track(0)}{track(5)}" stroke="{T["snow_mid"]}" stroke-width="2" stroke-linecap="round"/>'


def _head(d: Doc, T: dict, p: dict, size: Print, x: float, y: float, w: float, y_kicker: float, y_tag: float, flag_base: float) -> str:
    """Title, kicker, flag and tagline, in a column `w` wide."""
    fr, bold, text = display(), sans(700), sans(500)
    card, (status, live) = p["title"], p["status"]
    left_of_flag = w - flag_w(status, size.flag) - 18
    under_flag = flag_base + 3 <= y_kicker - 0.75 * size.kicker       # the kicker runs below the foot of the flag
    fit(card, "the title", fr.width(p["title"], size.title), left_of_flag)
    fit(card, "the kicker", bold.width(p["kicker"], size.kicker, 0.12), w if under_flag else left_of_flag)
    fit_lines(card, p["tagline"], size.lines)
    for line in p["tagline"]:
        fit(card, "a tagline line", text.width(line, size.body), w)
    accent = mix(T["teal_deep"], paper.INK, 0.3)
    return (fr.text(d, p["title"], x, y, size.title, T["ink"]) + bold.text(d, p["kicker"], x + 1, y_kicker, size.kicker, accent, tracking=0.12)
            + flag(d, T, status, x + w, flag_base, live, size.flag)
            + "".join(text.text(d, line, x, y_tag + size.step * i, size.body, T["ink_soft"]) for i, line in enumerate(p["tagline"])))


def _tools(d: Doc, T: dict, p: dict, size: Print, x: float, y: float, w: float, y_tracks: float) -> str:
    """The tools, under a pair of ski tracks."""
    row = "  ·  ".join(p["tags"])
    fit(p["title"], "the row of tags", sans(700).width(row, size.tools), w)
    return ski_tracks(T, x, x + w, y_tracks) + sans(700).text(d, row, x, y, size.tools, T["ink_soft"])


def _words(d: Doc, T: dict, p: dict, x: float, y: float, w: float, gap: float = 0.0) -> str:
    """All the words of a card on a desktop, from `y` down, in a column `w` wide. `gap` spreads
    the blocks out."""
    size, fr, face = DESK, display(), sans(600)
    y_tag = y + 72 + gap
    y_num = y_tag + size.step * (size.lines - 1) + 60 + gap
    out = [_head(d, T, p, size, x, y, w, y + 30, y_tag, y + 6)]
    # each number gets the width it needs, and the room left over is shared out between them
    needs = [max(fr.width(n, size.number), face.width(label, size.label)) for n, label in p["stats"]]
    fit(p["title"], "the row of numbers", sum(needs) + 18 * (len(needs) - 1), w)
    space = min(46.0, (w - sum(needs)) / max(1, len(needs) - 1))
    at = x
    for (number, label), need in zip(p["stats"], needs):
        out += [fr.text(d, number, at, y_num, size.number, T["ink"]), face.text(d, label, at + 1, y_num + 26, size.label, T["muted"])]
        at += need + space
    out.append(_tools(d, T, p, size, x, y_num + 74 + gap, w, y_num + 42 + gap * 0.5))
    return "".join(out)


def _phone_words(p: dict, x: float, y: float, w: float):
    """The words of a card on a phone, from `y` down: how far down they go, and what draws them."""
    size, fr, face = PHONE, display(), sans(600)
    p = dict(p, tagline=wrap(sans(500), " ".join(p["tagline"]), size.body, w))
    y_tag = y + 86
    y_num = y_tag + size.step * (len(p["tagline"]) - 1) + 62
    y_tracks = y_num + 47 * (len(p["stats"]) - 1) + 28

    def draw(d: Doc, T: dict) -> str:
        out = [_head(d, T, p, size, x, y, w, y + 36, y_tag, y - 1)]
        column = max(fr.width(n, size.number) for n, _ in p["stats"]) + 20
        for k, (number, label) in enumerate(p["stats"]):
            fit(p["title"], "a number with its label", column + face.width(label, size.label), w)
            out += [fr.text(d, number, x, y_num + 47 * k, size.number, T["ink"]), face.text(d, label, x + column, y_num + 47 * k - 1, size.label, T["muted"])]
        out.append(_tools(d, T, p, size, x, y_tracks + 40, w, y_tracks))
        return "".join(out)
    return y_tracks + 40 + 28, draw


def _open(p: dict, w: float, h: float, below: float = BELOW) -> Doc:
    if p["scene"] not in SCENES:
        raise ValueError(f'{p["title"]}: there is no scene called {p["scene"]!r}; there are {", ".join(SCENES)}')
    _, story = SCENES[p["scene"]]
    return Doc(w, h, f'{p["title"]}: {p["kicker"].title()}', f'{" ".join(p["tagline"])} In the picture: {story}',
               seed=sum(map(ord, p["title"])), below=below)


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
    """Any project's card for a phone: as tall as its words need."""
    snow = SNOW.get(p["scene"], 311)
    h, words = _phone_words(p, PAD, snow + 60, CARD_W - 2 * PAD)
    d = _open(p, CARD_W, h, PHONE_BELOW)
    draw = SCENES[p["scene"]][0]
    scene = draw(d, T, CARD_W) if p["scene"] in SNOW else draw(d, T)
    return _stacked(d, T, p, h, snow, scene, lambda: words(d, T))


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
