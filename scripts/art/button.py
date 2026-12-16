"""The small 'click me to change the theme' button, with Grace saying it."""
from __future__ import annotations

from . import motifs as m
from .grace import grace
from .svg import Doc, f
from .typeset import display, sans

W, H = 640, 220
PILL = (14, 56, 626, 204)  # x0, y0, x1, y1
SPLIT = 246  # where Grace's warm card meets the dark speech side

BUTTON_CSS = """
.pulse{animation:pulse 3.2s ease-out infinite}
@keyframes pulse{0%{opacity:.85;stroke-width:2.5px}70%,100%{opacity:0;stroke-width:14px}}
.lw{animation:lw 3.2s ease-in-out infinite}
@keyframes lw{0%,28%,100%{transform:translateY(0)}12%{transform:translateY(-9px)}20%{transform:translateY(2px)}}
.spk{animation:spk 2.4s ease-in-out infinite}
@keyframes spk{0%,100%{opacity:0;transform:scale(.3)}45%,55%{opacity:1;transform:scale(1)}}
"""


def theme_button(T: dict) -> str:
    d = Doc(W, H, "Click me to change the theme",
            "Grace, a small low-poly robot in a witch hat, waves next to a speech bubble that says: click me to change the theme.",
            seed=5)
    d.style(BUTTON_CSS)
    x0, y0, x1, y1 = PILL
    r = (y1 - y0) / 2
    pill = d.uid("pill")
    d.define(f'<clipPath id="{pill}"><rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{f(r)}"/></clipPath>')
    soft = d.uid("glow")
    d.define(f'<filter id="{soft}" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>')

    warm = d.linear([(0, "#dccfc5"), (1, "#f6e9de")], 0, 0, 0, 1)  # Grace's card colours, from her design guide
    night = d.linear([(0, T["panel_top"]), (1, T["panel_bottom"])], 0, 0, 0, 1)
    rim = d.linear([(0, T["pumpkin_light"]), (0.5, T["plum_light"]), (1, T["pumpkin"])], 0, 0, 1, 0)
    lamp = d.radial([(0, "#fff7ea", 0.95), (1, "#fff7ea", 0)])

    # The dark side is a speech bubble: its edge leans like a chamfer and a
    # little tail points back at Grace.
    speech = (f'<path d="M{SPLIT} {y0}L{x1 + 2} {y0}L{x1 + 2} {y1}L{SPLIT + 26} {y1}L{SPLIT + 8} 148'
              f'L{SPLIT - 22} 128L{SPLIT + 2} 110Z" fill="{night}"/>')
    sparkles = "".join(
        m.sparkle(x, y, s, c, "spk", f"transform-box:fill-box;transform-origin:center;animation-delay:{f(dl)}s")
        for x, y, s, c, dl in ((292, 80, 7, T["gold"], 0), (560, 92, 6, T["plum_light"], -0.8),
                               (528, 182, 5, T["gold"], -1.6), (462, 74, 4, T["ink"], -2.1)))
    stars = "".join(f'<circle class="tw" cx="{x}" cy="{y}" r="{rr}" fill="{T["ink"]}" style="animation-delay:{f(dl)}s"/>'
                    for x, y, rr, dl in ((330, 186, 1.2, -1), (420, 190, 1, -2.4), (590, 130, 1.3, -0.5),
                                         (508, 70, 1, -3), (600, 178, 1, -1.7)))
    m.need(d, "tw")

    fr, sb = display(), sans(600)
    words_fill = fr.text_gradient(d, [(0, "#ffd9a8"), (0.55, T["pumpkin_light"]), (1, T["pumpkin"])])
    tx = SPLIT + 40
    words = (fr.text(d, "click me!", tx, 128, 54, words_fill, each="lw", step=0.07)
             + sb.text(d, "to change the theme", tx + 2, 166, 22.5, T["ink_soft"], tracking=0.01))

    # Grace stands on her card, her hat poking out above the button.
    s = 0.2
    gx, gy = 128 - 690 * s, 197 - 958 * s
    mascot = f'<g transform="translate({f(gx)} {f(gy)}) scale({s})">{grace(d, T)}</g>'

    pumpkin = m.jack(d, T, 586, 165, 17, "grin", -0.6, glow=False)

    d.add(
        f'<rect x="{x0}" y="{y0 + 6}" width="{x1 - x0}" height="{y1 - y0}" rx="{f(r)}" fill="{T["pumpkin"]}" opacity=".35" filter="url(#{soft})"/>',
        f'<g clip-path="url(#{pill})">',
        f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{warm}"/>',
        f'<ellipse cx="128" cy="110" rx="120" ry="90" fill="{lamp}"/>',
        speech, stars, sparkles, pumpkin, words,
        "</g>",
        f'<rect class="pulse" x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{f(r)}" stroke="{T["pumpkin_light"]}" fill="none"/>',
        f'<rect x="{x0 + 1}" y="{y0 + 1}" width="{x1 - x0 - 2}" height="{y1 - y0 - 2}" rx="{f(r - 1)}" stroke="{rim}" stroke-width="2.5" fill="none"/>',
        mascot,
    )
    return d.render()
