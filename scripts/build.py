"""Draws the profile artwork and writes the profile pages.

    python scripts/build.py                  # every theme, every file, every page
    python scripts/build.py --theme aero     # one theme
    python scripts/build.py --only card      # just the files whose name contains "card"

Art goes to assets/art/<theme>/, which holds only drawn art: a build without --only deletes the
files there that it no longer draws. Each theme with artwork also gets its page, written from the
template scripts/page-template.md: README.md (Halloween, the profile itself) and aero.md (Frutiger Aero).
Grace's button on each page leads to the other one. Check the result with scripts/check.py, and test
the build itself with scripts/test_build.py.

Needs Python 3.10+ and fontTools (pip install fonttools).
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from types import SimpleNamespace  # noqa: E402

from art import aero_scenes  # noqa: E402
from art.button import theme_button  # noqa: E402
from art.hero import hero  # noqa: E402
from art.panels import contact_chip, footer, heading, project_card, toolkit, wide_card  # noqa: E402
from art.theme import THEMES  # noqa: E402
from content import ALSO_BUILT, CHIPS, HEADINGS, PROJECTS, TOOLKIT  # noqa: E402

PROFILE = "https://github.com/smitkohale"
COUNTER = ('<p align="center">\n'
           '  <img src="https://komarev.com/ghpvc/?username=smitkohale&label=profile%20visits'
           '&color=ff7a1a&style=flat-square" alt="Profile visits">\n'
           '</p>\n')
HERO_ALT = ("Smit Kohale: Data Analyst, Data Engineer, Applied ML. "
            "I turn messy, real-world data into systems that catch what people miss.")

# One page per theme. Only the profile page carries the visit counter, so views of the
# Aero page don't inflate it.
PAGES = {
    "halloween": {
        "file": "README.md",
        "switch": "https://github.com/smitkohale/smitkohale/blob/main/aero.md",
        "counter": True,
        "hero_alt": HERO_ALT,
        "button_alt": "Grace, a small robot in a witch hat, waving next to a speech bubble: "
                      "click me to change the theme",
        "footer_alt": "Thanks for stopping by! A row of glowing jack-o'-lanterns on a hill under the stars.",
    },
    "aero": {
        "file": "aero.md",
        "switch": PROFILE,
        "counter": False,
        "hero_alt": HERO_ALT,
        "button_alt": "Grace, a small robot, waving next to a glossy blue button: click me to change the theme",
        "footer_alt": "Thanks for stopping by! Bubbles and fish in a sunlit lagoon.",
    },
}


# Each theme draws the same set of files with the same functions, from its own module.
DRAWERS = {
    "halloween": SimpleNamespace(hero=hero, theme_button=theme_button, toolkit=toolkit, footer=footer, wide_card=wide_card,
                                 project_card=project_card, heading=heading, contact_chip=contact_chip),
    "aero": aero_scenes,
}


def artwork(name: str) -> dict:
    """File name -> function that draws it, for one theme (empty while a theme has no artwork)."""
    m = DRAWERS.get(name)
    if m is None:
        return {}
    T = THEMES[name]
    files = {
        "hero.svg": lambda: m.hero(T),
        "theme-button.svg": lambda: m.theme_button(T),
        "toolkit.svg": lambda: m.toolkit(T, TOOLKIT),
        "footer.svg": lambda: m.footer(T),
        f"card-{ALSO_BUILT['slug']}.svg": lambda: m.wide_card(T, ALSO_BUILT),
    }
    for p in PROJECTS:
        files[f"card-{p['slug']}.svg"] = lambda p=p: m.project_card(T, p)
    for key, (title, motif) in HEADINGS.items():
        for mode in ("dark", "light"):
            files[f"h-{key}-{mode}.svg"] = lambda title=title, motif=motif, mode=mode: m.heading(T, title, mode, motif)
    for key, (label, icon_name) in CHIPS.items():
        files[f"chip-{key}.svg"] = lambda label=label, icon_name=icon_name: m.contact_chip(T, label, icon_name)
    return files


PLACEHOLDER = re.compile(r"\$\{(\w+)\}")


def render_page(template: str, values: dict) -> str:
    """Fills the template's ${name} placeholders. Any other "$" stays as written, so the
    template can say "$5" without escaping it."""
    def fill(m: re.Match) -> str:
        if m.group(1) not in values:
            raise ValueError(f"scripts/page-template.md: nothing to put in ${{{m.group(1)}}}")
        return values[m.group(1)]
    return PLACEHOLDER.sub(fill, template)


def stale(folder: Path, keep) -> list[Path]:
    """Art in `folder` that the build no longer draws (say, the card of a project removed from content.py)."""
    return sorted(p for p in folder.glob("*.svg") if p.name not in keep)


def write_page(name: str) -> Path:
    page = PAGES[name]
    text = render_page((HERE / "page-template.md").read_text(encoding="utf-8"), {
        "art": f"assets/art/{name}", "switch": page["switch"], "counter": COUNTER if page["counter"] else "",
        "hero_alt": page["hero_alt"], "button_alt": page["button_alt"], "footer_alt": page["footer_alt"]})
    out = ROOT / page["file"]
    out.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--theme", choices=sorted(THEMES), help="build one theme (default: all of them)")
    parser.add_argument("--only", help="only draw files whose name contains this")
    args = parser.parse_args()

    total = 0
    for name in [args.theme] if args.theme else sorted(THEMES):
        files = artwork(name)
        if not files:
            continue
        out = ROOT / "assets" / "art" / name
        out.mkdir(parents=True, exist_ok=True)
        for fname, draw in files.items():
            if args.only and args.only not in fname:
                continue
            start = time.time()
            svg = draw()
            (out / fname).write_text(svg, encoding="utf-8", newline="\n")
            size = len(svg.encode())
            total += size
            print(f"{name + '/' + fname:44s} {size / 1024:7.1f} KB  {time.time() - start:5.2f}s")
        if not args.only:
            for old in stale(out, files):
                old.unlink()
                print(f"{name + '/' + old.name:44s} removed: no longer drawn")
        print(f"{'page':44s} {write_page(name).name}")
    print(f"{'total':44s} {total / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
