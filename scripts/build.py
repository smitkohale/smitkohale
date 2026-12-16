"""Draws the profile artwork into assets/art/.

    python scripts/build.py                  # every file, Halloween theme
    python scripts/build.py --only card      # just the files whose name contains "card"

Needs Python 3.10+ and fontTools (pip install fonttools).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from art.button import theme_button  # noqa: E402
from art.hero import hero  # noqa: E402
from art.panels import contact_chip, footer, heading, project_card, toolkit, wide_card  # noqa: E402
from art.theme import THEMES  # noqa: E402
from content import ALSO_BUILT, CHIPS, HEADINGS, PROJECTS, TOOLKIT  # noqa: E402


def artwork(T: dict) -> dict:
    """File name -> function that draws it."""
    files = {
        "hero.svg": lambda: hero(T),
        "theme-button.svg": lambda: theme_button(T),
        "toolkit.svg": lambda: toolkit(T, TOOLKIT),
        "footer.svg": lambda: footer(T),
        f"card-{ALSO_BUILT['slug']}.svg": lambda: wide_card(T, ALSO_BUILT),
    }
    for p in PROJECTS:
        files[f"card-{p['slug']}.svg"] = lambda p=p: project_card(T, p)
    for key, (title, motif) in HEADINGS.items():
        for mode in ("dark", "light"):
            files[f"h-{key}-{mode}.svg"] = lambda title=title, motif=motif, mode=mode: heading(T, title, mode, motif)
    for key, (label, icon_name) in CHIPS.items():
        files[f"chip-{key}.svg"] = lambda label=label, icon_name=icon_name: contact_chip(T, label, icon_name)
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--theme", default="halloween", choices=sorted(THEMES))
    parser.add_argument("--only", help="only build files whose name contains this")
    args = parser.parse_args()

    out = ROOT / "assets" / "art"
    out.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, draw in artwork(THEMES[args.theme]).items():
        if args.only and args.only not in name:
            continue
        start = time.time()
        svg = draw()
        (out / name).write_text(svg, encoding="utf-8", newline="\n")
        size = len(svg.encode())
        total += size
        print(f"{name:34s} {size / 1024:7.1f} KB  {time.time() - start:5.2f}s")
    print(f"{'total':34s} {total / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
