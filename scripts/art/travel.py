"""Moving along a line: the CSS transforms that take someone down a run or up a hill."""
from __future__ import annotations

import math

from .svg import f


def evenly(points, n: int) -> list[tuple[float, float]]:
    """n + 1 points the same distance apart along a line."""
    steps = [math.dist(a, b) for a, b in zip(points, points[1:])]
    whole, out, i, done = sum(steps), [points[0]], 0, 0.0
    for k in range(1, n):
        want = whole * k / n
        while done + steps[i] < want:
            done += steps[i]
            i += 1
        t = (want - done) / steps[i]
        (ax, ay), (bx, by) = points[i], points[i + 1]
        out.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    return out + [points[-1]]


def leaning(points, n: int, size: float) -> list[str]:
    """A transform for each step of the way down, for someone who faces us: leaning into the turns."""
    way = evenly(points, n)
    out = []
    for k, (x, y) in enumerate(way):
        (ax, ay), (bx, by) = way[max(0, k - 1)], way[min(n, k + 1)]
        lean = 13 * (bx - ax) / max(1e-6, math.hypot(bx - ax, by - ay))
        out.append(f"transform:translate({f(x, 1)}px,{f(y, 1)}px) rotate({f(lean, 1)}deg) scale({f(size, 4)})")
    return out


def facing(points, n: int, start: float, end: float, turn: float = 0.16) -> list[tuple[float, str]]:
    """(seconds, transform) for each step of the way, for someone seen from the side who faces
    where it goes. Turning round is a flip that takes `turn` seconds, however long a step is."""
    way, step = evenly(points, n), (end - start) / n
    faces, face = [], 1
    for k in range(n + 1):
        ahead = way[min(n, k + 1)][0] - way[max(0, k - 1)][0]
        if abs(ahead) > 1.5:
            face = 1 if ahead > 0 else -1
        faces.append(face)

    def at(k: int, part: float, face: int) -> tuple[float, str]:
        (ax, ay), (bx, by) = way[k], way[min(n, k + 1)]
        return start + step * (k + part), f"transform:translate({f(ax + (bx - ax) * part, 1)}px,{f(ay + (by - ay) * part, 1)}px) scale({face},1)"

    out = []
    for k in range(n + 1):
        out.append(at(k, 0, faces[k]))
        if k < n and faces[k + 1] != faces[k]:
            half = min(0.4, turn / 2 / step)
            out += [at(k, 0.5 - half, faces[k]), at(k, 0.5 + half, faces[k + 1])]
    return out
