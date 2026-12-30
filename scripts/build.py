"""Draws the profile artwork and writes the profile page, README.md.

    python scripts/build.py                  # every picture and the page
    python scripts/build.py --only card      # just the pictures whose name contains "card"

The pictures go to assets/art/winter/, which holds only drawn art: a build without --only deletes
the files there that it no longer draws. In each picture the parts that never move are drawn ahead
of time, so that a browser has little to do for every frame (see art/prerender.py). The page is the
template scripts/page-template.md with a picture in place of each ${name}. Check the result with
scripts/check.py, and test the build itself with scripts/test_build.py.

Needs Python 3.10+, fontTools, resvg and Pillow (pip install fonttools resvg_py pillow).
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

from art.banner import hero, hero_phone  # noqa: E402
from art.cards import BESIDE, PHONE_SHARE, SHOWN, WIDE_SHOWN, phone_card, project_card, wide_card  # noqa: E402
from art.goodnight import goodnight, goodnight_phone  # noqa: E402
from art.headings import heading  # noqa: E402
from art.prerender import prerender  # noqa: E402
from art.signs import SHOWN as SIGN_SHOWN, link_sign  # noqa: E402
from art.theme import WINTER  # noqa: E402
from art.trail_map import trail_map, trail_map_phone  # noqa: E402
from content import ALSO_BUILT, FOOTER_ALT, HEADINGS, HERO_ALT, PROJECTS, SIGNS, TOOLKIT  # noqa: E402

THEME = WINTER
ART = f"assets/art/{THEME['name']}"

# GitHub gives a profile README 846 px on a wide screen, 831 px on a 1280 px laptop, about 380 to
# 515 px on a tablet and 309 px on a phone. These screens get the phone art:
NARROW = "(max-width: 900px)"


def artwork() -> dict:
    """File name -> function that draws it."""
    T = THEME
    files = {
        "hero.svg": lambda: hero(T),
        "hero-phone.svg": lambda: hero_phone(T),
        "toolkit.svg": lambda: trail_map(T, TOOLKIT),
        "toolkit-phone.svg": lambda: trail_map_phone(T, TOOLKIT),
        "footer.svg": lambda: goodnight(T),
        "footer-phone.svg": lambda: goodnight_phone(T),
    }
    for p in PROJECTS + [ALSO_BUILT]:
        draw = wide_card if p is ALSO_BUILT else project_card
        files[f"card-{p['slug']}.svg"] = lambda p=p, draw=draw: draw(T, p)
        files[f"card-{p['slug']}-phone.svg"] = lambda p=p: phone_card(T, p)
    for key, (title, scene) in HEADINGS.items():
        for mode in ("dark", "light"):
            files[f"h-{key}-{mode}.svg"] = lambda title=title, scene=scene, mode=mode: heading(T, title, mode, scene)
    for key, (label, icon_name) in SIGNS.items():
        files[f"sign-{key}.svg"] = lambda label=label, icon_name=icon_name: link_sign(T, label, icon_name)
    return files


# ----- the page ---------------------------------------------------------------------------------


def density(name: str) -> float:
    """Pixels for each unit of a picture, in the parts of it that are drawn ahead of time: twice as
    many as a desktop page shows it with, and three times as many as a phone does."""
    if name.endswith("-phone.svg"):
        return 960 / 640
    return 2.0 if name.startswith(("h-", "sign-")) else 1692 / 1280


def finished(name: str) -> str:
    """A picture as it goes into the repository."""
    return prerender(artwork()[name](), density(name))


def _img(name: str, alt: str, size: str) -> str:
    return f'<img src="{ART}/{name}.svg" {size} alt="{escape(alt)}">'


def _with_phone(name: str, alt: str, size: str, narrow: str = "") -> str:
    """A picture with its phone version for narrow screens, there in the size `narrow` if that is
    another one. That source must not mention a colour scheme too: GitHub rewrites those sources
    for visitors who have picked a theme."""
    size_there = f" {narrow}" if narrow else ""
    return f'<picture><source media="{NARROW}" srcset="{ART}/{name}-phone.svg"{size_there}>{_img(name, alt, size)}</picture>'


def _heading(key: str) -> str:
    """A real heading whose words are a picture, one for dark pages and one for light ones."""
    sources = "".join(f'  <source media="(prefers-color-scheme: {mode})" srcset="{ART}/h-{key}-{mode}.svg">\n' for mode in ("dark", "light"))
    shown = _img(f"h-{key}-light", HEADINGS[key][0], 'width="100%"')
    return f"<h3><picture>\n{sources}  {shown}\n</picture></h3>"


def pictures() -> dict[str, str]:
    """What stands in the template for each ${name}: the HTML that shows that picture."""
    full = 'width="100%"'
    tools = " ".join(f"{group}: {', '.join(names)}." for group, names in TOOLKIT)
    out = {
        "hero": _with_phone("hero", HERO_ALT, full),
        "toolkit": _with_phone("toolkit", f"A ski-trail map of the tools I use. {tools}", full),
        "footer": _with_phone("footer", FOOTER_ALT, full),
    }
    out |= {f"h-{key}": _heading(key) for key in HEADINGS}
    out |= {f"sign-{key}": _img(f"sign-{key}", label, f'height="{SIGN_SHOWN}"') for key, (label, _) in SIGNS.items()}
    for p in PROJECTS + [ALSO_BUILT]:
        # The wide card always has a row to itself, so it needs no room at its sides.
        size = f'width="{WIDE_SHOWN}"' if p is ALSO_BUILT else f'width="{SHOWN}" hspace="{BESIDE}"'
        out[f"card-{p['slug']}"] = _with_phone(f"card-{p['slug']}", p["alt"], size, f'width="{PHONE_SHARE}%"')
    return out


PLACEHOLDER = re.compile(r"\$\{([\w-]+)\}")


def render_page(template: str, values: dict) -> str:
    """Fills the template's ${name} placeholders. Any other "$" stays as written, so the
    template can say "$5" without escaping it."""
    def fill(m: re.Match) -> str:
        if m.group(1) not in values:
            raise ValueError(f"scripts/page-template.md: nothing to put in ${{{m.group(1)}}}")
        return values[m.group(1)]
    return PLACEHOLDER.sub(fill, template)


def page() -> str:
    return render_page((HERE / "page-template.md").read_text(encoding="utf-8"), pictures()).rstrip() + "\n"


def stale(folder: Path, keep) -> list[Path]:
    """Art in `folder` that the build no longer draws (say, the card of a project removed from content.py)."""
    return sorted(p for p in folder.glob("*.svg") if p.name not in keep)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", help="only draw pictures whose name contains this")
    args = parser.parse_args()

    out, files, total, start = ROOT / ART, artwork(), 0, time.time()
    out.mkdir(parents=True, exist_ok=True)
    wanted = [name for name in files if not args.only or args.only in name]
    with ProcessPoolExecutor(min(4, len(wanted) or 1)) as pool:
        for name, svg in zip(wanted, pool.map(finished, wanted)):
            (out / name).write_text(svg, encoding="utf-8", newline="\n")
            total += len(svg.encode())
            print(f"{name:44s} {len(svg.encode()) / 1024:7.1f} KB")
    if not args.only:
        for old in stale(out, files):
            old.unlink()
            print(f"{old.name:44s} removed: no longer drawn")
    (ROOT / "README.md").write_text(page(), encoding="utf-8", newline="\n")
    print(f"{'total':44s} {total / 1024:7.1f} KB and README.md, in {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
