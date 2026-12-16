"""Frutiger Aero drawing kit: sky, sun, clouds, light ribbons, glossy hills, water,
bubbles, fish, frosted glass, Aqua gel, capsule tags and glossy orbs.

Every function returns SVG markup for a Doc. Each piece is drawn complete where it
rests and only moves around that spot, so with motion switched off
(prefers-reduced-motion) the picture still looks finished."""
from __future__ import annotations

import math

from .icons import icon
from .motifs import _clear
from .svg import Doc, f, mix, smooth_d
from .typeset import sans

# Shared keyframes. Each one starts from, or passes through, the drawn position.
KEYFRAMES = {
    "adrift": "@keyframes adrift{0%,100%{transform:translateX(0)}50%{transform:translateX(var(--d))}}",
    "abob": "@keyframes abob{0%,100%{transform:translateY(0)}50%{transform:translateY(var(--b))}}",
    "aspin": "@keyframes aspin{to{transform:rotate(360deg)}}",
    "apulse": "@keyframes apulse{0%,100%{opacity:var(--lo)}50%{opacity:1}}",
    "aglint": "@keyframes aglint{0%,100%{opacity:.12}50%{opacity:.95}}",
    "arise": ("@keyframes arise{0%{transform:translateY(var(--a));opacity:0}12%,80%{opacity:1}"
              "100%{transform:translateY(var(--z));opacity:0}}"),
    "awob": "@keyframes awob{0%,100%{transform:translateX(-3px)}50%{transform:translateX(3px)}}",
    "atail": "@keyframes atail{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.68)}}",
    "afin": "@keyframes afin{0%,100%{transform:rotate(0)}50%{transform:rotate(-20deg)}}",
}


def need(doc: Doc, *keys: str) -> None:
    for key in keys:
        doc.once(key, KEYFRAMES[key])


def blur(doc: Doc, sd: float) -> str:
    """url() of a Gaussian blur, defined once per file for each strength."""
    gid = doc.shared(f"blur{f(sd).replace('.', '_')}-", lambda gid: (
        f'<filter id="{gid}" x="-50%" y="-50%" width="200%" height="200%">'
        f'<feGaussianBlur stdDeviation="{f(sd)}"/></filter>'))
    return f"url(#{gid})"


def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def _bez_slope(p0, p1, p2, p3, t):
    u = 1 - t
    return tuple(3 * u * u * (b - a) + 6 * u * t * (c - b) + 3 * t * t * (d - c) for a, b, c, d in zip(p0, p1, p2, p3))


# ----- sky ------------------------------------------------------------------------

def sky(doc: Doc, T: dict, w: float, h: float) -> str:
    """Daytime sky: deep azure overhead, fading to bright haze at the horizon."""
    base = doc.linear([(0, T["sky0"]), (0.4, T["sky1"]), (0.72, T["sky2"]), (0.9, T["sky3"]), (1, T["haze"])])
    haze = doc.radial([(0, "#ffffff", 0.5), (1, "#ffffff", 0)], cx=0.5, cy=1.05, r=0.62)
    return (f'<rect width="{f(w)}" height="{f(h)}" fill="{base}"/>'
            f'<rect width="{f(w)}" height="{f(h)}" fill="{haze}"/>')


def sun(doc: Doc, T: dict, cx: float, cy: float, r: float, toward=None) -> str:
    """The sun: a wide warm glow, slowly turning rays, a bright core and a lens flare
    whose ghosts line up toward `toward` (by default down and to the left)."""
    need(doc, "aspin", "apulse")
    tx, ty = toward if toward else (cx - 12 * r, cy + 9 * r)
    glow = doc.radial([(0, T["sun"], 0.95), (0.12, T["sun_glow"], 0.85), (0.4, T["sun_glow"], 0.28), (1, T["sun_glow"], 0)])
    ray_fill = doc.radial([(0, "#ffffff", 0.6), (0.35, "#ffffff", 0.2), (1, "#ffffff", 0)],
                          cx=0, cy=0, r=r * 7, units="userSpaceOnUse")
    rays = []
    for i in range(18):
        a = math.radians(i * 20 + 4)
        length, half = (r * 7, math.radians(2.6)) if i % 2 == 0 else (r * 4.6, math.radians(1.7))
        rays.append(f"M0 0L{f(length * math.cos(a - half))} {f(length * math.sin(a - half))}"
                    f"L{f(length * math.cos(a + half))} {f(length * math.sin(a + half))}Z")
    core = doc.radial([(0, "#ffffff"), (0.62, "#ffffff"), (0.86, "#fffbe3"), (1, T["sun_glow"], 0.85)])
    bloom = doc.radial([(0, "#ffffff", 0.95), (0.55, "#ffffff", 0.6), (1, "#ffffff", 0)])
    streak = doc.linear([(0, "#ffffff", 0), (0.5, "#ffffff", 0.85), (1, "#ffffff", 0)], 0, 0, 1, 0)
    ghosts = []
    for t, size, col, op in ((0.3, 0.5, T["sun_glow"], 0.4), (0.48, 0.26, "#a6f6ff", 0.45), (0.62, 1.1, T["bubble"], 0.16),
                             (0.8, 0.4, "#ceffa3", 0.32), (1.0, 1.7, "#a6f6ff", 0.13)):
        g = doc.radial([(0, col, op * 0.3), (0.78, col, op), (1, col, 0)])
        ghosts.append(f'<circle cx="{f(cx + (tx - cx) * t)}" cy="{f(cy + (ty - cy) * t)}" r="{f(r * size)}" fill="{g}"/>')
    return (f'<g style="--lo:.72;animation:apulse 7s ease-in-out infinite">'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * 5.5)}" fill="{glow}"/></g>'
            f'<g transform="translate({f(cx)} {f(cy)})"><g style="animation:aspin 160s linear infinite">'
            f'<path d="{"".join(rays)}" fill="{ray_fill}"/></g></g>'
            f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(r * 9)}" ry="{f(r * 0.16)}" fill="{streak}"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * 1.7)}" fill="{bloom}"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{core}"/>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * 1.5)}" stroke="#ffffff" stroke-opacity=".22" stroke-width="{f(r * 0.06)}"/>'
            + "".join(ghosts))


# One cumulus at scale 1: puffs (dx, dy, r) whose bottoms all sit on y=40, over a flat base.
_PUFFS = [(-108, 18, 22), (-74, 4, 36), (-36, -12, 52), (-50, -40, 30), (12, -16, 56), (36, -50, 34), (60, -2, 42), (98, 14, 26)]


def clouds(doc: Doc, T: dict, specs) -> str:
    """Puffy cumulus clouds. Each spec is (cx, cy, scale) or (cx, cy, scale, drift);
    with motion allowed a cloud slides `drift` px sideways and back, slowly."""
    need(doc, "adrift")
    soft = blur(doc, 7)
    puff = "url(#" + doc.shared("puff", lambda gid: (
        f'<radialGradient id="{gid}" cx=".38" cy=".3" r=".78">'
        f'<stop offset="0" stop-color="#ffffff"/><stop offset=".7" stop-color="#ffffff"/>'
        f'<stop offset=".92" stop-color="{mix("#ffffff", T["cloud_shade"], 0.45)}"/><stop offset="1" stop-color="{T["cloud_shade"]}"/>'
        f'</radialGradient>')) + ")"
    out = []
    for cx, cy, s, *rest in specs:
        drift = rest[0] if rest else 26 * s * doc.rng.choice((-1, 1))
        circles = [f'<circle cx="{f(cx + dx * s)}" cy="{f(cy + dy * s)}" r="{f(r * s)}"/>'
                   for dx, dy, r in sorted(_PUFFS, key=lambda p: p[1])]
        base = f'<rect x="{f(cx - 108 * s)}" y="{f(cy + 10 * s)}" width="{f(206 * s)}" height="{f(30 * s)}" rx="{f(15 * s)}"/>'
        under = doc.linear([(0, T["cloud_deep"], 0), (0.6, T["cloud_deep"], 0), (1, T["cloud_deep"], 0.55)],
                           0, cy - 84 * s, 0, cy + 40 * s, units="userSpaceOnUse")
        white_base = base.replace("<rect ", '<rect fill="#ffffff" ')
        m = doc.uid("cloud")  # the shading under the cloud, laid once over its whole outline
        doc.define(f'<mask id="{m}" maskUnits="userSpaceOnUse" x="{f(cx - 140 * s)}" y="{f(cy - 100 * s)}" '
                   f'width="{f(280 * s)}" height="{f(150 * s)}"><g fill="#ffffff">{"".join(circles)}{white_base}</g></mask>')
        dur = doc.rng.uniform(40, 64)
        out.append(f'<g style="--d:{f(drift)}px;animation:adrift {f(dur)}s ease-in-out {f(-doc.rng.uniform(0, dur))}s infinite">'
                   f'<g fill="#ffffff" opacity=".6" filter="{soft}">{"".join(circles)}{base}</g>'
                   f'<g fill="{puff}">{white_base}{"".join(circles)}</g>'
                   f'<rect x="{f(cx - 140 * s)}" y="{f(cy - 100 * s)}" width="{f(280 * s)}" height="{f(150 * s)}" '
                   f'fill="{under}" mask="url(#{m})"/></g>')
    return "".join(out)


def ribbons(doc: Doc, T: dict, w: float, h: float) -> str:
    """Sweeping bands of light across the sky, widest in the middle and fading at both ends."""
    need(doc, "adrift", "apulse")
    out = []
    for y_left, y_right, bow, thick, op in ((0.92, 0.14, 0.2, 0.11, 0.42), (0.99, 0.32, 0.16, 0.05, 0.34),
                                            (0.8, 0.03, 0.26, 0.03, 0.5)):
        p0, p3 = (-0.06 * w, y_left * h), (1.06 * w, y_right * h)
        p1, p2 = (0.35 * w, (y_left + bow) * h), (0.62 * w, (y_right - bow) * h)
        upper, lower = [], []
        for i in range(25):
            t = i / 24
            x, y = _bez(p0, p1, p2, p3, t)
            dx, dy = _bez_slope(p0, p1, p2, p3, t)
            n = math.hypot(dx, dy)
            half = thick * h * math.sin(math.pi * t) ** 1.2 / 2 + 0.4
            upper.append((x + dy / n * half, y - dx / n * half))
            lower.append((x - dy / n * half, y + dx / n * half))
        fill = doc.linear([(0, "#ffffff", 0), (0.3, "#ffffff", op), (0.65, "#ffffff", op * 0.7), (1, "#ffffff", 0)], 0, 0, 1, 0)
        edge = doc.linear([(0, "#ffffff", 0), (0.35, "#ffffff", min(1, op + 0.4)), (1, "#ffffff", 0)], 0, 0, 1, 0)
        drift, dur = doc.rng.uniform(-24, 24), doc.rng.uniform(30, 44)
        out.append(f'<g style="--d:{f(drift)}px;--lo:.55;animation:adrift {f(dur)}s ease-in-out infinite,'
                   f'apulse {f(dur / 4)}s ease-in-out {f(-doc.rng.uniform(0, 8))}s infinite">'
                   f'<path d="{smooth_d(upper + lower[::-1])}" fill="{fill}"/>'
                   f'<path d="{smooth_d(upper, close=False)}" stroke="{edge}" stroke-width="1.3"/></g>')
    return "".join(out)


# ----- land and water -----------------------------------------------------------------

def hills(doc: Doc, T: dict, layers) -> str:
    """Rolling glossy hills, far to near. Each layer is (crest points, base y, (highlight, base colour)):
    lit along the crest, with a soft glossy highlight under the tallest shoulder."""
    soft = blur(doc, 5)
    out = []
    for pts, base, (hi, lo) in layers:
        crest = smooth_d(pts, close=False)
        x0, x1 = pts[0][0], pts[-1][0]
        top = min(y for _, y in pts)
        body = doc.linear([(0, hi), (0.22, mix(hi, lo, 0.5)), (1, lo)], 0, top, 0, base, units="userSpaceOnUse")
        shape = f"{crest}L{f(x1)} {f(base)}L{f(x0)} {f(base)}Z"
        clip = doc.uid("hill")
        doc.define(f'<clipPath id="{clip}"><path d="{shape}"/></clipPath>')
        sheen = doc.linear([(0, "#ffffff", 0.1), (0.5, "#ffffff", 0.55), (1, "#ffffff", 0.1)], x0, 0, x1, 0, units="userSpaceOnUse")
        out.append(f'<path d="{shape}" fill="{body}"/>'
                   f'<g clip-path="url(#{clip})">'
                   f'<path d="{crest}" stroke="{hi}" stroke-width="22" filter="{soft}"/>'
                   f'<path d="{crest}" transform="translate(0 9)" stroke="{sheen}" stroke-width="5" filter="{blur(doc, 2.5)}"/></g>'
                   f'<path d="{crest}" stroke="#ffffff" stroke-opacity=".6" stroke-width="1.5"/>')
    return "".join(out)


def lake(doc: Doc, T: dict, box, sun_x: float | None = None, reflect: str = "") -> str:
    """Still water reflecting the sky, with twinkling glints and, under the sun, a column of them.
    `reflect` is markup (usually the hills) mirrored in the water, faint and soft."""
    need(doc, "aglint")
    x0, y0, x1, y1 = box
    water = doc.linear([(0, T["water_hi"]), (0.32, T["water1"]), (1, T["water0"])], 0, y0, 0, y1, units="userSpaceOnUse")
    glints = []
    for _ in range(int((x1 - x0) / 34)):
        y = doc.rng.uniform(y0 + 5, y1 - 3)
        length = doc.rng.uniform(14, 44) * (0.6 + (y - y0) / (y1 - y0))
        glints.append((doc.rng.uniform(x0, x1 - length), y, length, doc.rng.uniform(1, 1.8)))
    if sun_x is not None:
        for i in range(9):
            length = doc.rng.uniform(10, 18) + i * 3
            glints.append((sun_x - length / 2 + doc.rng.uniform(-1, 1) * (3 + i * 2), y0 + 4 + i * (y1 - y0 - 6) / 9, length, 2.2))
    out = [f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}" fill="{water}"/>']
    if reflect:
        clip = doc.uid("water")
        doc.define(f'<clipPath id="{clip}"><rect x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}"/></clipPath>')
        fade = doc.linear([(0, T["water_hi"], 0), (1, T["water1"], 0.85)], 0, y0, 0, y1, units="userSpaceOnUse")
        out.append(f'<g clip-path="url(#{clip})"><g opacity=".38" transform="translate(0 {f(2 * y0)}) scale(1 -1)">{reflect}</g>'
                   f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}" fill="{fade}"/></g>')
    out.append(f'<path d="M{f(x0)} {f(y0 + 0.75)}H{f(x1)}" stroke="#ffffff" stroke-opacity=".8" stroke-width="1.5"/>')
    for x, y, length, width in glints:
        dur = doc.rng.uniform(2.5, 5)
        out.append(f'<path d="M{f(x)} {f(y)}h{f(length)}" stroke="#ffffff" stroke-width="{f(width)}" stroke-linecap="round" '
                   f'opacity=".6" style="animation:aglint {f(dur)}s ease-in-out {f(-doc.rng.uniform(0, dur))}s infinite"/>')
    return "".join(out)


# ----- bubbles and fish -----------------------------------------------------------------

def _bubble(doc: Doc, T: dict, gid: str) -> str:
    """A unit bubble (radius 1): clear middle, tinted rim, a faint rainbow sheen and two highlights."""
    body = doc.radial([(0, "#ffffff", 0), (0.6, T["bubble"], 0.08), (0.84, T["bubble"], 0.32),
                       (0.95, "#ffffff", 0.8), (1, "#ffffff", 0.95)])
    sheen = doc.linear([(0, "#ffb3e6", 0), (0.45, "#a8f4ff", 0.55), (1, "#d8ff9e", 0)], 0, 0, 1, 1)
    hi = doc.radial([(0, "#ffffff", 1), (0.6, "#ffffff", 0.55), (1, "#ffffff", 0)])
    return (f'<g id="{gid}"><circle r="1" fill="{body}"/><circle r=".9" stroke="{sheen}" stroke-width=".08"/>'
            f'<ellipse cx="-.36" cy="-.44" rx=".4" ry=".22" transform="rotate(-38 -.36 -.44)" fill="{hi}"/>'
            f'<ellipse cx=".44" cy=".5" rx=".15" ry=".08" transform="rotate(-38 .44 .5)" fill="#ffffff" fill-opacity=".6"/></g>')


def _bubble_light(doc: Doc, T: dict, gid: str) -> str:
    """The unit bubble for light backgrounds, where a white rim would vanish: a clear blue rim instead."""
    body = doc.radial([(0, "#ffffff", 0), (0.62, T["bubble"], 0.07), (0.86, T["blue"], 0.18),
                       (0.96, T["blue"], 0.5), (1, T["blue"], 0.66)])
    sheen = doc.linear([(0, "#ff8fd5", 0), (0.45, "#3fd0ff", 0.6), (1, "#9be35a", 0)], 0, 0, 1, 1)
    return (f'<g id="{gid}"><circle r="1" fill="{body}"/><circle r=".9" stroke="{sheen}" stroke-width=".08"/>'
            f'<ellipse cx="-.36" cy="-.44" rx=".4" ry=".22" transform="rotate(-38 -.36 -.44)" fill="#ffffff" fill-opacity=".9"/>'
            f'<ellipse cx=".44" cy=".5" rx=".15" ry=".08" transform="rotate(-38 .44 .5)" fill="{T["blue"]}" fill-opacity=".35"/></g>')


def bubbles(doc: Doc, T: dict, box, n: int, size=(5, 18), avoid=(), light: bool = False) -> str:
    """`n` glassy bubbles resting inside `box` (none touching `avoid`); with motion allowed
    each one rises through the box, wobbling, and starts again from the bottom.
    `light` draws them with a blue rim, for pale backgrounds. Resting bubbles never touch."""
    need(doc, "arise", "awob")
    gid = (doc.shared("bubble-light", lambda gid: _bubble_light(doc, T, gid)) if light
           else doc.shared("bubble", lambda gid: _bubble(doc, T, gid)))
    x0, y0, x1, y1 = box
    out, placed, tries = [], [], 0
    while len(out) < n and tries < n * 60:
        tries += 1
        r = doc.rng.uniform(*size)
        x, y = doc.rng.uniform(x0 + r, x1 - r), doc.rng.uniform(y0 + r, y1 - r)
        if not all(_clear(px, py, avoid) for px in (x - r, x + r) for py in (y - r, y + r)):
            continue
        if any(math.hypot(x - bx, y - by) < r + br + 4 for bx, by, br in placed):
            continue
        placed.append((x, y, r))
        dur = (y1 - y0 + 2 * r + 12) / (12 + r * 0.9)
        wob = doc.rng.uniform(2.4, 4.4)
        out.append(f'<g style="--a:{f(y1 + r + 6 - y)}px;--z:{f(y0 - r - 6 - y)}px;'
                   f'animation:arise {f(dur)}s linear {f(-doc.rng.uniform(0, dur))}s infinite">'
                   f'<g style="animation:awob {f(wob)}s ease-in-out {f(-doc.rng.uniform(0, wob))}s infinite">'
                   f'<use href="#{gid}" transform="translate({f(x)} {f(y)}) scale({f(r, 3)})"/></g></g>')
    return "".join(out)


def bubble(doc: Doc, T: dict, x: float, y: float, r: float, light: bool = False, bob: float = 0.0) -> str:
    """One bubble at (x, y); `bob` px of gentle up-and-down drift when motion is allowed."""
    gid = (doc.shared("bubble-light", lambda gid: _bubble_light(doc, T, gid)) if light
           else doc.shared("bubble", lambda gid: _bubble(doc, T, gid)))
    use = f'<use href="#{gid}" transform="translate({f(x)} {f(y)}) scale({f(r, 3)})"/>'
    if not bob:
        return use
    need(doc, "abob")
    dur = doc.rng.uniform(2.6, 4.2)
    return f'<g style="--b:{f(-bob)}px;animation:abob {f(dur)}s ease-in-out {f(-doc.rng.uniform(0, dur))}s infinite">{use}</g>'


# A fish facing right, centred on 0,0, about 120 units nose to tail.
_FISH_BODY = [(58, 2), (38, -22), (6, -28), (-26, -18), (-44, -2), (-26, 16), (8, 26), (40, 20)]


def fish(doc: Doc, colors, path, scale: float = 1.0, dur: float = 24.0) -> str:
    """A glossy tropical fish. `colors` is (body, fins, stripe); `path` is
    ((x_start, y), (x_home, y), (x_end, y)): it rests at home when motion is off,
    otherwise it swims start → home → end, bobbing and wagging its tail."""
    need(doc, "abob", "atail", "afin")
    (xs, ys), (xh, yh), (xe, ye) = path
    body_c, fin_c, stripe_c = colors
    face = 1 if xe >= xs else -1
    d1, d2 = math.hypot(xh - xs, yh - ys), math.hypot(xe - xh, ye - yh)
    name = doc.uid("swim")
    doc.style(f"@keyframes {name}{{0%{{transform:translate({f(xs - xh)}px,{f(ys - yh)}px)}}"
              f"{f(100 * d1 / (d1 + d2))}%{{transform:translate(0,0)}}"
              f"100%{{transform:translate({f(xe - xh)}px,{f(ye - yh)}px)}}}}")
    body_d = smooth_d(_FISH_BODY)
    clip = doc.uid("fishclip")
    doc.define(f'<clipPath id="{clip}"><path d="{body_d}"/></clipPath>')
    shade = doc.linear([(0, mix(body_c, "#3a1300", 0.2)), (0.5, body_c), (1, mix(body_c, "#ffffff", 0.5))])
    fin = doc.linear([(0, fin_c, 0.95), (1, mix(fin_c, "#ffffff", 0.35), 0.85)])
    gloss = doc.linear([(0, "#ffffff", 0.8), (1, "#ffffff", 0)])
    edge = mix(body_c, "#2a0d00", 0.45)
    line = f'stroke="{edge}" stroke-opacity=".5" stroke-width="1.2"'
    drawn = (f'<g transform="translate(-40 0)"><g style="animation:atail .7s ease-in-out infinite">'
             f'<path d="M4 -5L-24 -25Q-13 0 -24 25L4 5Z" fill="{fin}" {line}/></g></g>'
             f'<path d="M-16 -21Q0 -48 24 -26Q4 -22 -16 -21Z" fill="{fin}" {line}/>'
             f'<path d="M-8 22Q4 38 18 23Z" fill="{fin}" {line}/>'
             f'<path d="{body_d}" fill="{shade}" stroke="{edge}" stroke-opacity=".55" stroke-width="1.4"/>'
             f'<g clip-path="url(#{clip})">'
             f'<path d="M14 -30C8 -10 8 10 14 30M-20 -30C-26 -10 -26 10 -20 30" stroke="{edge}" stroke-opacity=".45" stroke-width="12"/>'
             f'<path d="M14 -30C8 -10 8 10 14 30M-20 -30C-26 -10 -26 10 -20 30" stroke="{stripe_c}" stroke-width="8.5"/>'
             f'<ellipse cx="6" cy="-15" rx="36" ry="9" fill="{gloss}"/></g>'
             f'<g transform="translate(6 8)"><g style="animation:afin 1.1s ease-in-out infinite">'
             f'<path d="M0 0Q-14 6 -18 17Q-4 13 0 0Z" fill="{fin}" opacity=".9"/></g></g>'
             f'<circle cx="36" cy="-6" r="7.5" fill="#ffffff" stroke="{edge}" stroke-opacity=".4"/>'
             f'<circle cx="37.6" cy="-5.6" r="4.2" fill="#0c2d57"/><circle cx="35.8" cy="-7.8" r="1.6" fill="#ffffff"/>'
             f'<path d="M57 6q-4 3 -9 2" stroke="{edge}" stroke-width="1.6" stroke-linecap="round"/>')
    return (f'<g style="animation:{name} {f(dur)}s linear {f(-doc.rng.uniform(0, dur))}s infinite">'
            f'<g style="--b:-5px;animation:abob {f(doc.rng.uniform(2.4, 3.2))}s ease-in-out infinite">'
            f'<g transform="translate({f(xh)} {f(yh)}) scale({f(face * scale, 3)} {f(scale, 3)})">{drawn}</g></g></g>')


# ----- glass, gel and orbs ---------------------------------------------------------------

def glass(doc: Doc, T: dict, x: float, y: float, w: float, h: float, rx: float = 22, *, shadow: bool = True) -> str:
    """A frosted glass panel: soft shadow, milky body, a sweeping gloss over the top and a bright rim."""
    body = doc.linear([(0, "#ffffff", 0.88), (0.45, "#f6fcff", 0.76), (1, "#eef8ff", 0.8)])
    gloss = doc.linear([(0, "#ffffff", 0.95), (1, "#ffffff", 0.08)])
    rim = doc.linear([(0, "#ffffff", 1), (0.5, "#ffffff", 0.45), (1, "#ffffff", 0.9)])
    gh, i = min(h * 0.46, 120), 2
    r2 = max(rx - i, 0)
    gloss_d = (f"M{f(x + i)} {f(y + gh)}V{f(y + i + r2)}Q{f(x + i)} {f(y + i)} {f(x + i + r2)} {f(y + i)}"
               f"H{f(x + w - i - r2)}Q{f(x + w - i)} {f(y + i)} {f(x + w - i)} {f(y + i + r2)}"
               f"V{f(y + gh * 0.62)}Q{f(x + w * 0.55)} {f(y + gh * 1.08)} {f(x + i)} {f(y + gh)}Z")
    out = ""
    if shadow:  # masked so it falls only around the panel, never seen through it
        m, pad = doc.uid("outside"), 50
        doc.define(f'<mask id="{m}" maskUnits="userSpaceOnUse" x="{f(x - pad)}" y="{f(y - pad)}" width="{f(w + 2 * pad)}" '
                   f'height="{f(h + 2 * pad)}"><rect x="{f(x - pad)}" y="{f(y - pad)}" width="{f(w + 2 * pad)}" height="{f(h + 2 * pad)}" '
                   f'fill="#ffffff"/><rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="#000000"/></mask>')
        out += (f'<g mask="url(#{m})"><rect x="{f(x + 10)}" y="{f(y + 14)}" width="{f(w - 20)}" height="{f(h - 8)}" rx="{f(rx)}" '
                f'fill="{T["shadow"]}" opacity=".26" filter="{blur(doc, 10)}"/></g>')
    return (out + f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{body}"/>'
            f'<path d="{gloss_d}" fill="{gloss}"/>'
            f'<rect x="{f(x + 0.75)}" y="{f(y + 0.75)}" width="{f(w - 1.5)}" height="{f(h - 1.5)}" rx="{f(rx - 0.75)}" '
            f'stroke="{rim}" stroke-width="1.5"/>'
            f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" stroke="{T["shadow"]}" stroke-opacity=".16"/>')


def gel(doc: Doc, x: float, y: float, w: float, h: float, top: str, bottom: str, *,
        rx: float | None = None, shine: float = 0.95, shadow: bool = True) -> str:
    """An Aqua gel pill: deep colour under a glossy cap, glowing brighter toward the bottom."""
    rx = h / 2 if rx is None else rx
    base = doc.linear([(0, mix(top, "#ffffff", 0.12)), (0.48, top), (1, bottom)])
    glow = doc.radial([(0, mix(bottom, "#ffffff", 0.55), 0.95), (1, bottom, 0)], cx=0.5, cy=1.05, r=0.62)
    gloss = doc.linear([(0, "#ffffff", shine), (1, "#ffffff", shine * 0.2)])
    edge = mix(top, "#001a3d", 0.4)
    cap = min(rx, h / 2)
    gh = h * 0.46
    out = ""
    if shadow:
        out += (f'<rect x="{f(x + h * 0.2)}" y="{f(y + h * 0.22)}" width="{f(w - h * 0.4)}" height="{f(h * 0.9)}" '
                f'rx="{f(rx)}" fill="{edge}" opacity=".35" filter="{blur(doc, max(2, round(h * 0.08)))}"/>')
    return (out + f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{base}"/>'
            f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="{f(h)}" rx="{f(rx)}" fill="{glow}"/>'
            f'<rect x="{f(x + cap * 0.55)}" y="{f(y + h * 0.06)}" width="{f(w - cap * 1.1)}" height="{f(gh)}" '
            f'rx="{f(min(rx, gh / 2))}" fill="{gloss}"/>'
            f'<rect x="{f(x + 0.5)}" y="{f(y + 0.5)}" width="{f(w - 1)}" height="{f(h - 1)}" rx="{f(rx - 0.5)}" '
            f'stroke="{edge}" stroke-opacity=".6"/>')


def capsule_width(text: str, size: float, tracking: float = 0.0) -> float:
    return sans(600).width(text, size, tracking) - size * tracking + size * 1.6


def capsule(doc: Doc, T: dict, x: float, y: float, text: str, size: float, tint: str, *,
            tracking: float = 0.0) -> tuple[str, float]:
    """A small glossy tag with white text; (x, y) is its top-left. Returns (markup, width)."""
    face = sans(600)
    h, pad = size * 1.9, size * 0.8
    w = capsule_width(text, size, tracking)
    base = y + h / 2 + face.cap * size / face.upm / 2
    markup = (gel(doc, x, y, w, h, mix(tint, "#00132e", 0.18), mix(tint, "#ffffff", 0.3), shine=0.42, shadow=False)
              + face.text(doc, text, x + pad, base + size * 0.07, size, mix(tint, "#001226", 0.6), tracking=tracking,
                          attrs='opacity=".55"')
              + face.text(doc, text, x + pad, base, size, "#ffffff", tracking=tracking))
    return markup, w


def orb(doc: Doc, T: dict, x: float, y: float, r: float, icon_name: str | None, *, tint: str | None = None,
        shadow: bool = True) -> str:
    """A glossy sphere with a white line icon inside (none if `icon_name` is None), on a soft shadow."""
    tint = tint or T["blue"]
    deep = mix(tint, "#00132e", 0.45)
    body = doc.radial([(0, mix(tint, "#ffffff", 0.5)), (0.5, tint), (1, deep)], cx=0.45, cy=0.35, r=0.7, fx=0.42, fy=0.28)
    glow = doc.radial([(0, mix(tint, "#ffffff", 0.65), 0.9), (1, tint, 0)], cx=0.5, cy=1, r=0.5)
    spec = doc.linear([(0, "#ffffff", 0.92), (1, "#ffffff", 0.05)])
    size = r * 1.05
    under = (f'<ellipse cx="{f(x)}" cy="{f(y + r * 0.98)}" rx="{f(r * 0.78)}" ry="{f(r * 0.16)}" fill="{T["shadow"]}" '
             f'opacity=".3" filter="{blur(doc, 3)}"/>') if shadow else ""
    mark = (f'<g opacity=".35">{icon(doc, icon_name, deep, x - size / 2, y - size / 2 + r * 0.05, size)}</g>'
            + icon(doc, icon_name, "#ffffff", x - size / 2, y - size / 2, size)) if icon_name else ""
    return (under + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{body}"/>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{glow}"/>'
            + mark
            + f'<ellipse cx="{f(x)}" cy="{f(y - r * 0.5)}" rx="{f(r * 0.68)}" ry="{f(r * 0.4)}" fill="{spec}"/>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r - 0.5)}" stroke="#ffffff" stroke-opacity=".5"/>')
