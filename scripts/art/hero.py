"""The banner at the top of the profile: a moonlit Halloween hill with the name."""
from __future__ import annotations

from . import motifs as m
from .svg import Doc, f
from .typeset import display, sans

W, H = 1280, 440


def hero(T: dict) -> str:
    d = Doc(W, H, "Smit Kohale: Data Analyst, Data Engineer, Applied ML",
            "A moonlit Halloween hill with a crooked tree, bats, falling leaves and glowing jack-o'-lanterns.",
            seed=31)
    clip = d.uid("clip")
    d.define(f'<clipPath id="{clip}"><rect width="{W}" height="{H}" rx="28"/></clipPath>')
    sky = d.linear([(0, T["night0"]), (0.42, T["night1"]), (0.72, T["night2"]), (0.9, T["dusk"]), (1, T["horizon"])])
    warm = d.radial([(0, T["pumpkin"], 0.26), (0.55, T["ember"], 0.08), (1, T["ember"], 0)])
    plum = d.radial([(0, T["plum"], 0.22), (1, T["plum"], 0)])

    moon_x, moon_y, moon_r = 1012, 132, 66
    fr, label, body = display(), sans(600), sans(500)
    x = 76
    roles = "DATA ANALYST  ·  DATA ENGINEER  ·  APPLIED ML"
    words_w = max(fr.width("Smit Kohale", 106), label.width(roles, 20, 0.14))
    quiet = [(moon_x, moon_y, moon_r + 30), (x - 16, 90, x + words_w + 24, 284),
             (x - 12, 290, x + body.width("I turn messy, real-world data into systems", 19) + 18, 354)]
    layers = [
        f'<rect width="{W}" height="{H}" fill="{sky}"/>',
        f'<ellipse cx="240" cy="40" rx="520" ry="260" fill="{plum}"/>',
        f'<ellipse cx="900" cy="470" rx="760" ry="230" fill="{warm}"/>',
        m.stars(d, (0, 0, W, 330), 86, avoid=quiet),
        m.moon(d, T, moon_x, moon_y, moon_r),
        m.cloud_band(d, T["plum_deep"], 860, 168, 320, 20, 0.85, 26, 46),
        m.cloud_band(d, "#2b1d3f", 975, 112, 250, 13, 0.75, 31, -38),
    ]

    # bats: two crossing the sky, one circling the moon
    bat = "#07050c"
    layers += [
        m.flying_bat(d, bat, m.crossing_path(d, -80, W + 80, 92, 18), 0.5, 19, -4, 0.28),
        m.flying_bat(d, bat, m.crossing_path(d, -80, W + 80, 196, 26, waves=3), 0.36, 27, -17, 0.24),
        m.flying_bat(d, bat, m.orbit_path(moon_x, moon_y + 6, 150, 70, tilt=-0.15), 0.4, 14, -3, 0.26),
    ]

    # far hills with a little house, then the near hill under the tree
    layers += [
        m.hill([(-10, 380), (140, 368), (300, 372), (460, 352), (600, 330), (720, 318), (830, 310), (940, 318),
                (1060, 302), (1180, 292), (1290, 300)], H, T["hill_far"]),
        m.house(d, T, 760, 317, 0.62, T["hill_mid"]),
        m.hill([(820, 400), (940, 372), (1060, 350), (1150, 346), (1230, 356), (1290, 366)], H, T["hill_mid"]),
    ]
    tree_markup, perches = m.tree(d, "#08060d", 1112, 352, 300, seed=11, depth=7, lean=-0.12)
    layers.append(tree_markup)
    if perches:
        px, py, _ = min(perches, key=lambda p: abs(p[0] - 1000) + abs(p[1] - 215))
        layers.append(m.owl(d, "#08060d", T["gold"], px, py + 1, 0.9))

    # front ground with fence, grass, pumpkins and leaves
    ground = T["ground"]
    layers += [
        m.fog(d, 360, W, 70, "#7a6496", 0.16, 70),
        m.hill([(-10, 408), (200, 398), (420, 404), (640, 392), (820, 398), (1000, 396), (1290, 404)], H, ground),
        m.fence(d, 540, 760, 400, ground),
        m.grass(d, 0, W, 404, ground),
        m.jack(d, T, 690, 394, 30, "grin", 0),
        m.jack(d, T, 776, 402, 21, "wink", -0.9, tilt=-6),
        m.jack(d, T, 1196, 392, 24, "oh", -1.7, tilt=5),
        m.leaf_pile(d, T, 560, 1260, 416, 16),
        m.embers(d, T, (640, 330, 1240, 410), 14),
        m.fog(d, 420, W, 60, "#9c86b8", 0.13, 52, reverse=True),
        # leaves drift up to ~120 px sideways, so they start right of the words
        m.falling_leaves(d, T, (x + words_w + 140, 0, W - 20, H), 11),
    ]

    # the words
    name_fill = fr.text_gradient(d, [(0, "#fff4e2"), (0.5, "#ffd3a1"), (1, T["pumpkin_light"])])
    blur = d.uid("soft")
    d.define(f'<filter id="{blur}" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="14"/></filter>')
    text = [
        f'<rect x="{x}" y="108" width="26" height="2" rx="1" fill="{T["gold"]}"/>',
        label.text(d, "HELLO, I'M", x + 38, 116, 17, T["gold"], tracking=0.32),
        fr.text(d, "Smit Kohale", x - 4, 220, 106, T["pumpkin"], attrs=f'opacity=".45" filter="url(#{blur})"'),
        fr.text(d, "Smit Kohale", x - 4, 220, 106, name_fill),
        label.text(d, roles, x, 270, 20, T["ink_soft"], tracking=0.14),
        body.text(d, "I turn messy, real-world data into systems", x, 314, 19, T["muted"]),
        body.text(d, "that catch what people miss.", x, 342, 19, T["muted"]),
    ]

    vignette = d.radial([(0.55, "#000", 0), (1, "#000", 0.5)], cx=0.5, cy=0.45, r=0.75)
    frame = d.linear([(0, T["pumpkin_light"], 0.55), (0.5, T["plum"], 0.35), (1, T["pumpkin"], 0.15)], 0, 0, 1, 1)
    d.add(f'<g clip-path="url(#{clip})">', *layers, *text,
          f'<rect width="{W}" height="{H}" fill="{vignette}"/>', "</g>",
          f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="27" stroke="{frame}" stroke-width="2"/>')
    return d.render()
