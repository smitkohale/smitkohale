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

THEMES = {"halloween": HALLOWEEN}
