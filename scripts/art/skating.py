"""The word Grace skates: "hello" in one unbroken line, lying flat on the ice, and where she is
at every moment while she cuts it."""
from __future__ import annotations

import math
from dataclasses import dataclass

from .paper import curve

# One stroke, in letter units: x to the right, y up, small letters 100 tall, the l's 235.
_HELLO = [
    (-96, 34), (-62, 12), (-30, 14), (4, 58), (34, 128), (52, 196), (45, 233), (25, 222), (15, 168), (12, 92),   # up to the h's loop
    (9, 6), (17, 44), (37, 88), (62, 100), (80, 80), (83, 38), (92, 6), (114, 4),                                 # its stem and hump
    (146, 32), (174, 66), (176, 94), (155, 102), (135, 80), (133, 40), (152, 6), (182, 2),                        # e
    (216, 40), (246, 118), (262, 196), (255, 233), (236, 222), (226, 160), (224, 82), (234, 18), (256, 2),        # l
    (288, 40), (318, 118), (334, 196), (327, 233), (308, 222), (298, 160), (296, 82), (306, 18), (328, 2),        # l
    (354, 24), (372, 68), (398, 97), (430, 92), (447, 54), (434, 14), (404, 0), (376, 18), (367, 56), (384, 92),  # o, round once
    (414, 104), (448, 93), (480, 86), (514, 98),                                                                  # and away
]


@dataclass(frozen=True)
class Step:
    t: float          # 0 at the start of the word, 1 at its end
    x: float
    y: float
    drawn: float      # how much of the line is cut by now
    near: float       # 0 at the far side of the word, 1 at the near side
    heading: float    # -1 going left to 1 going right


@dataclass(frozen=True)
class Run:
    points: list[tuple[float, float]]
    length: float
    steps: list[Step]

    def path(self) -> str:
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in self.points)


def hello(x0: float, y0: float, width: float, *, flat: float = 0.32, tilt: float = 0.1, steps: int = 96) -> Run:
    """The word from x0 to x0 + width, small letters standing on y0 (screen units, y down).
    flat: how much the ice squeezes heights, seen from this low; tilt: how much narrower the
    far side of the word is than the near side."""
    raw = curve(_HELLO, per=9)
    x_lo, x_hi = min(x for x, _ in raw), max(x for x, _ in raw)
    y_hi = max(y for _, y in raw)
    k = width / (x_hi - x_lo)
    mid = x0 + width / 2

    def lay(x, y):   # onto the ice: far parts draw together towards the middle
        sx = x0 + (x - x_lo) * k
        return (mid + (sx - mid) * (1 - tilt * max(0.0, y) / y_hi), y0 - y * k * flat)

    pts = [lay(x, y) for x, y in raw]
    # stretch back to the exact width, which the tilt changed a little
    lo, hi = min(x for x, _ in pts), max(x for x, _ in pts)
    pts = [(x0 + (x - lo) * width / (hi - lo), y) for x, y in pts]

    drawn = [0.0]
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        drawn.append(drawn[-1] + math.hypot(bx - ax, by - ay))

    # She slows down in tight turns. Speed and turning are judged on the ice itself, not on the
    # flattened picture of it.
    clock = [0.0]
    for i in range(1, len(raw)):
        ax, ay = raw[i - 1]
        bx, by = raw[i]
        go = math.hypot(bx - ax, by - ay)
        turn = 0.0
        if i + 1 < len(raw):
            cx, cy = raw[i + 1]
            a = math.atan2(by - ay, bx - ax)
            b = math.atan2(cy - by, cx - bx)
            turn = abs((b - a + math.pi) % (2 * math.pi) - math.pi)
        clock.append(clock[-1] + go + 9.0 * min(turn, 1.2))
    total = clock[-1]

    y_top, y_bottom = min(y for _, y in pts), max(y for _, y in pts)
    out, i = [], 0
    for n in range(steps + 1):
        now = total * n / steps
        while i < len(clock) - 2 and clock[i + 1] < now:
            i += 1
        u = (now - clock[i]) / (clock[i + 1] - clock[i]) if clock[i + 1] > clock[i] else 0.0
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        x, y = ax + (bx - ax) * u, ay + (by - ay) * u
        far = max(0, i - 5)
        gone = math.hypot(pts[i + 1][0] - pts[far][0], pts[i + 1][1] - pts[far][1]) or 1.0
        out.append(Step(n / steps, x, y, drawn[i] + (drawn[i + 1] - drawn[i]) * u, (y - y_top) / (y_bottom - y_top),
                        (pts[i + 1][0] - pts[far][0]) / gone))
    return Run(pts, drawn[-1], out)
