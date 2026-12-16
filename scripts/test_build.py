"""Tests for the profile build. Run them from anywhere (only fontTools is needed):

    python scripts/test_build.py
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build  # noqa: E402
from content import ALSO_BUILT, PROJECTS  # noqa: E402

failures: list[str] = []
passed = 0


def check(name: str, ok: bool) -> None:
    global passed
    if ok:
        passed += 1
    else:
        failures.append(name)


def refuses(draw, T: dict, card: dict, **changes) -> bool:
    """True when drawing the card with these changes stops with a ValueError."""
    try:
        draw(T, dict(card, **changes))
    except ValueError:
        return True
    return False


LONG_TITLE = "A project title far too long to fit on the card, however wide that card may be"
LONG_LINE = "A tagline line that runs on and on, well past the right edge of any card that could ever hold it"
# how many tagline lines each card has room for
MAX_LINES = {("halloween", "project_card"): 3, ("halloween", "wide_card"): 2,
             ("aero", "project_card"): 2, ("aero", "wide_card"): 2}


def test_cards_refuse_text_that_does_not_fit() -> None:
    for theme, drawers in build.DRAWERS.items():
        T = build.THEMES[theme]
        for card, base in (("project_card", PROJECTS[0]), ("wide_card", ALSO_BUILT)):
            draw, name, n = getattr(drawers, card), f"{theme} {card}", MAX_LINES[theme, card]
            check(f"{name}: draws the real content", not refuses(draw, T, base))
            check(f"{name}: refuses a long title", refuses(draw, T, base, title=LONG_TITLE))
            check(f"{name}: refuses a tagline line that is too long", refuses(draw, T, base, tagline=[LONG_LINE]))
            check(f"{name}: takes {n} tagline lines", not refuses(draw, T, base, tagline=["A short line."] * n))
            check(f"{name}: refuses {n + 1} tagline lines", refuses(draw, T, base, tagline=["A short line."] * (n + 1)))
            check(f"{name}: refuses a row of tags that is too long", refuses(draw, T, base, tags=["PostgreSQL"] * 14))
            check(f"{name}: refuses a stat wider than its column",
                  refuses(draw, T, base, stats=[("1", "a label far too long to fit its column")] * 3))


def test_template_keeps_a_literal_dollar_sign() -> None:
    page = build.render_page("Costs $5, or $$ for two, $name. ${art}/hero.svg", {"art": "assets/art/aero"})
    check("template: a literal $ is kept and ${art} is filled",
          page == "Costs $5, or $$ for two, $name. assets/art/aero/hero.svg")
    try:
        build.render_page("${nope}", {"art": "x"})
        check("template: an unknown ${placeholder} stops the build", False)
    except ValueError as e:
        check("template: an unknown ${placeholder} stops the build", "nope" in str(e))


def test_build_finds_art_it_no_longer_draws() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ("hero.svg", "card-old.svg", "notes.txt"):
            (folder / name).write_text("x", encoding="utf-8")
        check("stale art: only undrawn .svg files are listed", build.stale(folder, {"hero.svg"}) == [folder / "card-old.svg"])


if __name__ == "__main__":
    for test in (test_cards_refuse_text_that_does_not_fit, test_template_keeps_a_literal_dollar_sign,
                 test_build_finds_art_it_no_longer_draws):
        try:
            test()
        except Exception as e:  # a test that cannot run is a failure too
            failures.append(f"{test.__name__}: {type(e).__name__}: {e}")
    for name in failures:
        print("FAIL", name)
    print(f"{passed} passed, {len(failures)} failed")
    sys.exit(1 if failures else 0)
