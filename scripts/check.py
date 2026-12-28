"""Checks README.md and the artwork it shows. Run it after scripts/build.py:

    python scripts/check.py

Prints "No problems found." or lists each problem and exits with status 1.
"""
from __future__ import annotations

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def check_page(text: str, drawn: set[str]) -> list[str]:
    """What is wrong with a page that should show each of the files in `drawn`, and nothing else
    from assets/."""
    shown = set(re.findall(r'(?:src|srcset)="(assets/[^"]+)"', text))
    problems = [f"{ref} does not exist" for ref in sorted(shown - drawn)]
    problems += [f"{ref} is not on the page" for ref in sorted(drawn - shown)]
    problems += [f"a picture has no description: {tag[:90]}" for tag in re.findall(r"<img\b[^>]*>", text) if not re.search(r'\balt="[^"]+"', tag)]
    for media in re.findall(r'<source\b[^>]*\bmedia="([^"]*)"', text):
        if "width" in media and "prefers-color-scheme" in media:
            problems.append(f"a source mixes width and colour scheme: {media}. GitHub rewrites the ones that mention a colour "
                            "scheme for visitors who have picked a theme, and the width gets lost")
    return problems


def filters_in_animation(svg: str) -> list[str]:
    """Ids of the filters in an animated SVG. A browser redraws an animated SVG image on every
    frame, filters and all, and blurs and noise make each frame many times slower to draw."""
    if "@keyframes" not in svg:
        return []
    return re.findall(r'<filter\b[^>]*\bid="([^"]+)"', svg)


def shapes_in_each_frame(svg: str) -> int:
    """How many shapes a browser has to draw. In a picture that moves it does that for every frame."""
    return len(re.findall(r"<(?:path|use|rect|circle|ellipse)\b", re.sub(r"<defs>.*?</defs>", "", svg, flags=re.S)))


def outside_references(svg: str) -> list[str]:
    """What an SVG refers to outside itself. GitHub shows it as an image, which can't load other
    files; ids in the same file and bitmaps written into the file are fine."""
    refs = re.findall(r'\b(?:href|src)="([^"]*)"', svg) + re.findall(r"url\(\s*['\"]?([^'\")]*)", svg)
    return [r for r in refs if not r.startswith(("#", "data:image/png;base64,", "data:image/webp;base64,"))]


def check_svg(svg: str) -> list[str]:
    try:
        ET.fromstring(svg)
    except ET.ParseError as e:
        return [f"not valid XML ({e})"]
    problems = []
    if "<title" not in svg:
        problems.append("no <title>")
    if "@keyframes" in svg and "prefers-reduced-motion" not in svg:
        problems.append("animated but ignores prefers-reduced-motion")
    if filters_in_animation(svg):
        problems.append("animated with a filter, which is slow to draw")
    if "@keyframes" in svg and shapes_in_each_frame(svg) > 250:
        problems.append(f"{shapes_in_each_frame(svg)} shapes to draw for every frame, which makes the page stutter; scripts/build.py prerenders still art")
    outside = outside_references(svg)
    if outside:
        problems.append(f"refers to something outside the file {outside[:2]}")
    return problems


def main() -> int:
    art = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in sorted((ROOT / "assets" / "art").rglob("*.svg"))}
    readme = ROOT / "README.md"
    if not art or not readme.exists():
        print("No README.md or no artwork: run python scripts/build.py")
        return 1
    problems = [f"{name}: {problem}" for name, svg in art.items() for problem in check_svg(svg)]
    problems += [f"README.md: {problem}" for problem in check_page(readme.read_text(encoding="utf-8"), set(art))]
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print("  -", p)
        return 1
    print("No problems found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
