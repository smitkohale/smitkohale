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
        return ["README.md is missing"] if name == "README.md" else []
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
        outside = [u for u in re.findall(r'(?:href|src)="([^"]*)"', s) if not u.startswith("#")]
        if outside or re.search(r"url\((?!#)", s):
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
