"""Project cards, section headings, the toolkit panel, contact chips and the footer."""
from __future__ import annotations

from . import motifs as m
from .fit import fit, fit_lines
from .icons import icon
from .svg import Doc, f
from .typeset import display, sans

# ----- shared panel ------------------------------------------------------------------


def _panel(d: Doc, T: dict, w: float, h: float, rx: float = 24, glow_at=(0.12, 0.1)):
    """Opening and closing markup for a dark rounded panel with a warm corner glow."""
    clip = d.uid("pc")
    d.define(f'<clipPath id="{clip}"><rect width="{f(w)}" height="{f(h)}" rx="{f(rx)}"/></clipPath>')
    bg = d.linear([(0, T["panel_top"]), (1, T["panel_bottom"])])
    glow = d.radial([(0, T["pumpkin"], 0.2), (0.5, T["ember"], 0.06), (1, T["ember"], 0)])
    plum = d.radial([(0, T["plum"], 0.16), (1, T["plum"], 0)])
    rim = d.linear([(0, T["pumpkin_light"], 0.75), (0.4, T["plum"], 0.4), (1, T["pumpkin"], 0.2)], 0, 0, 1, 1)
    gx, gy = glow_at
    start = (f'<g clip-path="url(#{clip})"><rect width="{f(w)}" height="{f(h)}" fill="{bg}"/>'
             f'<ellipse cx="{f(w * gx)}" cy="{f(h * gy)}" rx="{f(w * 0.55)}" ry="{f(h * 0.75)}" fill="{glow}"/>'
             f'<ellipse cx="{f(w * 0.95)}" cy="{f(h * 1.05)}" rx="{f(w * 0.5)}" ry="{f(h * 0.6)}" fill="{plum}"/>')
    end = (f'</g><rect x=".9" y=".9" width="{f(w - 1.8)}" height="{f(h - 1.8)}" rx="{f(rx - 0.9)}" '
           f'stroke="{rim}" stroke-width="1.8"/>')
    return start, end


def _chip_w(text: str, size: float = 15) -> float:
    return sans(600).width(text, size) + 26


def _tags_w(tags, size: float = 14) -> float:
    """Width of a row of tag chips set 8 apart."""
    return sum(_chip_w(t, size) for t in tags) + 8 * max(0, len(tags) - 1)


def _chip(d: Doc, T: dict, x: float, y: float, text: str, size: float = 15, accent: str | None = None,
          h: float = 30) -> tuple[str, float]:
    face = sans(600)
    w = _chip_w(text, size)
    a = accent or T["pumpkin_light"]
    markup = (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(h / 2)}" fill="{a}" fill-opacity=".1" '
              f'stroke="{a}" stroke-opacity=".45"/>'
              + face.text(d, text, x + 13, y + h / 2 + size * 0.36, size, T["ink_soft"]))
    return markup, w


def _badge(d: Doc, T: dict, x: float, y: float, size: float, name: str) -> str:
    fill = d.radial([(0, T["pumpkin_deep"], 0.85), (1, "#2a1420", 0.9)], cx=0.3, cy=0.25, r=0.9)
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(size)}" height="{f(size)}" rx="{f(size * 0.26)}" fill="{fill}" '
            f'stroke="{T["pumpkin_light"]}" stroke-opacity=".5"/>'
            + icon(d, name, T["candle"], x + size * 0.14, y + size * 0.14, size * 0.72))


def _status_w(text: str) -> float:
    return sans(600).width(text, 13, 0.12) + 40


def _status(d: Doc, T: dict, x_right: float, y: float, text: str, live: bool) -> str:
    d.once("dot", "@keyframes dot{0%,100%{opacity:1}50%{opacity:.25}}.dot{animation:dot 1.8s ease-in-out infinite}")
    face = sans(600)
    size = 13
    w = _status_w(text)
    col = "#8be3a1" if live else T["gold"]
    x = x_right - w
    return (f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="28" rx="14" fill="{col}" fill-opacity=".12" '
            f'stroke="{col}" stroke-opacity=".5"/>'
            f'<circle class="dot" cx="{f(x + 16)}" cy="{f(y + 14)}" r="4.5" fill="{col}"/>'
            + face.text(d, text, x + 28, y + 18.6, size, col, tracking=0.12))


def _deco(d: Doc, T: dict, kind: str, w: float, h: float) -> str:
    if kind == "web":
        return m.cobweb(w, 0, 120, T["ink"], 0.13, "tr")
    if kind == "spider":
        return m.cobweb(w, 0, 90, T["ink"], 0.1, "tr") + m.spider(d, T["ink_soft"], w - 54, 46, 46, 1.1, 12)
    if kind == "bat":
        m.need(d, "flap")
        return (f'<g transform="translate({f(w - 70)} 46) scale(.38) rotate(-8)" opacity=".9">'
                + m.bat_shape("#07050c", 0.32) + "</g>"
                + "".join(m.sparkle(w - 40 + dx, 30 + dy, r, T["gold"], "tw", f"animation-delay:{dl}s")
                          for dx, dy, r, dl in ((-74, 18, 4, 0), (4, 40, 3, -1.2), (-28, -6, 2.5, -2))))
    if kind == "leaves":
        out = []
        for i, (dx, dy, s, a) in enumerate(((-60, 40, 0.2, 20), (-30, 70, 0.15, -40), (-90, 74, 0.13, 70))):
            col = T["leaves"][i]
            out.append(f'<g transform="translate({f(w + dx)} {f(dy)}) rotate({a}) scale({s})">'
                       f'<g class="sway" style="animation-delay:{-i}s">{m.maple(col, "#3a1206")}</g></g>')
        m.need(d, "sway")
        return "".join(out)
    return ""


# ----- project cards -------------------------------------------------------------------

CARD_W, CARD_H = 600, 344


def project_card(T: dict, p: dict) -> str:
    d = Doc(CARD_W, CARD_H, f'{p["title"]}: {p["kicker"].title()}', " ".join(p["tagline"]), seed=sum(map(ord, p["title"])))
    start, end = _panel(d, T, CARD_W, CARD_H)
    fr, sb, sm = display(), sans(600), sans(500)
    gold = fr.text_gradient(d, [(0, "#ffe2b0"), (1, T["pumpkin_light"])])
    head_w = max(fr.width(p["title"], 37), sb.width(p["kicker"], 13.5, 0.16))
    quiet = [(104, 30, 114 + head_w + 16, 106)]
    card = p["title"]
    fit(card, "the title", head_w, CARD_W - 28 - 114)
    fit_lines(card, p["tagline"], 3 if p.get("stats") else 5)
    for line in p["tagline"]:
        fit(card, "a tagline line", sm.width(line, 19.5), CARD_W - 64)
    tags_end = CARD_W - 28 - (_status_w(p["status"][0]) + 12 if p.get("status") else 0)
    fit(card, "the row of tags", _tags_w(p["tags"]), tags_end - 32)
    parts = [start, m.stars(d, (300, 0, CARD_W, 140), 10, avoid=quiet), _deco(d, T, p.get("deco", ""), CARD_W, CARD_H),
             _badge(d, T, 30, 30, 66, p["icon"]),
             fr.text(d, p["title"], 114, 70, 37, T["ink"]),
             sb.text(d, p["kicker"], 116, 94, 13.5, T["pumpkin_light"], tracking=0.16)]
    for i, line in enumerate(p["tagline"]):
        parts.append(sm.text(d, line, 32, 150 + i * 27, 19.5, T["ink_soft"]))
    if p.get("stats"):
        col_w = (CARD_W - 64) / len(p["stats"])
        for i, (num, label) in enumerate(p["stats"]):
            x = 32 + i * col_w
            fit(card, f'the stat "{num} / {label}"', max(fr.width(num, 34), sb.width(label, 14.5, 0.02)), col_w - 10)
            parts.append(fr.text(d, num, x, 244, 34, gold))
            parts.append(sb.text(d, label, x + 1, 268, 14.5, T["muted"], tracking=0.02))
    x = 32
    for tag in p["tags"]:
        chip, w = _chip(d, T, x, 292, tag, 14)
        parts.append(chip)
        x += w + 8
    if p.get("status"):
        parts.append(_status(d, T, CARD_W - 28, 293, *p["status"]))
    parts.append(end)
    d.add(*parts)
    return d.render()


WIDE_W, WIDE_H = 1220, 236


def wide_card(T: dict, p: dict) -> str:
    d = Doc(WIDE_W, WIDE_H, f'{p["title"]}: {p["kicker"].title()}', " ".join(p["tagline"]), seed=99)
    start, end = _panel(d, T, WIDE_W, WIDE_H, glow_at=(0.05, 0.1))
    fr, sb, sm = display(), sans(600), sans(500)
    gold = fr.text_gradient(d, [(0, "#ffe2b0"), (1, T["pumpkin_light"])])
    quiet = [(700, 80, 720 + 160 * len(p.get("stats", [])) + 10, 162)]
    card, stats = p["title"], p.get("stats", [])
    text_end = 720 - 24 if stats else WIDE_W - 30
    fit(card, "the title", max(fr.width(p["title"], 37), sb.width(p["kicker"], 13.5, 0.16)), text_end - 116)
    fit_lines(card, p["tagline"], 2)
    for line in p["tagline"]:
        fit(card, "a tagline line", sm.width(line, 19.5), text_end - 34)
    for i, (num, label) in enumerate(stats):
        fit(card, f'the stat "{num} / {label}"', max(fr.width(num, 40), sb.width(label, 14.5)),
            min(150, WIDE_W - 30 - (720 + i * 160)))
    tags_end = WIDE_W - 30 - (_status_w(p["status"][0]) + 12 if p.get("status") else 0)
    fit(card, "the row of tags", _tags_w(p["tags"]), tags_end - 34)
    parts = [start, m.stars(d, (600, 0, WIDE_W, 100), 10, avoid=quiet), _deco(d, T, p.get("deco", ""), WIDE_W, WIDE_H),
             _badge(d, T, 32, 32, 66, p["icon"]),
             fr.text(d, p["title"], 116, 72, 37, T["ink"]),
             sb.text(d, p["kicker"], 118, 96, 13.5, T["pumpkin_light"], tracking=0.16)]
    for i, line in enumerate(p["tagline"]):
        parts.append(sm.text(d, line, 34, 146 + i * 27, 19.5, T["ink_soft"]))
    stats = p.get("stats", [])
    for i, (num, label) in enumerate(stats):
        x = 720 + i * 160
        parts.append(fr.text(d, num, x, 126, 40, gold))
        parts.append(sb.text(d, label, x + 1, 152, 14.5, T["muted"]))
    x = 34
    for tag in p["tags"]:
        chip, w = _chip(d, T, x, 186, tag, 14)
        parts.append(chip)
        x += w + 8
    if p.get("status"):
        parts.append(_status(d, T, WIDE_W - 30, 187, *p["status"]))
    parts.append(end)
    d.add(*parts)
    return d.render()


# ----- section headings ------------------------------------------------------------------

HEAD_W, HEAD_H = 1200, 92


def heading(T: dict, title: str, mode: str, motif: str = "bat") -> str:
    """A centred section title on a transparent background. mode: 'dark' or 'light'."""
    c = T["on_dark"] if mode == "dark" else T["on_light"]
    d = Doc(HEAD_W, HEAD_H, title, seed=len(title))
    fr = display()
    size = 44
    tw = fr.width(title, size)
    cx, base = HEAD_W / 2, 60
    fill = fr.text_gradient(d, [(0, c["accent"]), (1, c["accent2"])]) if mode == "light" else \
        fr.text_gradient(d, [(0, "#ffe3bd"), (1, c["accent"])])
    gap = tw / 2 + 64
    left = d.linear([(0, c["line"], 0), (1, c["line"], 1)], 0, 0, 1, 0)
    right = d.linear([(0, c["line"], 1), (1, c["line"], 0)], 0, 0, 1, 0)
    span = 300
    ornament = ""
    for side in (-1, 1):
        x = cx + side * (gap - 30)
        if motif == "bat" and side == -1 or motif == "pumpkin" and side == 1:
            ornament += f'<g transform="translate({f(x)} {base - 16}) scale(.42)">{m.bat_shape(c["accent2"] if mode == "light" else c["accent"], 0.4)}</g>'
        else:
            ornament += f'<g transform="translate({f(x)} {base - 16}) rotate({side * 18}) scale(.28)">{m.maple(c["accent"], c["accent2"])}</g>'
    m.need(d, "flap")
    d.add(f'<rect x="{f(cx - gap - span)}" y="{base - 15}" width="{span}" height="1.6" fill="{left}"/>',
          f'<rect x="{f(cx + gap)}" y="{base - 15}" width="{span}" height="1.6" fill="{right}"/>',
          ornament,
          fr.text(d, title, cx, base, size, fill, anchor="middle"))
    return d.render()


# ----- toolkit -------------------------------------------------------------------------------

TOOL_W = 1280


def toolkit(T: dict, groups) -> str:
    """groups: [(label, accent key, [tools])]."""
    fr, sb = display(), sans(600)
    rows = []
    y = 40
    for label, accent_key, tools in groups:
        accent = T[accent_key] if not accent_key.startswith("#") else accent_key
        x, line_y = 290, y
        chips = []
        for tool in tools:
            w = sb.width(tool, 17) + 30
            if x + w > TOOL_W - 34:
                x, line_y = 290, line_y + 46
            chips.append((x, line_y, tool, w))
            x += w + 10
        rows.append((label, accent, chips, y))
        y = line_y + 66
    height = y - 10
    d = Doc(TOOL_W, height, "Toolkit", "; ".join(f"{label}: {', '.join(c[2] for c in chips)}" for label, _, chips, _ in rows), seed=12)
    start, end = _panel(d, T, TOOL_W, height, glow_at=(0.08, 0.05))
    quiet = [(x - 18, cy - 10, x + w + 18, cy + 46) for _, _, chips, _ in rows for x, cy, _, w in chips]
    parts = [start, m.stars(d, (700, 0, TOOL_W, height), 14, avoid=quiet), m.cobweb(0, height, 110, T["ink"], 0.1, "bl")]
    for i, (label, accent, chips, ry) in enumerate(rows):
        if i:
            parts.append(f'<rect x="40" y="{f(ry - 22)}" width="{TOOL_W - 80}" height="1" fill="{T["panel_line"]}" opacity=".6"/>')
        parts.append(f'<circle cx="52" cy="{f(ry + 17)}" r="6" fill="{accent}"/>'
                     f'<circle cx="52" cy="{f(ry + 17)}" r="12" fill="{accent}" opacity=".18"/>')
        parts.append(fr.text(d, label, 74, ry + 26, 26, T["ink"]))
        for x, cy, tool, w in chips:
            parts.append(f'<rect x="{f(x)}" y="{f(cy)}" width="{f(w)}" height="36" rx="18" fill="{accent}" fill-opacity=".1" '
                         f'stroke="{accent}" stroke-opacity=".5"/>')
            parts.append(sb.text(d, tool, x + 15, cy + 24, 17, T["ink"]))
    parts.append(end)
    d.add(*parts)
    return d.render()


# ----- contact chips ---------------------------------------------------------------------------


def contact_chip(T: dict, label: str, icon_name: str) -> str:
    sb = sans(600)
    size = 22
    w = 26 + 34 + 12 + sb.width(label, size) + 28
    h = 62
    d = Doc(w, h, label, seed=3)
    bg = d.linear([(0, T["panel_top"]), (1, T["panel_bottom"])])
    rim = d.linear([(0, T["pumpkin_light"], 0.9), (1, T["plum"], 0.6)], 0, 0, 1, 1)
    d.add(f'<rect x="1" y="1" width="{f(w - 2)}" height="{h - 2}" rx="{(h - 2) / 2}" fill="{bg}" stroke="{rim}" stroke-width="2"/>',
          icon(d, icon_name, T["pumpkin_light"], 24, 13, 36),
          sb.text(d, label, 26 + 34 + 12, h / 2 + size * 0.36, size, T["ink"]))
    return d.render()


# ----- footer ------------------------------------------------------------------------------------

FOOT_W, FOOT_H = 1280, 250


def footer(T: dict) -> str:
    d = Doc(FOOT_W, FOOT_H, "Thanks for stopping by!", "A row of glowing jack-o'-lanterns on a dark hill under the stars.", seed=77)
    clip = d.uid("fc")
    d.define(f'<clipPath id="{clip}"><rect width="{FOOT_W}" height="{FOOT_H}" rx="28"/></clipPath>')
    sky = d.linear([(0, T["night0"]), (0.6, T["night2"]), (1, T["dusk"])])
    warm = d.radial([(0, T["pumpkin"], 0.24), (1, T["pumpkin"], 0)])
    fr, sm = display(), sans(500)
    words = fr.text_gradient(d, [(0, "#fff4e2"), (1, T["pumpkin_light"])])
    rim = d.linear([(0, T["pumpkin_light"], 0.55), (0.5, T["plum"], 0.35), (1, T["pumpkin"], 0.15)], 0, 0, 1, 1)
    ground = T["ground"]
    title = "Thanks for stopping by!"
    half = fr.width(title, 50) / 2 + 24
    quiet = [(FOOT_W / 2 - half, 58, FOOT_W / 2 + half, 164), (1150, 62, 46)]
    faces = ["sly", "grin", "oh", "wink", "grin"]
    jacks = "".join(m.jack(d, T, x, y, r, face, -i * 0.7, tilt=t)
                    for i, ((x, y, r, t), face) in enumerate(zip(
                        ((150, 214, 26, -6), (330, 220, 20, 4), (960, 216, 24, 5), (1080, 222, 17, -8), (1170, 212, 28, 3)), faces)))
    d.add(
        f'<g clip-path="url(#{clip})">',
        f'<rect width="{FOOT_W}" height="{FOOT_H}" fill="{sky}"/>',
        f'<ellipse cx="640" cy="260" rx="700" ry="120" fill="{warm}"/>',
        m.stars(d, (0, 0, FOOT_W, 170), 60, avoid=quiet),
        m.moon(d, T, 1150, 62, 26),
        m.flying_bat(d, "#07050c", m.crossing_path(d, FOOT_W + 80, -80, 70, 16), 0.36, 21, -6, 0.26),
        m.hill([(-10, 222), (200, 210), (420, 218), (640, 206), (860, 216), (1080, 208), (1290, 216)], FOOT_H, T["hill_mid"]),
        m.hill([(-10, 236), (300, 228), (640, 234), (980, 226), (1290, 232)], FOOT_H, ground),
        m.fence(d, 400, 560, 232, ground, height=(22, 32), gap=17),
        m.grass(d, 0, FOOT_W, 236, ground),
        jacks,
        m.embers(d, T, (100, 150, 1200, 230), 12),
        m.falling_leaves(d, T, (20, 0, 170, FOOT_H), 3, size=(0.14, 0.24)),
        m.falling_leaves(d, T, (1090, 0, 1250, FOOT_H), 4, size=(0.14, 0.24)),
        fr.text(d, title, FOOT_W / 2, 112, 50, words, anchor="middle"),
        sm.text(d, "Smit Kohale  ·  Nagpur, India", FOOT_W / 2, 150, 19, T["muted"], anchor="middle", tracking=0.04),
        "</g>",
        f'<rect x="1" y="1" width="{FOOT_W - 2}" height="{FOOT_H - 2}" rx="27" stroke="{rim}" stroke-width="2"/>',
    )
    return d.render()
