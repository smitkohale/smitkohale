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
