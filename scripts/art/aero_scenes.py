"""The Frutiger Aero version of every profile image: a sunny glossy landscape,
frosted glass panels, Aqua gel and bubbles. Same file names and sizes as the
Halloween set, so the page template fits both."""
from __future__ import annotations

from . import aero_kit as k
from . import motifs as m
from .button import BUTTON_CSS
from .fit import fit, fit_lines
from .grace import grace
from .icons import icon
from .svg import Doc, f, mix
from .typeset import sans

W, H = 1280, 440


def _frame(d: Doc, T: dict, w: float, h: float, rx: float) -> str:
    """A bright glassy rim around a whole image."""
    rim = d.linear([(0, "#ffffff", 0.95), (0.45, "#ffffff", 0.35), (1, T["blue"], 0.45)])
    return (f'<rect x="1" y="1" width="{f(w - 2)}" height="{f(h - 2)}" rx="{f(rx - 1)}" stroke="{rim}" stroke-width="2"/>'
            f'<rect x=".5" y=".5" width="{f(w - 1)}" height="{f(h - 1)}" rx="{f(rx - 0.5)}" stroke="{T["shadow"]}" stroke-opacity=".25"/>')


def hero(T: dict) -> str:
    d = Doc(W, H, "Smit Kohale: Data Analyst, Data Engineer, Applied ML",
            "A sunny Frutiger Aero landscape: glossy green hills over a lake, clouds, light ribbons and "
            "rising bubbles, with the name on a frosted glass panel.", seed=41)
    clip = d.uid("clip")
    d.define(f'<clipPath id="{clip}"><rect width="{W}" height="{H}" rx="28"/></clipPath>')
    name, label, body = sans(600), sans(600), sans(500)
    roles = "DATA ANALYST  ·  DATA ENGINEER  ·  APPLIED ML"
    px, py, pad = 48, 52, 44
    pw = max(name.width("Smit Kohale", 100), label.width(roles, 20, 0.14)) + pad * 2
    ph = 336
    sun_x, sun_y = 1140, 96
    panel = (px - 14, py - 14, px + pw + 14, py + ph + 14)

    hills = k.hills(d, T, [
        ([(-20, 318), (140, 296), (330, 306), (520, 286), (720, 300), (900, 274), (1080, 290), (1300, 268)], H, T["hills"][0]),
        ([(-20, 348), (180, 324), (420, 342), (660, 316), (880, 336), (1100, 308), (1300, 330)], H, T["hills"][1]),
    ])
    scene = [
        k.sky(d, T, W, H),
        k.ribbons(d, T, W, H),
        k.sun(d, T, sun_x, sun_y, 36, toward=(760, 420)),
        k.clouds(d, T, [(330, 76, 0.62), (790, 120, 0.6), (1010, 214, 0.42), (1222, 262, 0.3)]),
        hills,
        k.lake(d, T, (0, 370, W, H), sun_x=sun_x, reflect=hills),
        k.bubbles(d, T, (720, 110, W - 10, H - 6), 14, (5, 20), avoid=[(sun_x, sun_y, 64), panel]),
    ]
    m.need(d, "tw")
    sparkles = "".join(m.sparkle(x, y, r, "#ffffff", "tw", f"animation-delay:{f(delay)}s")
                       for x, y, r, delay in ((px + pw - 6, py + 6, 13, 0), (px + 10, py + ph - 4, 8, -1.4),
                                              (928, 70, 9, -0.7), (700, 248, 7, -2.1)))

    x = px + pad
    hello, _ = k.capsule(d, T, x, py + 34, "HELLO, I'M", 14, T["aqua"], tracking=0.18)
    name_fill = name.text_gradient(d, [(0, "#3a9cf5"), (0.45, "#1462c4"), (1, "#0b2c66")])
    glow = k.blur(d, 7)
    text = [
        hello,
        name.text(d, "Smit Kohale", x - 3, py + 170, 100, "#ffffff", attrs=f'opacity=".95" filter="{glow}"'),
        name.text(d, "Smit Kohale", x - 3, py + 172, 100, "#ffffff", attrs='opacity=".9"'),
        name.text(d, "Smit Kohale", x - 3, py + 170, 100, name_fill),
        label.text(d, roles, x, py + 216, 20, T["ink_soft"], tracking=0.14),
        f'<rect x="{f(x)}" y="{f(py + 236)}" width="{f(pw - pad * 2)}" height="1.5" fill="{d.linear([(0, T["blue"], 0.55), (1, T["blue"], 0)], 0, 0, 1, 0)}"/>',
        body.text(d, "I turn messy, real-world data into systems", x, py + 270, 21, mix(T["muted"], T["ink"], 0.35)),
        body.text(d, "that catch what people miss.", x, py + 299, 21, mix(T["muted"], T["ink"], 0.35)),
    ]
    d.add(f'<g clip-path="url(#{clip})">', *scene, k.glass(d, T, px, py, pw, ph, 26), *text, sparkles, "</g>",
          _frame(d, T, W, H, 28))
    return d.render()


BW, BH = 640, 220
PILL = (14, 56, 626, 204)  # x0, y0, x1, y1
SPLIT = 246  # where Grace's warm card meets the gel speech bubble


def theme_button(T: dict) -> str:
    d = Doc(BW, BH, "Click me to change the theme",
            "Grace, a small low-poly robot, waves next to a glossy blue Aqua button that says: click me to change the theme.",
            seed=9)
    d.style(BUTTON_CSS)
    x0, y0, x1, y1 = PILL
    r = (y1 - y0) / 2
    pill = d.uid("pill")
    d.define(f'<clipPath id="{pill}"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{f(r)}"/></clipPath>')
    warm = d.linear([(0, "#dccfc5"), (1, "#f6e9de")])  # Grace's card colours, from her design guide
    lamp = d.radial([(0, "#fffaf2", 0.95), (1, "#fffaf2", 0)])
    sheen = d.linear([(0, "#ffffff", 0.75), (0.5, "#ffffff", 0.12), (1, "#ffffff", 0)])

    # The gel side is a speech bubble with a rounded edge and a little tail pointing back at Grace.
    sx = SPLIT + 4
    speech_d = (f"M{sx + 18} {y0}H{x1 + 2}V{y1}H{sx + 18}Q{sx} {y1} {sx} {y1 - 18}V150"
                f"L{SPLIT - 24} 129L{sx} 112V{y0 + 18}Q{sx} {y0} {sx + 18} {y0}Z")
    base = d.linear([(0, mix(T["gel_top"], "#ffffff", 0.14)), (0.5, T["gel_top"]), (1, T["gel_bottom"])])
    glow = d.radial([(0, mix(T["gel_bottom"], "#ffffff", 0.6), 0.95), (1, T["gel_bottom"], 0)], cx=0.55, cy=1.08, r=0.6)
    gloss = d.linear([(0, "#ffffff", 0.88), (1, "#ffffff", 0.1)])
    edge = mix(T["gel_top"], "#001a3d", 0.4)
    speech = (f'<path d="{speech_d}" fill="{base}"/><path d="{speech_d}" fill="{glow}"/>'
              f'<rect x="{sx + 14}" y="{y0 + 5}" width="{x1 - 30 - sx - 14}" height="50" rx="25" fill="{gloss}"/>'
              f'<path d="{speech_d}" stroke="{edge}" stroke-opacity=".55"/>')

    tx = SPLIT + 44
    face, sub = sans(600), sans(600)
    shadow = k.blur(d, 2)
    deep = mix(T["gel_top"], "#001a3d", 0.55)
    words = (face.text(d, "click me!", tx, 142, 52, deep, each="lw", step=0.07, attrs=f'opacity=".55" filter="{shadow}"')
             + face.text(d, "click me!", tx, 140, 52, "#ffffff", each="lw", step=0.07)
             + sub.text(d, "to change the theme", tx + 2, 177, 21.5, "#e2f6ff", tracking=0.01))
    word_box = (tx - 6, 96, tx + face.width("click me!", 52) + 8, 148)
    sub_box = (tx - 4, 158, tx + sub.width("to change the theme", 21.5, 0.01) + 6, 184)
    bubbles = k.bubbles(d, T, (sx + 16, y0 + 10, x1 - 34, y1 - 8), 7, (3.5, 9), avoid=[word_box, sub_box])
    sparkles = "".join(
        m.sparkle(x, y, sz, "#ffffff", "spk", f"transform-box:fill-box;transform-origin:center;animation-delay:{f(dl)}s")
        for x, y, sz, dl in ((566, 96, 7, 0), (300, 82, 5, -0.8), (592, 168, 5, -1.6), (520, 70, 4, -2.1)))

    # Grace stands on her card, her head poking out above the button.
    s = 0.2
    mascot = f'<g transform="translate({f(128 - 690 * s)} {f(197 - 958 * s)}) scale({s})">{grace(d, T, hat=False)}</g>'
    halo = k.blur(d, 9)
    rim = d.linear([(0, "#ffffff", 0.95), (0.5, "#ffffff", 0.35), (1, T["blue"], 0.6)])
    d.add(
        f'<rect x="{x0}" y="{y0 + 8}" width="{x1 - x0}" height="{y1 - y0}" rx="{f(r)}" fill="{T["aqua"]}" opacity=".4" filter="{halo}"/>',
        f'<g clip-path="url(#{pill})">',
        f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{warm}"/>',
        f'<ellipse cx="128" cy="112" rx="118" ry="88" fill="{lamp}"/>',
        f'<rect x="{x0}" y="{y0}" width="{SPLIT - x0}" height="{(y1 - y0) / 2}" fill="{sheen}"/>',
        speech, bubbles, sparkles, words,
        "</g>",
        f'<rect class="pulse" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{f(r)}" stroke="{T["aqua"]}" fill="none"/>',
        f'<rect x="{x0 + 1}" y="{y0 + 1}" width="{x1 - x0 - 2}" height="{y1 - y0 - 2}" rx="{f(r - 1)}" stroke="{rim}" stroke-width="2.5"/>',
        mascot,
    )
    return d.render()


# ----- cards: a sky-blue title bar over a frosted glass panel --------------------------------

ORB_TINTS = {"shield": "green", "magnifier": "orange", "globe": "violet", "grace": "#26b2b4", "block": "pink"}
STAT_FILL = [(0, "#3a9cf5"), (0.5, "#1462c4"), (1, "#0b2c66")]


def _tint(T: dict, key: str) -> str:
    return key if key.startswith("#") else T[key]


def _card(d: Doc, T: dict, w: float, h: float, bar: float, rx: float = 24, avoid=(), clear_x: float = 0) -> tuple[str, str]:
    """Opening and closing markup of a card: blue sky with a glossy title bar, light ribbons
    and bubbles (kept right of `clear_x`, where the title ends), and a frosted glass panel under the bar."""
    clip = d.uid("card")
    d.define(f'<clipPath id="{clip}"><rect width="{f(w)}" height="{f(h)}" rx="{f(rx)}"/></clipPath>')
    sky = d.linear([(0, T["sky0"]), (0.5, T["sky1"]), (1, T["sky2"])])
    glare = d.radial([(0, "#ffffff", 0.5), (1, "#ffffff", 0)])
    gloss = d.linear([(0, "#ffffff", 0.42), (1, "#ffffff", 0)])
    start = (f'<g clip-path="url(#{clip})"><rect width="{f(w)}" height="{f(h)}" fill="{sky}"/>'
             f'<ellipse cx="{f(w * 0.86)}" cy="-10" rx="{f(w * 0.3)}" ry="{f(bar * 0.9)}" fill="{glare}"/>'
             + k.ribbons(d, T, w, h)
             + k.bubbles(d, T, (max(w * 0.6, clear_x), 6, w - 10, bar - 8), 6 if w < 900 else 10, (3, 9), avoid=avoid)
             + f'<rect width="{f(w)}" height="{f(bar * 0.48)}" fill="{gloss}"/>'
             + k.glass(d, T, 10, bar - 6, w - 20, h - bar - 4, 18))
    return start, "</g>" + _frame(d, T, w, h, rx)


def _title(d: Doc, T: dict, p: dict, x: float, y: float) -> str:
    """Card title in white with a soft navy shadow, and the kicker under it."""
    face = sans(600)
    shade = k.blur(d, 2.5)
    return (face.text(d, p["title"], x, y + 1.5, 33, T["shadow"], attrs=f'opacity=".55" filter="{shade}"')
            + face.text(d, p["title"], x, y, 33, "#ffffff")
            + face.text(d, p["kicker"], x + 1, y + 26, 13, "#dff4ff", tracking=0.16))


def _title_end(p: dict, x: float) -> float:
    face = sans(600)
    return x + max(face.width(p["title"], 33), face.width(p["kicker"], 13, 0.16)) + 22


def _status_w(text: str) -> float:
    size = 12.5
    return sans(600).width(text, size, 0.12) - size * 0.12 + 42


def _status(d: Doc, T: dict, x_right: float, y: float, text: str, live: bool) -> tuple[str, tuple]:
    """A small gel pill with a blinking light: green when live, orange otherwise. Returns (markup, box)."""
    d.once("dot", "@keyframes dot{0%,100%{opacity:1}50%{opacity:.3}}.dot{animation:dot 1.8s ease-in-out infinite}")
    face = sans(600)
    size, h = 12.5, 26
    w = _status_w(text)
    x = x_right - w
    tint = T["green"] if live else T["orange"]
    base = y + h / 2 + face.cap * size / face.upm / 2
    markup = (k.gel(d, x, y, w, h, mix(tint, "#00132e", 0.15), mix(tint, "#ffffff", 0.35), shine=0.5)
              + f'<circle class="dot" cx="{f(x + 15)}" cy="{f(y + h / 2)}" r="4.5" fill="#ffffff"/>'
              + face.text(d, text, x + 27, base + 1, size, mix(tint, "#001226", 0.6), tracking=0.12, attrs='opacity=".5"')
              + face.text(d, text, x + 27, base, size, "#ffffff", tracking=0.12))
    return markup, (x - 8, y - 6, x_right + 8, y + h + 6)


def _tags_w(tags) -> float:
    """Width of a row of tag capsules set 8 apart."""
    return sum(k.capsule_width(t, 14) for t in tags) + 8 * max(0, len(tags) - 1)


def _check_text(p: dict, title_x: float, title_end: float, max_lines: int, text_room: float) -> None:
    """Stops the build when the title, tagline or tags of card `p` won't fit (see fit.py)."""
    face, body, card = sans(600), sans(500), p["title"]
    fit(card, "the title", max(face.width(p["title"], 33), face.width(p["kicker"], 13, 0.16)), title_end - title_x)
    fit_lines(card, p["tagline"], max_lines)
    for line in p["tagline"]:
        fit(card, "a tagline line", body.width(line, 19), text_room)
    fit(card, "the row of tags", _tags_w(p["tags"]), text_room)


def _tags(d: Doc, T: dict, tags, x: float, y: float) -> str:
    out = []
    for tag in tags:
        markup, w = k.capsule(d, T, x, y, tag, 14, T["blue"])
        out.append(markup)
        x += w + 8
    return "".join(out)


CARD_W, CARD_H = 600, 344


def project_card(T: dict, p: dict) -> str:
    d = Doc(CARD_W, CARD_H, f'{p["title"]}: {p["kicker"].title()}', " ".join(p["tagline"]), seed=sum(map(ord, p["title"])))
    face, body = sans(600), sans(500)
    col_w = (CARD_W - 68) / max(1, len(p.get("stats", [])))
    for num, label in p.get("stats", []):
        fit(p["title"], f'the stat "{num} / {label}"', max(face.width(num, 34), face.width(label, 14.5, 0.02)), col_w - 10)
    _check_text(p, 116, CARD_W - 24 - (_status_w(p["status"][0]) + 14 if p.get("status") else 0), 2, CARD_W - 68)
    status, box = _status(d, T, CARD_W - 24, 22, *p["status"]) if p.get("status") else ("", (CARD_W, 0, CARD_W, 0))
    start, end = _card(d, T, CARD_W, CARD_H, 112, avoid=[box], clear_x=_title_end(p, 116))
    stat_fill = face.text_gradient(d, STAT_FILL)
    rule = d.linear([(0, T["blue"], 0.4), (1, T["blue"], 0)], 0, 0, 1, 0)
    parts = [start, status, k.orb(d, T, 62, 56, 33, p["icon"], tint=_tint(T, ORB_TINTS.get(p["icon"], "blue"))),
             _title(d, T, p, 116, 58)]
    for i, line in enumerate(p["tagline"]):
        parts.append(body.text(d, line, 34, 150 + i * 27, 19, T["ink_soft"]))
    parts.append(f'<rect x="34" y="196" width="{CARD_W - 68}" height="1.2" fill="{rule}"/>')
    for i, (num, label) in enumerate(p.get("stats", [])):
        x = 34 + i * col_w
        parts.append(face.text(d, num, x, 238, 34, stat_fill))
        parts.append(face.text(d, label, x + 1, 261, 14.5, T["muted"], tracking=0.02))
    parts += [_tags(d, T, p["tags"], 34, 282), end]
    d.add(*parts)
    return d.render()


WIDE_W, WIDE_H = 1220, 236


def wide_card(T: dict, p: dict) -> str:
    d = Doc(WIDE_W, WIDE_H, f'{p["title"]}: {p["kicker"].title()}', " ".join(p["tagline"]), seed=99)
    face, body = sans(600), sans(500)
    stats = p.get("stats", [])
    _check_text(p, 114, WIDE_W - 26 - (_status_w(p["status"][0]) + 14 if p.get("status") else 8), 2,
                (760 - 24 if stats else WIDE_W - 34) - 34)
    for i, (num, label) in enumerate(stats):
        fit(p["title"], f'the stat "{num} / {label}"', max(face.width(num, 38), face.width(label, 14.5, 0.02)),
            min(140, WIDE_W - 24 - (760 + i * 150)))
    status, box = _status(d, T, WIDE_W - 26, 20, *p["status"]) if p.get("status") else ("", (WIDE_W, 0, WIDE_W, 0))
    start, end = _card(d, T, WIDE_W, WIDE_H, 98, avoid=[box], clear_x=_title_end(p, 114))
    stat_fill = face.text_gradient(d, STAT_FILL)
    parts = [start, status, k.orb(d, T, 62, 50, 31, p["icon"], tint=_tint(T, ORB_TINTS.get(p["icon"], "blue"))),
             _title(d, T, p, 114, 52)]
    for i, line in enumerate(p["tagline"]):
        parts.append(body.text(d, line, 34, 132 + i * 27, 19, T["ink_soft"]))
    for i, (num, label) in enumerate(p.get("stats", [])):
        x = 760 + i * 150
        parts.append(face.text(d, num, x, 158, 38, stat_fill))
        parts.append(face.text(d, label, x + 1, 182, 14.5, T["muted"], tracking=0.02))
    parts += [_tags(d, T, p["tags"], 34, 178), end]
    d.add(*parts)
    return d.render()


# ----- section titles (transparent, one file per page colour) --------------------------------------

HEAD_W, HEAD_H = 1200, 92


def heading(T: dict, title: str, mode: str, motif: str = "bat") -> str:
    """A centred glossy title on a transparent background. mode: 'dark' or 'light'.
    Every motif gets the same Aero ornament: a glossy orb with two bubbles on each side."""
    c = T["on_dark"] if mode == "dark" else T["on_light"]
    light = mode == "light"
    d = Doc(HEAD_W, HEAD_H, title, seed=len(title))
    face, size = sans(600), 42
    tw = face.width(title, size)
    cx, base = HEAD_W / 2, 60
    if light:
        fill = face.text_gradient(d, [(0, "#3a9cf5"), (0.5, "#1462c4"), (1, "#0b2c66")])
        halo, halo_op = "#8fd3ff", 0.55
    else:
        fill = face.text_gradient(d, [(0, "#ffffff"), (0.45, "#cdeeff"), (1, "#62c0ff")])
        halo, halo_op = T["blue"], 0.6
    gap = tw / 2 + 74
    span = 280
    left = d.linear([(0, c["accent"], 0), (1, c["accent"], 0.9)], 0, 0, 1, 0)
    right = d.linear([(0, c["accent"], 0.9), (1, c["accent"], 0)], 0, 0, 1, 0)
    shine = d.linear([(0, "#ffffff", 0), (0.5, "#ffffff", 0.9 if not light else 0.0), (1, "#ffffff", 0)], 0, 0, 1, 0)
    ornaments = []
    for side in (-1, 1):
        x = cx + side * (gap - 36)
        ornaments += [k.orb(d, T, x, base - 15, 13, None, tint=c["accent"] if light else T["aqua"], shadow=False),
                      k.bubble(d, T, x + side * 27, base - 33, 7.5, light=light, bob=3),
                      k.bubble(d, T, x + side * 44, base - 12, 4.8, light=light, bob=2)]
    d.add(f'<rect x="{f(cx - gap - span)}" y="{base - 15.8}" width="{span}" height="1.6" fill="{left}"/>',
          f'<rect x="{f(cx + gap)}" y="{base - 15.8}" width="{span}" height="1.6" fill="{right}"/>',
          f'<rect x="{f(cx - gap - span)}" y="{base - 14.2}" width="{span * 2 + gap * 2}" height="1" fill="{shine}"/>' if not light else "",
          *ornaments,
          face.text(d, title, cx, base, size, halo, anchor="middle", attrs=f'opacity="{halo_op}" filter="{k.blur(d, 6)}"'),
          face.text(d, title, cx, base, size, fill, anchor="middle"))
    return d.render()


# ----- toolkit ----------------------------------------------------------------------------------

TOOL_W = 1280
TOOL_TINTS = ["blue", "violet", "green", "orange"]  # one per group, in order


def toolkit(T: dict, groups) -> str:
    """groups: [(label, accent key, [tools])]; Aero colours the groups by position instead."""
    face, size = sans(600), 16.5
    rows, y = [], 46
    for i, (label, _accent, tools) in enumerate(groups):
        tint = T[TOOL_TINTS[i % len(TOOL_TINTS)]]
        x, line_y, chips = 300, y, []
        for tool in tools:
            w = k.capsule_width(tool, size)
            if x + w > TOOL_W - 44:
                x, line_y = 300, line_y + 46
            chips.append((x, line_y, tool))
            x += w + 10
        rows.append((label, tint, chips, y))
        y = line_y + 68
    height = y - 6
    d = Doc(TOOL_W, height, "Toolkit", "; ".join(f"{label}: {', '.join(c[2] for c in chips)}" for label, _, chips, _ in rows),
            seed=12)
    clip = d.uid("tk")
    d.define(f'<clipPath id="{clip}"><rect width="{TOOL_W}" height="{f(height)}" rx="26"/></clipPath>')
    sky = d.linear([(0, T["sky1"]), (1, T["sky2"])])
    parts = [f'<g clip-path="url(#{clip})"><rect width="{TOOL_W}" height="{f(height)}" fill="{sky}"/>',
             k.ribbons(d, T, TOOL_W, height),
             k.bubbles(d, T, (TOOL_W - 34, 10, TOOL_W - 2, height - 10), 4, (3, 8)),
             k.bubbles(d, T, (2, 10, 34, height - 10), 3, (3, 7)),
             k.glass(d, T, 14, 14, TOOL_W - 28, height - 28, 20)]
    label_face = sans(600)
    for i, (label, tint, chips, ry) in enumerate(rows):
        if i:
            parts.append(f'<rect x="44" y="{f(ry - 22)}" width="{TOOL_W - 88}" height="1.2" fill="{T["card_line"]}" opacity=".7"/>')
        parts.append(k.orb(d, T, 58, ry + 15, 10, None, tint=tint, shadow=False))
        parts.append(label_face.text(d, label, 80, ry + 24, 23, T["ink"]))
        for x, cy, tool in chips:
            parts.append(k.capsule(d, T, x, cy, tool, size, tint)[0])
    parts += ["</g>", _frame(d, T, TOOL_W, height, 26)]
    d.add(*parts)
    return d.render()


# ----- contact chips ----------------------------------------------------------------------------------


def contact_chip(T: dict, label: str, icon_name: str) -> str:
    face, size = sans(600), 22
    w = 26 + 34 + 12 + face.width(label, size) + 30
    h = 62
    d = Doc(w, h, label, seed=3)
    base = h / 2 + face.cap * size / face.upm / 2
    deep = mix(T["gel_top"], "#001a3d", 0.55)
    d.add(k.gel(d, 1, 1, w - 2, h - 2, T["gel_top"], T["gel_bottom"], shine=0.6, shadow=False),
          f'<g opacity=".45">{icon(d, icon_name, deep, 24, 14.5, 36)}</g>',
          icon(d, icon_name, "#ffffff", 24, 13, 36),
          face.text(d, label, 72, base + 1.5, size, deep, attrs='opacity=".5"'),
          face.text(d, label, 72, base, size, "#ffffff"))
    return d.render()


# ----- footer: an underwater lagoon -------------------------------------------------------------------

FOOT_W, FOOT_H = 1280, 250
FOOTER_CSS = ("@keyframes ray{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}"
              "@keyframes weed{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(5deg)}}")


def _seagrass(d: Doc, x: float, base: float, heights, color: str) -> str:
    """A clump of swaying seagrass blades rooted at (x, base)."""
    blades = []
    for i, hgt in enumerate(heights):
        dx = (i - len(heights) / 2) * 7
        lean = (i % 3 - 1) * 10
        g = d.linear([(0, mix(color, "#ffffff", 0.35)), (1, mix(color, "#002a1a", 0.35))])
        blades.append(f'<g transform="translate({f(x + dx)} {f(base)})"><g style="animation:weed {f(3.2 + i * 0.4)}s ease-in-out '
                      f'{f(-i * 0.7)}s infinite"><path d="M-4 0Q{f(lean - 6)} {f(-hgt * 0.5)} {f(lean)} {f(-hgt)}'
                      f'Q{f(lean + 4)} {f(-hgt * 0.5)} 4 0Z" fill="{g}"/></g></g>')
    return "".join(blades)


def footer(T: dict) -> str:
    d = Doc(FOOT_W, FOOT_H, "Thanks for stopping by!",
            "A sunlit underwater lagoon with light rays, rising bubbles, seagrass and two tropical fish.", seed=77)
    d.style(FOOTER_CSS)
    clip = d.uid("fc")
    d.define(f'<clipPath id="{clip}"><rect width="{FOOT_W}" height="{FOOT_H}" rx="28"/></clipPath>')
    water = d.linear([(0, "#9be8ff"), (0.16, "#3ec3f1"), (0.62, "#0d84cc"), (1, T["deep"])])
    k.need(d, "adrift")
    surface = d.linear([(0, "#ffffff", 0.75), (1, "#ffffff", 0)])
    waves = "".join(f"Q{f(x + 40)} {f(16 + 7 * (i % 2 * 2 - 1))} {f(x + 80)} 16" for i, x in enumerate(range(-80, FOOT_W + 80, 80)))
    rays = []
    for i, (x, spread, op) in enumerate(((150, 90, 0.3), (360, 60, 0.22), (560, 120, 0.26), (800, 70, 0.2),
                                         (990, 110, 0.28), (1180, 80, 0.22))):
        beam = d.linear([(0, "#ffffff", op), (1, "#ffffff", 0)])
        rays.append(f'<g transform="translate({x} -6)"><g style="animation:ray {f(9 + i * 1.3)}s ease-in-out {f(-i * 1.7)}s infinite">'
                    f'<path d="M-10 0L10 0L{f(spread * 0.6 + 28)} {FOOT_H + 20}L{f(spread * 0.6 - 28 - spread)} {FOOT_H + 20}Z" '
                    f'fill="{beam}"/></g></g>')
    sand = d.linear([(0, "#fff1c4"), (1, "#e2c27f")])
    face, sub = sans(600), sans(500)
    title = "Thanks for stopping by!"
    half = face.width(title, 48) / 2 + 30
    shade = k.blur(d, 5)
    d.add(
        f'<g clip-path="url(#{clip})">',
        f'<rect width="{FOOT_W}" height="{FOOT_H}" fill="{water}"/>',
        *rays,
        f'<g style="--d:40px;animation:adrift 14s ease-in-out infinite"><path d="M-80 0V16{waves}V0Z" fill="{surface}"/></g>',
        k.fish(d, T["fish"][0], ((-140, 192), (210, 180), (FOOT_W + 140, 168)), 0.56, 38),
        k.fish(d, T["fish"][1], ((FOOT_W + 140, 74), (1060, 88), (-140, 104)), 0.46, 30),
        f'<path d="M0 232Q160 214 330 228T680 226T1010 222T1280 230V250H0Z" fill="{sand}"/>',
        _seagrass(d, 70, 236, (64, 88, 52, 76), "#2fb36b"),
        _seagrass(d, 1210, 234, (58, 82, 70, 46), "#2fb36b"),
        _seagrass(d, 420, 232, (34, 46, 30), "#5cc46e"),
        k.orb(d, T, 300, 230, 9, None, tint="#ff9ad5", shadow=False),
        k.orb(d, T, 318, 236, 6, None, tint=T["sun_warm"], shadow=False),
        k.bubbles(d, T, (0, 24, FOOT_W / 2 - half, 236), 10, (3.5, 15)),
        k.bubbles(d, T, (FOOT_W / 2 + half, 24, FOOT_W, 236), 10, (3.5, 15)),
        k.bubbles(d, T, (FOOT_W / 2 - half, 172, FOOT_W / 2 + half, 226), 4, (3, 7)),
        face.text(d, title, FOOT_W / 2, 118, 48, T["shadow"], anchor="middle", attrs=f'opacity=".55" filter="{shade}"'),
        face.text(d, title, FOOT_W / 2, 116, 48, "#ffffff", anchor="middle"),
        sub.text(d, "Smit Kohale  ·  Nagpur, India", FOOT_W / 2, 154, 19, "#dff5ff", anchor="middle", tracking=0.04),
        "</g>",
        _frame(d, T, FOOT_W, FOOT_H, 28),
    )
    return d.render()
