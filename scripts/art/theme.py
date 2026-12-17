"""Colour themes. Every drawing reads its colours from one of these, so a new
look for the profile is a new palette, not new artwork."""
from __future__ import annotations

HALLOWEEN = {
    "name": "halloween",
    "label": "Hallow's Eve",
    # night sky, from the top of the banner down to the horizon
    "night0": "#0a0812",
    "night1": "#130e20",
    "night2": "#1f1530",
    "dusk": "#3a1c34",
    "horizon": "#6b2f3b",
    # silhouettes, far to near
    "hill_far": "#24182f",
    "hill_mid": "#170f20",
    "ground": "#0b0810",
    # panels (cards, button, toolkit)
    "panel_top": "#1a1327",
    "panel_bottom": "#0f0b17",
    "panel_line": "#3a2a4d",
    # text
    "ink": "#f7ecdc",
    "ink_soft": "#dccdb9",
    "muted": "#a596ae",
    "faint": "#6f6280",
    # warm light
    "pumpkin": "#ff7a1a",
    "pumpkin_light": "#ffa347",
    "pumpkin_deep": "#c94c0c",
    "pumpkin_rib": "#9a3507",
    "candle": "#ffd27a",
    "candle_hot": "#fff3c8",
    "ember": "#ff5a2b",
    "gold": "#ffc461",
    # cool accents
    "plum": "#8256c4",
    "plum_light": "#b08ae8",
    "plum_deep": "#3b2758",
    "moss": "#6d8a3a",
    "stem": "#59692c",
    "moon": "#fff2d4",
    "moon_edge": "#ffd28f",
    # leaves
    "leaves": ["#ff7a1a", "#e2462b", "#ffb347", "#c2410c", "#f59e0b", "#a34a1c"],
    # light-mode versions of the few things drawn straight on the page
    "on_light": {"accent": "#c2410c", "accent2": "#7c3aed", "line": "#e7c9a9", "ink": "#3b2a1f"},
    "on_dark": {"accent": "#ffa347", "accent2": "#b08ae8", "line": "#4a3560", "ink": "#f7ecdc"},
}


AERO = {
    "name": "aero",
    "label": "Frutiger Aero",
    # daytime sky, from the top of the banner down to the bright horizon haze
    "sky0": "#0a6fe0",
    "sky1": "#2a95f5",
    "sky2": "#62c0ff",
    "sky3": "#a9e2ff",
    "haze": "#e6f8ff",
    # sun and clouds
    "sun": "#ffffff",
    "sun_glow": "#fff4c2",
    "sun_warm": "#ffd76a",
    "cloud_shade": "#d6eaf8",
    "cloud_deep": "#b4d3ec",
    # glossy hills, far to near: (crest highlight, base)
    "hills": [("#c4f08e", "#58b83c"), ("#9fe35e", "#2f9d2c"), ("#86d84c", "#1d8424")],
    # water, from the bright surface down to the deep
    "water_hi": "#bff0ff",
    "water1": "#2fb4ea",
    "water0": "#0a7cc6",
    "deep": "#063f7a",
    "bubble": "#6fd2ff",
    # pale card behind the glass panels
    "card_top": "#f4fbff",
    "card_bottom": "#cbe9ff",
    "card_line": "#9fd2f2",
    "shadow": "#0b3d6e",
    # Aqua gel button: deep blue under the gloss, bright cyan glow at the bottom
    "gel_top": "#0f63cc",
    "gel_bottom": "#64d2ff",
    # text on glass
    "ink": "#0c2d57",
    "ink_soft": "#1d4a80",
    "muted": "#4a6f9a",
    "faint": "#8aa9c9",
    # colour coding (tags, orbs, toolkit groups, status)
    "blue": "#1f7fe0",
    "aqua": "#0aa6d6",
    "green": "#38ad34",
    "lime": "#7cc71f",
    "orange": "#f7931e",
    "violet": "#7a68f0",
    "pink": "#ff6fa8",
    # tropical fish: (body, fins, stripe)
    "fish": [("#ff9b2f", "#ff6a1f", "#ffffff"), ("#3ec5ff", "#ffd84a", "#ffffff")],
    # light-mode versions of the few things drawn straight on the page
    "on_light": {"accent": "#0b63c4", "accent2": "#1a9e3a", "line": "#a9d8f5", "ink": "#0c2d57"},
    "on_dark": {"accent": "#6cc8ff", "accent2": "#8fe35a", "line": "#1f4f7a", "ink": "#e8f6ff"},
}

CHRISTMAS = {
    "name": "christmas",
    "label": "Christmas",
    # night sky, and the ink every paper layer's shadow is made of
    "night": "#152044",
    "night_deep": "#0e1733",
    "ink_shadow": "#0a1024",
    # snow, near to far
    "snow": "#f6f2ea",
    "snow_cool": "#e6ecf4",
    "snow_mid": "#c3d0e3",
    "snow_far": "#8fa5c6",
    # greenery, berries and gold
    "pine": "#1f4d3a",
    "pine_light": "#2f6b4f",
    "berry": "#c8323a",
    "berry_light": "#e2483d",
    "berry_deep": "#8f1f2a",
    "gold": "#f2c14e",
    "gold_deep": "#c99526",
    # card paper, kraft labels and twine
    "paper": "#f7efe2",
    "paper_edge": "#e3d5bf",
    "kraft": "#e9dcc6",
    "kraft_deep": "#c9b18c",
    "twine": "#a8553a",
    # text on paper
    "ink": "#1d2a44",
    "ink_soft": "#3a4560",
    "muted": "#6b7386",
    # text on the night sky
    "cream": "#f6efe2",
    "cream_soft": "#c9d3e6",
    # the cottage and the tree trunks
    "wood": "#7a2f3a",
    "bark": "#4a2f22",
    "window": "#f2c14e",
    "bulbs": ["#e2483d", "#f2c14e", "#3fa66b", "#5ab0e0"],
    # one paper band per project, also the toolkit's group colours
    "bands": {"red": "#c8323a", "green": "#2f6b4f", "gold": "#d9a23a", "blue": "#3a6ea5"},
    # things drawn straight on the page (headings) need a version for each GitHub theme
    "on_dark": {"shadow": "#000000", "shadow_alpha": 0.55, "snow": "#c9d3e6"},
    "on_light": {"shadow": "#1d2a44", "shadow_alpha": 0.22, "snow": "#9fb0c8"},
}

THEMES = {"halloween": HALLOWEEN, "aero": AERO}
