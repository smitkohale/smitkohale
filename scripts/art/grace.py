"""Grace, the mascot from github.com/smitkohale/grace, drawn as flat vector art.

Every outline comes from her 3D build script (assets/brand/mascot/build_grace.py),
which places each part in the pixels of the master render (1448 x 1086). So the
coordinates below are master-render pixels and she lines up with the original.
Parts are grouped so they can move on their own: eyes blink, an arm waves, the
top strand bounces, the tail wags and the cubes float.
"""
from __future__ import annotations

import math

from .svg import Doc, f, mix, poly_d, rot, smooth_d
from .svg import pivot as _pivot

# Colours sampled from the master render (see the build script and docs/DESIGN.md).
C = {
    "w_top": "#fffaf5", "w": "#f7ece4", "w_side": "#efe2d8", "w_shade": "#e3d2c6", "w_back": "#d8c4b7",
    "edge": "#dccbbf",
    "teal_hi": "#56cdcc", "teal": "#26b2b4", "teal_lo": "#0f8f90",
    "black_hi": "#453d38", "black": "#2c2826", "black_lo": "#1f1c1b",
    "amber": "#fec66d", "silver": "#bdb3ae", "silver_hi": "#ddd5d1",
    "glow": "#5fe3e3", "glow_hi": "#b8fbfa", "glow_lo": "#2fc3c4",
}

NECK = (690, 715)
SHOULDER_R = (829, 722)
SHOULDER_L = (553, 722)
AHOGE_BASE = (690, 330)
TAIL_BASE = (860, 830)


def _rect(x0, y0, x1, y1, fill, rx=0, extra=""):
    r = f' rx="{f(rx)}"' if rx else ""
    return f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}"{r} fill="{fill}"{extra}/>'


def _poly(points, fill, extra=""):
    return f'<path d="{poly_d(points)}" fill="{fill}"{extra}/>'


def _plate(points, fill, edge=None, extra=""):
    """A flat plate with a thin darker rim, like the bevel on the 3D model."""
    e = f' stroke="{edge}" stroke-width="3" stroke-linejoin="round"' if edge else ""
    return f'<path d="{poly_d(points)}" fill="{fill}"{e}{extra}/>'


def _ribbon(points, widths):
    """Upper and lower edges of a strip of the given widths along `points`."""
    upper, lower = [], []
    n = len(points)
    for i, (x, y) in enumerate(points):
        ax, ay = points[max(i - 1, 0)]
        bx, by = points[min(i + 1, n - 1)]
        tx, ty = bx - ax, by - ay
        length = math.hypot(tx, ty) or 1
        nx, ny = ty / length, -tx / length
        h = widths[i] / 2
        upper.append((x + nx * h, y + ny * h))
        lower.append((x - nx * h, y - ny * h))
    return upper, lower


def _cube(cx, cy, s, angle, top, left, right):
    """A small cube seen from slightly above."""
    h = s / 2
    top_face = [(0, -h * 1.05), (h * 0.95, -h * 0.5), (0, 0), (-h * 0.95, -h * 0.5)]
    left_face = [(-h * 0.95, -h * 0.5), (0, 0), (0, h * 1.05), (-h * 0.95, h * 0.55)]
    right_face = [(0, 0), (h * 0.95, -h * 0.5), (h * 0.95, h * 0.55), (0, h * 1.05)]
    def place(face):
        return [(cx + x, cy + y) for x, y in rot(face, angle)]
    return (_poly(place(left_face), left) + _poly(place(right_face), right) + _poly(place(top_face), top))


# ----- parts ---------------------------------------------------------------------------


def tail(doc: Doc) -> str:
    path = [(860, 830), (960, 845), (1060, 845), (1140, 815), (1180, 760), (1186, 688)]
    heights = [150, 160, 160, 140, 118, 92]
    up, lo = _ribbon(path, heights)
    mid_up, mid_lo = _ribbon(path, [h * 0.1 for h in heights])  # the ridge along the tube
    out = []
    for i in range(len(path) - 1):
        last = i == len(path) - 2
        top_col = C["w_top"] if i % 2 == 0 else "#fbf3ec"
        low_col = C["teal"] if last else (C["w_side"] if i % 2 == 0 else "#eadbd0")
        out.append(_poly([up[i], up[i + 1], mid_up[i + 1], mid_up[i]], top_col))
        out.append(_poly([mid_up[i], mid_up[i + 1], lo[i + 1], lo[i]], low_col))
    # flat end cap, teal like the master
    out.append(_poly([up[-1], lo[-1], (lo[-1][0] - 8, lo[-1][1] - 26), (up[-1][0] + 4, up[-1][1] - 22)], C["teal_lo"]))
    out.append(_plate([(1030, 755), (1098, 690), (1114, 700), (1068, 762)], C["teal"]))
    return "".join(out)


def scarf_tail() -> str:
    """The scarf's long end hanging behind her right hip."""
    return (_poly([(856, 745), (962, 758), (1000, 792), (996, 896), (936, 868), (846, 802)], C["black"])
            + _poly([(856, 745), (962, 758), (1000, 792), (930, 786)], C["black_hi"])
            + _poly([(968, 788), (1010, 792), (1006, 900), (982, 900)], C["teal"]))


def legs() -> str:
    out = []
    for x0, x1 in ((542, 659), (724, 841)):
        out.append(_rect(x0, 852, x1, 896, C["w_side"], 6))
        out.append(_rect(x0 - 3, 892, x1 + 3, 910, C["teal"], 3))
        out.append(_rect(x0 - 2, 908, x1 + 2, 952, C["black"], 7))
        out.append(_rect(x0 + 6, 912, x1 - 6, 920, C["black_hi"], 3))
    return "".join(out)


def body() -> str:
    return (_rect(541, 700, 844, 876, C["w"], 12)
            + _rect(541, 700, 600, 876, C["w_top"], 12)
            + _rect(800, 700, 844, 876, C["w_side"], 12))


def scarf() -> str:
    ends = (_poly([(560, 762), (522, 788), (531, 848), (566, 822)], C["black_lo"])
            + _poly([(546, 733), (504, 742), (480, 802), (521, 834), (550, 792)], C["black"]))
    collar = _rect(527, 715, 854, 781, C["black"], 6)
    flap = (_poly([(531, 717), (850, 717), (850, 780), (690, 845), (531, 780)], C["black"])
            + _poly([(531, 717), (850, 717), (850, 727), (531, 727)], C["black_hi"]))
    diamond = (f'<path d="M690 750L719 781L690 812L661 781ZM690 762L673 781L690 800L707 781Z" '
               f'fill="{C["teal"]}" fill-rule="evenodd"/>')
    buckle = "".join(_rect(a, c, b, d, C["silver"], 2)
                     for a, b, c, d in ((816, 825, 730, 796), (850, 859, 730, 796), (816, 859, 730, 739),
                                        (816, 859, 787, 796), (835, 840, 745, 781)))
    return ends + collar + flap + diamond + buckle


def arm() -> str:
    """Her right arm (viewer's right), hanging from the shoulder; it waves when rotated."""
    sx, sy = SHOULDER_R
    h = 25  # half width; styled like her boots so the hand reads at small sizes
    return (_rect(sx - h, sy - 10, sx + h, sy + 104, C["w"], 20)
            + _rect(sx - h, sy - 10, sx - h + 14, sy + 100, C["w_top"], 7)
            + _rect(sx - h - 3, sy + 90, sx + h + 3, sy + 108, C["teal"], 4)
            + f'<ellipse cx="{f(sx - h - 6)}" cy="{f(sy + 118)}" rx="13" ry="17" fill="{C["black"]}"/>'
            + _rect(sx - h - 11, sy + 102, sx + h + 11, sy + 152, C["black"], 22)
            + _rect(sx - h, sy + 109, sx + h - 4, sy + 117, C["black_hi"], 4))


def cubes(doc: Doc, cls_prefix: str = "cube") -> str:
    glow = doc.radial([(0, C["glow"], 0.55), (1, C["glow"], 0)])
    out = []
    for k, (cx, cy, size, angle) in enumerate(((1216, 613, 50, 14), (1241, 690, 36, -10), (1176, 560, 26, 30))):
        inner = (f'<circle cx="{cx}" cy="{cy}" r="{f(size * 1.25)}" fill="{glow}"/>'
                 + _cube(cx, cy, size, angle, C["glow_hi"], C["glow"], C["glow_lo"]))
        out.append(_pivot(cx, cy, f"{cls_prefix} {cls_prefix}{k}", inner))
    return "".join(out)


def eyes() -> str:
    out = []
    for ex in (572.5, 810):
        pupil = f'<g class="look">{_rect(ex + 0.5 - 11, 603, ex + 0.5 + 11, 662.5, C["amber"], 4)}</g>'
        eye = _rect(ex - 35, 565.6, ex + 35, 676, C["black"], 11) + pupil
        out.append(_pivot(ex, 620.8, "blink", eye))
    happy = "".join(
        f'<path d="M{f(ex - 30)} {f(640)}Q{f(ex)} {f(588)} {f(ex + 30)} {f(640)}" stroke="{C["black"]}" '
        f'stroke-width="17" stroke-linecap="round" fill="none"/>' for ex in (572.5, 810))
    return f'<g class="eyes-open">{"".join(out)}</g><g class="eyes-happy">{happy}</g>'


def cheeks() -> str:
    out = []
    for cx in (498, 879):
        plus = _rect(cx - 20.5, 660, cx + 20.5, 672, C["teal"], 3) + _rect(cx - 6, 645.5, cx + 6, 686.5, C["teal"], 3)
        out.append(_pivot(cx, 666, "cheek", plus))
    return "".join(out)


def ahoge() -> str:
    pts = [(680, 352), (692, 286), (708, 236), (735, 196), (770, 160), (806, 128)]
    widths = [70, 66, 62, 56, 46, 30]
    up, lo = _ribbon(pts, widths)
    white = _poly(up + lo[::-1], C["w"])
    shade = _poly(lo[:4] + [(x, y) for x, y in reversed([((u[0] + l[0]) / 2, (u[1] + l[1]) / 2) for u, l in zip(up[:4], lo[:4])])], C["w_side"])
    # teal on the tip, past x = 758 like the model
    t_up, t_lo = up[3:], lo[3:]
    teal = _poly(t_up + t_lo[::-1], C["teal"])
    teal_hi = _poly(t_up + [((u[0] + l[0]) / 2, (u[1] + l[1]) / 2) for u, l in zip(t_up, t_lo)][::-1], C["teal_hi"])
    return white + shade + teal + teal_hi


def bow() -> str:
    lobes = (
        [(915, 405), (930, 268), (1012, 248), (1010, 330), (985, 408)],
        [(955, 340), (1100, 312), (1126, 412), (960, 428)],
        [(950, 402), (1082, 455), (1130, 552), (1086, 572), (940, 452)],
    )
    out = []
    for lobe in lobes:
        out.append(_poly([(x + 16, y + 6) for x, y in lobe], C["teal"]))  # the teal side faces
    for lobe in lobes:
        out.append(_poly(lobe, C["black"]))
    out.append(_poly([(930, 268), (1012, 248), (1010, 290), (928, 300)], C["black_hi"]))
    out.append(_rect(918, 350, 986, 430, C["black_lo"], 8))
    return "".join(out)


def clip() -> str:
    bar = f'<rect x="-37" y="-11" width="74" height="22" rx="5" fill="{C["w_top"]}" stroke="{C["edge"]}" stroke-width="2"/>'
    return f'<g transform="translate(945 487)"><g transform="rotate(45)">{bar}</g><g transform="rotate(-45)">{bar}</g></g>'


def head_back() -> str:
    return (_rect(470, 330, 910, 716, C["w_back"], 12)
            + _plate([(470, 500), (380, 562), (398, 700), (448, 762)], C["w_back"])
            + _plate([(905, 520), (1000, 600), (1030, 782), (962, 742)], C["w_shade"]))


def head_front() -> str:
    e = C["edge"]
    out = [
        _plate([(476, 452), (362, 486), (366, 566), (428, 656), (476, 566)], C["teal"]),
        _plate([(476, 540), (400, 560), (322, 612), (398, 640), (470, 600)], C["w_side"], e),
        _plate([(900, 340), (980, 420), (1046, 560), (1040, 772), (992, 722), (930, 560)], C["w_side"], e),
        _poly([(980, 420), (1046, 560), (1040, 772), (1010, 600)], C["w_shade"]),
        _rect(482, 335, 902, 715, C["w"], 16),
        _plate([(470, 396), (390, 430), (312, 560), (402, 548), (476, 470)], C["w"], e),
        _plate([(944, 600), (1004, 600), (998, 742), (970, 742)], C["teal_lo"]),
    ]
    return "".join(out)


def head_top() -> str:
    """Hair in front of the face: side flares, the cap, bangs and the teal band."""
    e = C["edge"]
    face_clip_shadow = "url(#gface)"
    shadow = lambda pts: f'<path d="{poly_d([(x + 4, y + 9) for x, y in pts])}" fill="#cdb8aa" opacity=".55" clip-path="{face_clip_shadow}"/>'
    strands = [
        [(640, 335), (760, 335), (765, 611), (645, 557)],
        [(478, 335), (650, 335), (564, 457), (473, 589)],
        [(745, 335), (892, 335), (895, 576), (745, 495)],
        [(598, 335), (700, 335), (654, 598), (566, 455)],
    ]
    out = [
        _plate([(486, 333), (442, 330), (318, 452), (372, 522), (480, 470)], C["w_top"], e),
        _poly([(490, 294), (890, 294), (912, 336), (468, 336)], C["w_top"]),
        _plate([(484, 470), (408, 556), (444, 700), (470, 772), (486, 690)], C["w_side"], e),
        "".join(shadow(s) for s in strands),
        _plate([(468, 330), (912, 330), (912, 372), (468, 372)], C["w"], e),
    ]
    tones = (C["w"], C["w_top"], C["w_side"], C["w_top"])
    for s, tone in zip(strands, tones):
        out.append(_plate(s, tone, e))
    out.append(_plate([(482, 560), (430, 600), (452, 740), (480, 700)], C["w_top"], e))
    out.append(_plate([(778, 333), (862, 333), (1020, 560), (1016, 618), (940, 606)], C["teal"]))
    out.append(_poly([(778, 333), (862, 333), (1020, 560), (990, 540)], C["teal_hi"]))
    return "".join(out)


def witch_hat(T: dict) -> str:
    """A small witch hat for Halloween, tipped to one side, in Grace's own black."""
    brim_c, brim_rx, brim_ry = (606, 318), 236, 46
    brim = [(brim_c[0] + brim_rx * math.cos(a), brim_c[1] + brim_ry * math.sin(a))
            for a in [2 * math.pi * i / 12 for i in range(12)]]
    brim_top = [p for p in brim if p[1] <= brim_c[1] + 2] + [(brim_c[0] - brim_rx, brim_c[1])]
    cone_left = [(500, 300), (540, 196), (562, 124), (540, 58), (606, 104), (606, 300)]
    cone_right = [(606, 300), (606, 104), (540, 58), (620, 112), (660, 196), (712, 298)]
    band = [(512, 264), (700, 262), (712, 298), (500, 300)]
    band_hi = [(512, 264), (700, 262), (703, 272), (509, 274)]
    star = _pivot(540, 58, "charm",
                  f'<line x1="540" y1="58" x2="540" y2="96" stroke="{T["gold"]}" stroke-width="4"/>'
                  + _star(540, 108, 16, T["gold"]))
    return (_poly(brim, C["black"]) + _poly(brim_top, C["black_hi"])
            + _poly(cone_left, C["black_hi"]) + _poly(cone_right, C["black"])
            + _poly(band, T["pumpkin"]) + _poly(band_hi, T["pumpkin_light"])
            + _cube(606, 281, 30, 0, C["glow_hi"], C["glow"], C["glow_lo"])
            + star)


def _fluff_d(points) -> str:
    """A closed outline through `points` (clockwise on screen) whose every stretch bulges
    outwards in a small arc, like the edge of a woolly pompom."""
    out = [f"M{f(points[0][0])} {f(points[0][1])}"]
    for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]):
        r = math.hypot(x1 - x0, y1 - y0) * 0.62
        out.append(f"A{f(r)} {f(r)} 0 0 1 {f(x1)} {f(y1)}")
    return "".join(out) + "Z"


def _circle_pts(cx, cy, r, n):
    return [(cx + r * math.cos(2 * math.pi * k / n - math.pi / 2), cy + r * math.sin(2 * math.pi * k / n - math.pi / 2))
            for k in range(n)]


def beanie(T: dict) -> str:
    """A knitted hat in mustard with a teal zigzag, a ribbed brim and a pompom. Her top strand
    of hair pokes out behind it."""
    wool, deep, light = T["mustard"], T["mustard_deep"], mix(T["mustard"], "#ffffff", 0.28)
    dome = [(478, 330), (476, 262), (506, 196), (566, 152), (640, 138), (716, 150), (778, 192), (812, 256), (818, 330)]
    shade = [(700, 146), (760, 176), (806, 240), (818, 330), (742, 330), (748, 256), (732, 192)]
    zig = [(482 + 330 * i / 12, 252 + (13 if i % 2 else -13) - 16 * math.sin(math.pi * i / 12)) for i in range(13)]
    stitches = "".join(f"M{f(520 + 44 * i)} {f(208 - 26 * math.sin(math.pi * (i + 1) / 8))}l12 16l12 -16" for i in range(6))
    ribs = "".join(f"M{f(492 + 26 * i)} 294v52" for i in range(13))
    pom = _fluff_d(_circle_pts(640, 118, 50, 11))
    pom_shade = _fluff_d(_circle_pts(650, 130, 34, 9))
    return (_pivot(640, 150, "charm", f'<path d="{pom}" fill="{T["snow"]}"/><path d="{pom_shade}" fill="{T["snow_mid"]}"/>')
            + f'<path d="{smooth_d(dome, tension=0.8)}" fill="{wool}"/>'
            + f'<path d="{smooth_d(shade, tension=0.8)}" fill="{deep}" fill-opacity=".55"/>'
            + f'<path d="{stitches}" stroke="{deep}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
            + f'<path d="{poly_d(zig, close=False)}" stroke="{C["teal"]}" stroke-width="15" stroke-linejoin="round" stroke-linecap="round"/>'
            + _rect(464, 288, 830, 352, wool, 26)
            + f'<path d="{ribs}" stroke="{deep}" stroke-width="7" stroke-linecap="round"/>'
            + _rect(480, 293, 814, 301, light, 4))


SKATE_SOLE = 976    # where the blades touch the ice, in master pixels


def skates() -> str:
    """Silver blades under both boots."""
    out = []
    for x0, x1 in ((542, 659), (724, 841)):
        out.append(f'<path d="M{x0 + 22} 950v16M{x1 - 26} 950v16" stroke="{C["silver"]}" stroke-width="12"/>'
                   f'<path d="M{x0 - 6} 962Q{x0 - 16} 976 {x0 + 4} 976H{x1 + 8}Q{x1 + 24} 974 {x1 + 22} 956Q{x1 + 14} 964 {x1 + 4} 964Z" fill="{C["silver_hi"]}"/>')
    return f'<g class="skates">{"".join(out)}</g>'


# Both arms out to the sides for balance; the picture she is in may give them more to do.
SKATE_CSS = """
.arm-r{transform:rotate(-96deg);animation:gbalr 1.7s ease-in-out infinite alternate}
.arm-l{transform:rotate(92deg);animation:gball 1.7s ease-in-out infinite alternate}
@keyframes gbalr{from{transform:rotate(-88deg)}to{transform:rotate(-108deg)}}
@keyframes gball{from{transform:rotate(104deg)}to{transform:rotate(84deg)}}
"""


def _star(cx, cy, r, fill):
    points = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        points.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return _poly(points, fill)


# ----- assembly -------------------------------------------------------------------------


GRACE_CSS = """
.g-bob{animation:gbob 2.6s ease-in-out infinite}
@keyframes gbob{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}
.g-hop{animation:ghop 10s ease-in-out infinite}
@keyframes ghop{0%,54%,68%,100%{transform:translateY(0)}58%{transform:translateY(-70px)}61%{transform:translateY(-78px)}64.5%{transform:translateY(0)}66%{transform:translateY(-12px)}}
.g-shadow{animation:gshadow 10s ease-in-out infinite}
@keyframes gshadow{0%,54%,68%,100%{transform:scale(1);opacity:1}60%{transform:scale(.72);opacity:.55}64.5%{transform:scale(1.04);opacity:1}}
.blink{animation:gblink 4.6s infinite}
@keyframes gblink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.08)}}
.look{animation:glook 10s ease-in-out infinite}
@keyframes glook{0%,84%,100%{transform:translateX(0)}87%,96%{transform:translateX(12px)}}
.eyes-happy{opacity:0;animation:ghappy 10s infinite}
.eyes-open{animation:gopen 10s infinite}
@keyframes ghappy{0%,62%,82%,100%{opacity:0}63%,81%{opacity:1}}
@keyframes gopen{0%,62%,82%,100%{opacity:1}63%,81%{opacity:0}}
.cheek{animation:gcheek 10s ease-in-out infinite}
@keyframes gcheek{0%,62%,82%,100%{transform:scale(1)}66%,78%{transform:scale(1.35)}}
.wave{animation:gwave 10s ease-in-out infinite}
@keyframes gwave{0%,8%,36%,100%{transform:rotate(0deg)}13%{transform:rotate(-142deg)}17%{transform:rotate(-112deg)}21%{transform:rotate(-146deg)}25%{transform:rotate(-114deg)}29%{transform:rotate(-140deg)}33%{transform:rotate(-40deg)}}
.arm-show{animation:garm 10s infinite}
@keyframes garm{0%,8%,36%,100%{opacity:0}9%,35%{opacity:1}}
.ahoge{animation:gahoge 10s ease-in-out infinite}
@keyframes gahoge{0%,38%,52%,100%{transform:rotate(0deg)}41%{transform:rotate(-16deg)}44%{transform:rotate(11deg)}47%{transform:rotate(-6deg)}50%{transform:rotate(3deg)}}
.hat{animation:ghat 10s ease-in-out infinite}
@keyframes ghat{0%,100%{transform:rotate(0deg)}20%{transform:rotate(-3deg)}58%{transform:rotate(-7deg)}64.5%{transform:rotate(5deg)}70%{transform:rotate(-2deg)}}
.charm{animation:gcharm 3.2s ease-in-out infinite}
@keyframes gcharm{0%,100%{transform:rotate(-14deg)}50%{transform:rotate(14deg)}}
.tail{animation:gtail 1.9s ease-in-out infinite}
@keyframes gtail{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(5deg)}}
.cube{animation:gcube 3.4s ease-in-out infinite}
.cube1{animation-delay:-1.1s;animation-duration:3s}.cube2{animation-delay:-2s;animation-duration:3.8s}
@keyframes gcube{0%,100%{transform:translateY(0) rotate(0deg)}50%{transform:translateY(-22px) rotate(9deg)}}
.burst{animation:gburst 10s ease-in-out infinite}
@keyframes gburst{0%,56%,80%,100%{transform:translate(0,0)}62%{transform:translate(46px,-70px)}70%{transform:translate(30px,-40px)}}
"""


HATS = {"witch": witch_hat, "beanie": beanie}
ARMS = ("wave", "skate")


def grace(doc: Doc, T: dict, hat: str | bool | None = "witch", arm: str | None = "wave", cubes: bool = True,
          skates: bool = False) -> str:
    """Grace in master-render pixels, animated. Place her with a transform.

    hat: "witch", "beanie" or None (True and False mean "witch" and None).
    arm: "wave" (waves every 10 s), "skate" (both arms out to the sides) or None.
    skates: blades under her boots; she then stands on y = SKATE_SOLE."""
    hat = {True: "witch", False: None}.get(hat, hat) if isinstance(hat, bool) else hat
    if hat is not None and hat not in HATS:
        raise ValueError(f"Grace has no {hat!r} hat; she has {', '.join(HATS)} or none")
    if arm is not None and arm not in ARMS:
        raise ValueError(f"Grace's arm can't {arm!r}; it can {', '.join(ARMS)} or stay down")
    doc.once("grace", GRACE_CSS)
    doc.define('<clipPath id="gface"><rect x="482" y="335" width="420" height="380" rx="16"/></clipPath>')
    sole = SKATE_SOLE + 4 if skates else 958
    shadow = _pivot(690, sole, "g-shadow", f'<ellipse cx="690" cy="{sole}" rx="250" ry="26" fill="#000" opacity=".28"/>')
    body_group = (
        _pivot(*TAIL_BASE, "tail", tail(doc)) + scarf_tail() + (_skates() if skates else "") + legs() + body() + scarf()
    )
    head = (head_back() + _pivot(*AHOGE_BASE, "ahoge", ahoge()) + bow() + head_front()
            + cheeks() + eyes() + head_top() + clip())
    if hat:
        head += _pivot(606, 318, "hat", HATS[hat](T))
    hand = ""
    if arm == "wave":
        hand = f'<g class="arm-show">{_pivot(*SHOULDER_R, "wave", arm_())}</g>'
    elif arm == "skate":
        doc.once("skate", SKATE_CSS)
        mirrored = f'<g transform="translate({2 * 691} 0) scale(-1 1)">{arm_()}</g>'
        hand = _pivot(*SHOULDER_L, "arm-l", mirrored) + _pivot(*SHOULDER_R, "arm-r", arm_())
    floating = f'<g class="burst">{_cubes(doc)}</g>' if cubes else ""
    return (shadow + '<g class="g-hop"><g class="g-bob">'
            + body_group + head + hand + floating + "</g></g>")


arm_ = arm
_skates = skates
_cubes = cubes
