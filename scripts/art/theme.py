"""The colours. Every drawing takes them from here."""
from __future__ import annotations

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
}
