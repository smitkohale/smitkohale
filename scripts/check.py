"""Checks the generated pages and artwork. Run it after scripts/build.py:

    python scripts/check.py

Prints "No problems found." or lists each problem and exits with status 1.
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROFILE = "https://github.com/smitkohale"
AERO_PAGE = "https://github.com/smitkohale/smitkohale/blob/main/aero.md"

# page file -> (its theme folder, where Grace's button must lead, whether it shows the visit counter)
EXPECTED = {
    "README.md": ("halloween", AERO_PAGE, True),
    "aero.md": ("aero", PROFILE, False),
}


def check_page(name: str, theme: str, switch: str, counter: bool) -> list[str]:
    path = ROOT / name
    if not path.exists():
        return [f"{name} is missing: run python scripts/build.py"]
    text = path.read_text(encoding="utf-8")
    problems = []
    for ref in re.findall(r'(?:src|srcset)="(assets/[^"]+)"', text):
        if not (ROOT / ref).is_file():
            problems.append(f"{name}: {ref} does not exist")
        if not ref.startswith(f"assets/art/{theme}/"):
            problems.append(f"{name}: {ref} is outside assets/art/{theme}/")
    links = re.findall(r'<a href="([^"]*)">\s*<img src="[^"]*theme-button\.svg"', text)
    if len(links) != 1:
        problems.append(f"{name}: expected one link around theme-button.svg, found {len(links)}")
    elif links[0] != switch:
        problems.append(f"{name}: Grace's button leads to {links[0]!r}, expected {switch!r}")
    if ("komarev.com" in text) != counter:
        problems.append(f"{name}: the visit counter should {'be there' if counter else 'not be there'}")
    return problems


def filters_in_animation(svg: str) -> list[str]:
    """Ids of the filters in an animated SVG. A browser redraws an animated SVG image on every
    frame, filters and all, and blurs and noise make each frame many times slower to draw."""
    if "@keyframes" not in svg:
        return []
    return re.findall(r'<filter\b[^>]*\bid="([^"]+)"', svg)


def outside_references(svg: str) -> list[str]:
    """What an SVG refers to outside itself. GitHub shows it as an image, which can't load other
    files; ids in the same file and PNGs written into the file are fine."""
    refs = re.findall(r'\b(?:href|src)="([^"]*)"', svg) + re.findall(r"url\(\s*['\"]?([^'\")]*)", svg)
    return [r for r in refs if not r.startswith(("#", "data:image/png;base64,"))]


def check_svgs() -> list[str]:
    svgs = sorted((ROOT / "assets" / "art").rglob("*.svg"))
    if not svgs:
        return ["no artwork under assets/art"]
    problems = []
    for p in svgs:
        rel = p.relative_to(ROOT).as_posix()
        s = p.read_text(encoding="utf-8")
        try:
            ET.fromstring(s)
        except ET.ParseError as e:
            problems.append(f"{rel}: not valid XML ({e})")
            continue
        if "<title" not in s:
            problems.append(f"{rel}: no <title>")
        if "@keyframes" in s and "prefers-reduced-motion" not in s:
            problems.append(f"{rel}: animated but ignores prefers-reduced-motion")
        outside = outside_references(s)
        if outside:
            problems.append(f"{rel}: refers to something outside the file {outside[:2]}")
    return problems


def main() -> int:
    problems = check_svgs()
    for name, (theme, switch, counter) in EXPECTED.items():
        problems += check_page(name, theme, switch, counter)
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print("  -", p)
        return 1
    print("No problems found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
