"""The penguin who helps out around the page."""
from __future__ import annotations

from .svg import Doc, f

COAT = "#1b2433"


def penguin(d: Doc, T: dict, *, coat: str = COAT, scarf: tuple[str, str] | None = None, feet: bool = False, flippers: str = "hold",
            breeze: bool = True) -> str:
    """Facing left, bottom centre on (0, 0), about 40 tall.
    flippers: "hold" reaches forward (for a steering wheel), "wave" holds one up, ready to be
    waved by the CSS class "flipper".
    breeze: the end of its scarf flutters. In a crowd nobody sees that, and it costs the browser time."""
    front, back = scarf or (T["teal"], T["teal_deep"])
    belly = T["snow"]
    flutters = ' class="scarf"' if breeze else ""
    if breeze:
        d.once("scarf", ".scarf{transform-box:fill-box;transform-origin:0 50%;animation:scarf .5s ease-in-out infinite}"
                        "@keyframes scarf{0%,100%{transform:skewY(-7deg)}50%{transform:skewY(9deg)}}")
    out = [f'<path d="M-12 0.5L-3 -3.5L-1 0.5ZM1 0.5L4 -3.5L12 0.5Z" fill="{T["amber_deep"]}"/>' if feet else ""]
    if flippers == "wave":
        d.once("flipper", ".flipper{transform-box:fill-box;transform-origin:0 100%;animation:flipper .5s ease-in-out infinite}"
                          "@keyframes flipper{0%,100%{transform:rotate(-14deg)}50%{transform:rotate(26deg)}}")
        out.append(f'<path class="flipper" d="M10 -19C16 -24 22 -30 23 -36C17 -35 11 -29 8 -22Z" fill="{coat}"/>')
    out.append(f'<path d="M-13 0C-17 -16 -14 -33 0 -40C14 -36 17 -16 13 0Z" fill="{coat}"/>'
               f'<path d="M-13 -1C-16 -14 -13 -24 -4 -26C4 -22 5 -8 2 0Z" fill="{belly}"/>'
               f'<path d="M-12 -31C-10 -25 -4 -25 -2 -30C-3 -35 -9 -36 -12 -31Z" fill="{belly}"/>'
               f'<circle cx="-6.5" cy="-31" r="1.7" fill="{coat}"/>'
               f'<path d="M-11 -29.5L-20 -27L-10.5 -25.5Z" fill="{T["amber_deep"]}"/>'
               f'<path d="M-13 -23Q0 -17 13 -22L12.5 -17.5Q0 -13 -12.5 -18.5Z" fill="{front}"/>'
               f'<path{flutters} d="M11 -21L26 -25L27 -19L12 -17Z" fill="{back}"/>')
    if flippers == "hold":
        out.append(f'<path d="M4 -15C-2 -13 -10 -12 -15 -13C-12 -8 -3 -7 5 -8Z" fill="{coat}"/>')
    else:
        out.append(f'<path d="M-3 -16C-9 -14 -14 -10 -17 -5C-12 -6 -6 -8 0 -12Z" fill="{coat}"/>')
    return "".join(out)
