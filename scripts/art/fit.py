"""Card text must fit its card. These checks stop the build with a clear message, instead of
letting a long title, tagline or row of tags run into its neighbours or off the card."""
from __future__ import annotations


def fit(card: str, what: str, need: float, room: float) -> None:
    """Stops the build when `what` on `card` needs more width than `room`."""
    if need > room:
        raise ValueError(f"{card}: {what} is {need:.0f} wide, but only {room:.0f} fits")


def fit_lines(card: str, lines, room: int) -> None:
    """Stops the build when the tagline has more lines than the card has room for."""
    if len(lines) > room:
        raise ValueError(f"{card}: the tagline has {len(lines)} lines, but only {room} fit")


def wrap(face, text: str, size: float, room: float) -> list[str]:
    """The text broken into as few lines as fit in `room`, and those as even as they can be."""
    words = text.split()

    def fill(room: float) -> list[str]:
        lines = words[:1]
        for word in words[1:]:
            longer = f"{lines[-1]} {word}"
            if face.width(longer, size) > room:
                lines.append(word)
            else:
                lines[-1] = longer
        return lines

    lines = fill(room)
    while True:         # narrower and narrower, as long as that doesn't take another line
        widest = max(face.width(line, size) for line in lines)
        tighter = fill(widest - 0.01)
        if len(tighter) > len(lines) or max(face.width(line, size) for line in tighter) >= widest:
            return lines
        lines = tighter
