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

WINTER = {
    "name": "winter",
    # the night sky in cut layers, from the top of the picture down to the horizon
    "sky": ["#0f1938", "#142347", "#1a305c", "#234072"],
    "star": "#eaf3ff",
    # northern lights: the bright hem of the curtain, its middle, its top
    "aurora": ["#a8f7d2", "#3fdcb4", "#7a6ce0"],
    # folded-paper mountains: (lit side, shaded side, snow in light, snow in shade)
    "peaks_far": ("#3a5a8f", "#2c4778", "#9db8dc", "#6d8bb8"),
    "peaks_near": ("#30507f", "#223c66", "#dbe9f8", "#94b1d6"),
    # snow, near to far
    "snow": "#f7fafe",
    "snow_cool": "#dfeaf6",
    "snow_mid": "#b9cfe6",
    "snow_far": "#86a5cb",
    # the frozen lake
    "ice": "#4a83ab",
    "ice_light": "#6ea7c9",
    "ice_deep": "#336890",
    "groove": "#f7fcff",
    # spruces, near and far
    "pine": "#0f3b45",
    "pine_light": "#1a5560",
    "bark": "#3d2a2c",
    # the few warm things: windows, Grace's mustard hat, wood
    "amber": "#ffc86b",
    "amber_deep": "#f09a3e",
    "mustard": "#e9a93b",
    "mustard_deep": "#c07f22",
    "wood": "#7d4a3c",
    "wood_deep": "#57312c",
    # red is kept for things that are wrong: a duplicate, a fake, a lost rule
    "red": "#e2504a",
    "red_deep": "#a8323a",
    # teal is Grace's own colour, and means "checked"
    "teal": "#26b2b4",
    "teal_deep": "#0f8f90",
    # sunrise on the trail map: the sky from the top down, and peaks with the first light on them
    "dawn": ["#1b2a5c", "#39407f", "#6f5795", "#b9748f", "#f0ab86"],
    "peaks_dawn": ("#7f6c9c", "#454a84", "#ffdcc6", "#8f94c9"),
    "sun": "#ffe6bd",
    "slope": ["#9aaed8", "#adc1e4", "#c0d2ec"],
    # its four runs, dark enough for white words
    "runs": ["#0d7c80", "#5b4fc0", "#2b7d55", "#a4621b"],
    # letters cut from ice
    "ice_letter": "#bfe4f3",
    "ice_letter_side": "#3d8fb0",
    # text on snow and on the night sky
    "ink": "#15233f",
    "ink_soft": "#3c4e6d",
    "muted": "#5a6c8b",
    "cream": "#f3f8ff",
    "cream_soft": "#c6d6ec",
}

THEMES = {"halloween": HALLOWEEN, "aero": AERO}
