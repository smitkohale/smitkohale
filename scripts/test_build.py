"""Tests for the profile build. Run them from anywhere (they need what scripts/build.py needs):

    python scripts/test_build.py
"""
from __future__ import annotations

import base64
import io
import itertools
import math
import random
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import resvg_py
from PIL import Image, ImageChops, ImageStat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build  # noqa: E402
from art.svg import Doc  # noqa: E402
from content import ALSO_BUILT, PROJECTS  # noqa: E402

failures: list[str] = []
passed = 0


def check(name: str, ok: bool) -> None:
    global passed
    if ok:
        passed += 1
    else:
        failures.append(name)


def refuses(draw, card: dict, **changes) -> bool:
    """True when drawing the card with these changes stops with a ValueError."""
    from art.theme import WINTER
    try:
        draw(WINTER, dict(card, **changes))
    except ValueError:
        return True
    return False


# How wide GitHub shows a README on someone's profile, measured on 28 Dec 2026: 309 px on a phone
# 390 px wide, 294 px on one 375 px wide, up to 515 px on a tablet, and 831 px on a 1280 px laptop screen.
PHONE_PX, SMALL_PHONE_PX, TABLET_PX, LAPTOP_PX = 309, 294, 515, 831

LONG_TITLE = "A project title far too long to fit on the card, however wide that card may be"
LONG_LINE = "A tagline line that runs on and on, well past the right edge of any card that could ever hold it"


def test_cards_refuse_text_that_does_not_fit() -> None:
    from art import cards
    for name, draw, base in (("project card", cards.project_card, PROJECTS[0]), ("wide card", cards.wide_card, ALSO_BUILT)):
        check(f"{name}: draws the real content", not refuses(draw, base))
        check(f"{name}: refuses a long title", refuses(draw, base, title=LONG_TITLE))
        check(f"{name}: refuses a tagline line that is too long", refuses(draw, base, tagline=[LONG_LINE]))
        check(f"{name}: takes 2 tagline lines", not refuses(draw, base, tagline=["A short line."] * 2))
        check(f"{name}: refuses 3 tagline lines", refuses(draw, base, tagline=["A short line."] * 3))
        check(f"{name}: refuses a row of tags that is too long", refuses(draw, base, tags=["PostgreSQL"] * 14))
        check(f"{name}: refuses a stat wider than its column",
              refuses(draw, base, stats=[("1", "a label far too long to fit its column")] * 3))
        check(f"{name}: refuses a scene it doesn't know", refuses(draw, base, scene="volcano"))


_card_cache: dict[str, str] = {}


def card_svg(slug: str) -> str:
    if slug not in _card_cache:
        from art import cards
        from art.theme import WINTER
        p = {q["slug"]: q for q in PROJECTS + [ALSO_BUILT]}[slug]
        _card_cache[slug] = (cards.wide_card if p is ALSO_BUILT else cards.project_card)(WINTER, p)
    return _card_cache[slug]


def test_cards_are_drawn_for_animation() -> None:
    import check as checker
    for p in PROJECTS + [ALSO_BUILT]:
        svg = card_svg(p["slug"])
        check(f"{p['slug']}: moves", "@keyframes" in svg)
        check(f"{p['slug']}: no filters", checker.filters_in_animation(svg) == [])
        check(f"{p['slug']}: no opacity on groups", group_opacity(svg) == [])
        check(f"{p['slug']}: nothing from outside the file", checker.outside_references(svg) == [])


def test_card_files_spell_their_titles_right() -> None:
    """Someone who opens a card by itself sees its title on the browser tab: "AI", not "Ai"."""
    from html import unescape
    files = build.artwork()
    for p in PROJECTS + [ALSO_BUILT]:
        for name in (f"card-{p['slug']}.svg", f"card-{p['slug']}-phone.svg"):
            title = re.search(r"<title[^>]*>([^<]*)</title>", files[name]())
            check(f"{name}: is titled with the first words of its description", title is not None and unescape(title.group(1)) == p["alt"].split(":")[0])


def test_wrap_breaks_lines_evenly() -> None:
    from art.fit import wrap
    from art.typeset import sans
    face, words = sans(500), "one two three four five six seven eight nine ten".split()
    wide = lambda lines: max(face.width(line, 24) for line in lines)

    def every_split():
        for cuts in range(2 ** (len(words) - 1)):
            lines = [words[0]]
            for k, word in enumerate(words[1:]):
                if cuts >> k & 1:
                    lines.append(word)
                else:
                    lines[-1] += " " + word
            yield lines

    for room in (120, 200, 330):
        lines = wrap(face, " ".join(words), 24, room)
        fewest, narrowest = min((len(x), round(wide(x), 3)) for x in every_split() if wide(x) <= room)
        check(f"wrap to {room}: keeps every word in order", " ".join(lines).split() == words)
        check(f"wrap to {room}: as few lines as possible, and those as even as possible", (len(lines), round(wide(lines), 3)) == (fewest, narrowest))
    check("wrap: a short text stays on one line", wrap(face, "one two", 24, 200) == ["one two"])


def test_phone_cards_read_well_on_a_phone() -> None:
    import check as checker
    from art import cards
    from art.theme import WINTER as T
    size, px = cards.PHONE, PHONE_PX * cards.PHONE_SHARE / 100
    smallest = min(size.kicker, size.body, size.label, size.tools, size.flag) * px / cards.CARD_W
    check(f"phone cards: the smallest words are {smallest:.1f} px tall", smallest >= 10.5)
    for p in PROJECTS + [ALSO_BUILT]:
        name = f"phone card, {p['title']}"
        svg, desk = cards.phone_card(T, p), card_svg(p["slug"])
        w, h = size_of(svg)
        check(f"{name}: as wide as the other phone pictures", w == 640)
        check(f"{name}: shorter than a phone screen", h * px / w <= 440)
        check(f"{name}: the same title and description as on a desktop", len(told(svg)) == 2 and told(svg) == told(desk))
        check(f"{name}: moves, cheaply and with nothing from outside", "@keyframes" in svg and checker.filters_in_animation(svg) == []
              and group_opacity(svg) == [] and overridden(svg) == [] and checker.outside_references(svg) == [])
        back = re.search(rf'<path class="back" d="([^"]*)" fill="{T["sky"][0]}"', svg)
        check(f"{name}: the sky stops under the snow", bool(back) and max(y for _, y in path_points(back.group(1))) <= h * 0.55)
        check(f"{name}: refuses a long title", refuses(cards.phone_card, p, title=LONG_TITLE))
        check(f"{name}: refuses a tagline of four lines", refuses(cards.phone_card, p, tagline=[LONG_LINE, LONG_LINE]))
        check(f"{name}: refuses a label that is too long", refuses(cards.phone_card, p, stats=[("1", LONG_LINE)] * 3))
        check(f"{name}: refuses a row of tags that is too long", refuses(cards.phone_card, p, tags=["PostgreSQL"] * 14))


def told(svg: str) -> list:
    """What the picture says to a screen reader: its title and its description."""
    return re.findall(r"<title[^>]*>(.*?)</title>|<desc>(.*?)</desc>", svg)


def test_the_shop_street_fills_the_picture() -> None:
    from art import cards
    from art.theme import WINTER as T
    for name, picture, width in (("phone card", cards.phone_card(T, ALSO_BUILT), 640), ("wide card", card_svg(ALSO_BUILT["slug"]), 560)):
        check(f"{name}: the same shop", all(has_class(picture, part) for part in ("lamp", "swing", "slide", "tailcat")))
        flakes = [float(x) for sheet in re.findall(r'<g id="flakes[^"]*">(.*?)</g>', picture) for x in re.findall(r'cx="([\d.]+)"', sheet)]
        check(f"{name}: it snows all along the street", min(flakes) < width * 0.1 and max(flakes) > width * 0.9)
        street = [max(x for x, _ in path_points(d)) for d in re.findall(rf' d="([^"]*)" fill="{T["snow_cool"]}"', picture) if len(path_points(d)) > 20]
        check(f"{name}: the street runs across the whole scene", bool(street) and max(street) >= width)


def test_every_snowflake_is_unique_except_the_fakes() -> None:
    svg = card_svg("review-authenticity-engine")
    fake = re.findall(r'<path class="fake" d="([^"]+)"', svg)
    real = re.findall(r'<path class="flake" d="([^"]+)"', svg)
    check("review card: three fake flakes, all the same", len(fake) == 3 and len(set(fake)) == 1)
    check("review card: at least four real flakes, all different", len(real) >= 4 and len(set(real)) == len(real))
    check("review card: no real flake looks like the fakes", not set(real) & set(fake))


def test_lighthouse_finds_the_duplicate_bill() -> None:
    from art import card_scenes
    numbers = [b.number for b in card_scenes.BILLS]
    twice = [n for n in numbers if numbers.count(n) > 1]
    check("apguard card: exactly one bill number is there twice", len(twice) == 2)
    check("apguard card: the later copy is the one flagged", [b.bad for b in card_scenes.BILLS] == [n in numbers[:i] for i, n in enumerate(numbers)])
    seen = [card_scenes.seen_at(b) for b in card_scenes.BILLS]
    check("apguard card: the beam reaches the boats one after another", seen == sorted(seen) and len(set(seen)) == len(seen))
    svg = card_svg("apguard")
    rules = rules_outside_keyframes(svg)
    hidden = [n for n, body in re.findall(r"\.(verdict\d*)\{([^}]*)\}", rules) if re.search(r"opacity:0(?![.\d])|scale\(0\)", body)]
    check("apguard card: with motion off every verdict shows", has_class(svg, "verdict") == len(numbers) and hidden == [])


def test_template_keeps_a_literal_dollar_sign() -> None:
    page = build.render_page("Costs $5, or $$ for two, $name. ${card-one}", {"card-one": "<img>"})
    check("template: a literal $ is kept and ${card-one} is filled", page == "Costs $5, or $$ for two, $name. <img>")
    try:
        build.render_page("${nope}", {"art": "x"})
        check("template: an unknown ${placeholder} stops the build", False)
    except ValueError as e:
        check("template: an unknown ${placeholder} stops the build", "nope" in str(e))


def test_page_shows_exactly_the_art_that_is_drawn() -> None:
    page = build.page()
    shown = re.findall(r'(?:src|srcset)="assets/art/winter/([^"]+)"', page)
    check("page: every picture is drawn, and every drawing is on the page", set(shown) == set(build.artwork()))
    check("page: no picture from anywhere else in the repo", len(re.findall(r'(?:src|srcset)="assets/', page)) == len(shown))


def test_page_can_be_read_without_its_pictures() -> None:
    from content import HEADINGS, TOOLKIT
    page = build.page()
    images = re.findall(r"<img\b[^>]*>", page)
    check("page: every picture has a description", len(images) > 10 and all(re.search(r' alt="[^"]{5,}"', tag) for tag in images))
    for key, (title, _) in HEADINGS.items():
        check(f"page: {title!r} is a real heading", re.search(rf'<h3>(?:(?!</h3>).)*h-{key}-dark(?:(?!</h3>).)* alt="{title}"', page, re.S) is not None)
    trail_map = re.search(r'toolkit\.svg"[^>]* alt="([^"]*)"', page)
    check("page: the trail map's description names every tool", bool(trail_map) and all(tool in trail_map.group(1) for _, tools in TOOLKIT for tool in tools))


def test_narrow_screens_get_the_phone_art() -> None:
    sources = dict(reversed(pair) for pair in re.findall(r'<source media="([^"]*)" srcset="assets/art/winter/([^"]*)"', build.page()))
    phone = {name for name in build.artwork() if name.endswith("-phone.svg")}
    check("page: there is phone art for the banner, the map, the footer and every project", len(phone) == 3 + len(PROJECTS) + 1)
    check("page: narrow screens get it", all("width" in sources[name] for name in phone))
    check("page: nothing else is chosen by width", {name for name, media in sources.items() if "width" in media} == phone)


def test_cards_line_up_at_every_width() -> None:
    """All cards are in one paragraph, so they wrap where they have to. The room beside them is
    hspace, and the room below is part of the pictures, because GitHub drops vspace. Any character
    but a space would push a card that stands alone off centre."""
    from art.cards import BESIDE, PHONE_SHARE, SHOWN, WIDE_SHOWN
    page, art = build.page(), build.artwork()
    row = re.search(r'<p align="center">((?:(?!</p>).)*card-apguard.*?)</p>', page, re.S).group(1)
    check("page: all the cards in one paragraph", all(f"card-{p['slug']}." in row for p in PROJECTS + [ALSO_BUILT]))
    check("page: nothing but spaces between them", re.sub(r"<a .*?</a>", "", row, flags=re.S).strip() == "")
    pair, space = 2 * (SHOWN + 2 * BESIDE), 0.29 * 14          # a space of GitHub's 14 px text
    check("page: two cards fit side by side on a laptop", pair + space <= LAPTOP_PX)
    check("page: the wide card is as wide as two others", abs(WIDE_SHOWN + 2 * BESIDE - pair - space) < 0.5)
    for p in PROJECTS + [ALSO_BUILT]:
        img, narrow = (re.search(rf'<{tag}\b[^>]*card-{p["slug"]}{end}\.svg"[^>]*>', row).group(0) for tag, end in (("img", ""), ("source", "-phone")))
        px = WIDE_SHOWN if p is ALSO_BUILT else SHOWN
        room = int((re.search(r'hspace="(\d+)"', img) or [0, 0])[1])
        check(f"page: the size of {p['slug']}", f'width="{px}"' in img and room == (0 if p is ALSO_BUILT else BESIDE))
        # GitHub shrinks a picture to the width of the column, but not the room beside it.
        check(f"page: {p['slug']} never sticks out of the column", all(min(px, column) + 2 * room <= column for column in (516, 615, 649, 817, LAPTOP_PX, 846)))
        share = PHONE_SHARE / 100
        check(f"page: {p['slug']} and its room fit on a phone", f' width="{PHONE_SHARE}%"' in narrow and all(share * column + 2 * BESIDE <= column for column in (PHONE_PX, SMALL_PHONE_PX)))
        for name, shown, want in ((f"card-{p['slug']}.svg", px, 8), (f"card-{p['slug']}-phone.svg", share * PHONE_PX, 10)):
            svg = art[name]()
            w, h = size_of(svg)
            inner = re.search(r'<svg x="(\S+)" width="(\S+)" height="(\S+)"', svg)
            x, iw, ih = map(float, inner.groups()) if inner else (0, w, h)
            check(f"{name}: keeps its distance ({(h - ih) * shown / w:.1f} px)", abs((h - ih) * shown / w - want) < 0.6)
            # A cut along the sides could fall inside a screen pixel, where the dark sheets show through the snow on top of them.
            check(f"{name}: is cut off at the bottom only", x < 0 and x + iw > w)


def test_checker_finds_mistakes_on_the_page() -> None:
    import check as checker
    good = '<img src="assets/art/a.svg" alt="A"><source media="(max-width: 9px)" srcset="assets/art/b.svg">'
    both = {"assets/art/a.svg", "assets/art/b.svg"}
    check("checker: has nothing to say about a good page", checker.check_page(good, both) == [])
    found = lambda text, drawn, word: any(word in problem for problem in checker.check_page(text, drawn))
    check("checker: finds a missing picture", found(good, {"assets/art/a.svg"}, "b.svg does not exist"))
    check("checker: finds art that nobody sees", found(good, both | {"assets/art/c.svg"}, "c.svg is not on the page"))
    check("checker: finds a picture without a description", found(good.replace(' alt="A"', ""), both, "no description"))
    check("checker: finds an empty description", found(good.replace('"A"', '""'), both, "no description"))
    check("checker: finds a source that mixes width and colour scheme",
          found(good.replace("(max-width: 9px)", "(max-width: 9px) and (prefers-color-scheme: dark)"), both, "mixes"))


def test_build_finds_art_it_no_longer_draws() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ("hero.svg", "card-old.svg", "notes.txt"):
            (folder / name).write_text("x", encoding="utf-8")
        check("stale art: only undrawn .svg files are listed", build.stale(folder, {"hero.svg"}) == [folder / "card-old.svg"])


# ----- the paper-cut kit -------------------------------------------------------------------


def test_cut_edge_is_rough_but_repeatable() -> None:
    from art import paper
    line = [(0.0, 50.0), (200.0, 50.0)]
    a = paper.cut_edge(line, random.Random(4), step=10, jitter=1.2)
    b = paper.cut_edge(line, random.Random(4), step=10, jitter=1.2)
    off = [abs(y - 50) for _, y in a]
    check("cut edge: the same seed gives the same edge", a == b)
    check("cut edge: adds points along the way", len(a) > len(line))
    check("cut edge: keeps both ends", a[0] == line[0] and a[-1] == line[-1])
    check("cut edge: stays within the jitter", max(off) <= 1.2 * 1.5)
    check("cut edge: is not a straight line", max(off) > 0)


def test_cast_shadow_falls_below_in_ink() -> None:
    from art import paper
    out = paper.cast("M0 0H10V10Z", depth=2)
    offsets = [(float(a), float(b)) for a, b in re.findall(r"translate\(([-\d.]+) ([-\d.]+)\)", out)]
    check("cast shadow: soft, in several steps", len(offsets) >= 2)
    check("cast shadow: falls down, each step further",
          all(dy > 0 for _, dy in offsets) and offsets == sorted(offsets, key=lambda o: o[1]))
    check("cast shadow: drawn in shadow ink", paper.INK in out)
    check("cast shadow: uses no filter", "filter" not in out)


def test_grain_is_a_pattern_not_a_filter() -> None:
    from art import paper
    d = Doc(100, 100, "t")
    paper.grain(d, 100, 100)
    paper.grain(d, 100, 100)
    defs = "".join(d.defs)
    check("grain: one shared pattern", defs.count("<pattern") == 1)
    check("grain: uses no filter", "<filter" not in defs)


def test_snow_rests_across_the_scene() -> None:
    from art import paper
    d = Doc(400, 200, "t")
    ys = [float(v) for v in re.findall(r'cy="([\d.]+)"', paper.snowfall(d, (0, 0, 400, 200), 12, "#fff"))]
    check("snow: one resting place per flake", len(ys) == 12)
    check("snow: flakes rest inside the scene", all(0 <= y <= 200 for y in ys))
    check("snow: flakes are spread out, not on one line", len({round(y) for y in ys}) > 6)


def raises_value_error(call) -> bool:
    try:
        call()
    except ValueError:
        return True
    return False


def path_points(d: str) -> list[tuple[float, float]]:
    """Every coordinate pair in a path that uses only absolute M, L, C and Z."""
    nums = [float(v) for v in re.findall(r"-?\d*\.?\d+", d)]
    return list(zip(nums[::2], nums[1::2]))


def distance_to_line(x: float, y: float, points) -> float:
    """How far (x, y) is from the nearest bit of the line through `points`."""
    best = float("inf")
    for (ax, ay), (bx, by) in zip(points, points[1:]):
        vx, vy = bx - ax, by - ay
        u = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / ((vx * vx + vy * vy) or 1.0)))
        best = min(best, ((x - ax - u * vx) ** 2 + (y - ay - u * vy) ** 2) ** 0.5)
    return best


def test_grain_is_a_small_png_tile() -> None:
    import base64
    from art import paper
    d = Doc(100, 100, "t")
    paper.grain(d, 100, 100)
    m = re.search(r'href="data:image/png;base64,([^"]+)"', "".join(d.defs))
    data = base64.b64decode(m.group(1)) if m else b""
    check("grain: a real PNG", data.startswith(b"\x89PNG\r\n\x1a\n") and data.endswith(b"IEND\xaeB`\x82"))
    check("grain: under 9 KB", 0 < len(data) < 9000)


def test_check_allows_only_inline_pngs() -> None:
    import check as checker
    svg = lambda ref: f'<svg><image href="{ref}"/></svg>'
    check("outside refs: an inline PNG is fine", checker.outside_references(svg("data:image/png;base64,AAAA")) == [])
    check("outside refs: an inline WebP is fine", checker.outside_references(svg("data:image/webp;base64,AAAA")) == [])
    check("outside refs: ids in the file are fine", checker.outside_references('<svg><use href="#a"/><g fill="url(#b)"/></svg>') == [])
    check("outside refs: a web image is not", checker.outside_references(svg("https://x.test/a.png")) == ["https://x.test/a.png"])
    check("outside refs: an inline SVG or script is not",
          len(checker.outside_references(svg("data:image/svg+xml,x"))) == 1 and len(checker.outside_references(svg("javascript:x"))) == 1)
    check("outside refs: css urls count too", checker.outside_references('<svg><g style="fill:url(https://x.test/f)"/></svg>') != [])


def test_layer_casts_its_shadow_upwards() -> None:
    from art import paper
    edge = [(0.0, 40.0), (50.0, 30.0), (100.0, 40.0)]
    out = paper.layer(edge, 100, 80, "#abcdef", depth=2)
    strokes = re.findall(r'<path d="([^"]*)"[^>]*stroke="' + paper.INK, out)
    check("layer: the shadow follows only the top edge", bool(strokes) and all(not s.endswith("Z") for s in strokes))
    lifts = [float(v) for v in re.findall(r'translate\(0 (-?[\d.]+)\)" stroke="' + paper.INK, out)]
    check("layer: the shadow falls on the sheet behind, above the edge", bool(lifts) and all(v < 0 for v in lifts))
    fill = re.search(r'<path d="([^"]*)" fill="#abcdef"', out)
    check("layer: the sheet reaches the bottom", bool(fill) and max(y for _, y in path_points(fill.group(1))) >= 80)


# ----- snow on letters, the skating path, Grace -----------------------------------------


def test_snow_sits_on_the_letters() -> None:
    from art import snowcap
    from art.typeset import display
    face = display()
    top = snowcap.skyline(face, "h", 100)
    ys = [y for _, y in top]
    check("skyline: the h's stem is higher than its shoulder", min(ys) < -60 and max(ys) > -60)
    caps = snowcap.caps(face, "Smit", 10, 200, 100, random.Random(1))
    check("snow caps: every letter gets some", [bool(c) for c in caps] == [True] * 4)
    for letter, cap in zip("Smit", caps):
        pts_ = path_points("".join(cap))
        check(f"snow caps: on top of the {letter}, not below the baseline", max(y for _, y in pts_) < 200)
    check("snow caps: a space gets none", snowcap.caps(face, "a b", 0, 0, 100, random.Random(1))[1] == [])
    again = snowcap.caps(face, "Smit", 10, 200, 100, random.Random(1))
    check("snow caps: the same seed gives the same snow", again == caps)


def test_skate_path_keeps_time_with_its_line() -> None:
    from art import skating
    run = skating.hello(100, 480, 900)
    times = [k.t for k in run.steps]
    drawn = [k.drawn for k in run.steps]
    check("skating: time only moves forward", times == sorted(times) and times[0] == 0 and abs(times[-1] - 1) < 1e-9)
    check("skating: the line only grows", drawn == sorted(drawn) and drawn[0] == 0 and abs(drawn[-1] - run.length) < 0.5)
    check("skating: she is always on the line", max(distance_to_line(k.x, k.y, run.points) for k in run.steps) < 0.5)
    xs, ys = [x for x, _ in run.points], [y for _, y in run.points]
    check("skating: the word fills the width asked for", abs(min(xs) - 100) < 2 and abs(max(xs) - 1000) < 2)
    check("skating: the word lies flat on the ice", (max(ys) - min(ys)) < 0.2 * (max(xs) - min(xs)))


def test_grace_dresses_for_the_picture() -> None:
    from art.grace import grace
    from art.theme import WINTER as T
    plain, skating = grace(Doc(10, 10, "t"), T), grace(Doc(10, 10, "t"), T, arms_out=True, skates=True)
    check("grace: always in her mustard beanie", all('class="hat"' in out and T["mustard"] in out for out in (plain, skating)))
    check("grace: both arms are out, only when asked",
          all(f'class="{arm}"' in skating and f'class="{arm}"' not in plain for arm in ("arm-l", "arm-r")))
    check("grace: skates only when asked", 'class="skates"' in skating and 'class="skates"' not in plain)


# ----- the banner ------------------------------------------------------------------------

_hero_cache: dict[str, str] = {}


def hero_svg(phone: bool = False) -> str:
    name = "hero_phone" if phone else "hero"
    if name not in _hero_cache:
        from art import banner
        from art.theme import WINTER
        _hero_cache[name] = getattr(banner, name)(WINTER)
    return _hero_cache[name]


def test_phone_banner_fits_a_phone() -> None:
    from art import banner
    svg, lay = hero_svg(phone=True), banner.PHONE
    w, h = size_of(svg)
    px = PHONE_PX / w
    check("phone banner: as wide as the other phone pictures", w == 640)
    check("phone banner: leaves room for the page under it", h * px <= 400)
    check("phone banner: the same title and description as the wide one", len(told(svg)) == 2 and told(svg) == told(hero_svg()))
    check("phone banner: every word is at least 12.5 px tall on a phone", min(lay.roles_at[2], lay.tagline_at[2]) * px >= 12.5)
    x, _, wide, _ = lay.word
    left, right = lay.stand[0] - 380 * banner.G, lay.stand[0] + 545 * banner.G      # as far as she reaches from her feet
    check("phone banner: Grace stands clear of the word", x + wide < left + 12)
    check("phone banner: all of Grace is in the picture", right <= w)


def has_class(svg: str, name: str) -> int:
    return len(re.findall(rf'class="(?:[^"]* )?{name}(?: [^"]*)?"', svg))


def rules_outside_keyframes(svg: str) -> str:
    css = "".join(re.findall(r"<style>(.*?)</style>", svg, re.S))
    return re.sub(r"@keyframes[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css)


def group_opacity(svg: str) -> list[str]:
    """Groups with an opacity of their own, which are slow to draw in an animated image."""
    return re.findall(r'<g\b[^>]*\sopacity="[^"]*"[^>]*>', svg)


def test_hero_tells_the_skating_story() -> None:
    for hero, svg in (("hero", hero_svg()), ("phone banner", hero_svg(phone=True))):
        for name in ("skater", "groove", "resurfacer", "arm-r", "arm-l", "plop"):
            check(f"{hero}: has {name}", has_class(svg, name) > 0)
        check(f"{hero}: titled with Smit's name", '<title id="title">Smit Kohale' in svg)
        check(f"{hero}: no opacity on groups", group_opacity(svg) == [])


def test_hero_rests_on_the_finished_scene() -> None:
    for hero, svg in (("hero", hero_svg()), ("phone banner", hero_svg(phone=True))):
        rules = rules_outside_keyframes(svg)
        groove = re.findall(r"\.groove(?![\w-])[^{]*\{([^}]*)\}", rules)
        check(f"{hero}: with motion off the whole word is on the ice", bool(groove) and all("dashoffset:0" in b for b in groove))
        last = lambda name: (re.findall(rf"\.{name}(?![\w-])[^{{]*\{{([^}}]*)\}}", rules) or [""])[-1]
        check(f"{hero}: Grace's hop, eyes and arms follow the story, not her everyday loop",
              all("20s" in last(name) for name in ("g-hop", "eyes-happy", "eyes-open", "arm-r", "arm-l")))
        skater = re.findall(r"\.skater(?![\w-])[^{]*\{([^}]*)\}", rules)
        check(f"{hero}: with motion off Grace stands at the end of the word", bool(skater) and "transform:translate(" in skater[0])
        check(f"{hero}: with motion off no snow cap is hidden", "opacity:0" not in "".join(re.findall(r"\.plop[^{]*\{([^}]*)\}", rules)))


def overridden(svg: str) -> list[str]:
    """Elements with an attribute that their own animation sets too. The animation always wins,
    so the attribute does nothing, or a carefully placed shape jumps somewhere else."""
    css = "".join(re.findall(r"<style>(.*?)</style>", svg, re.S))
    frames = {name: set(re.findall(r"(?<=[{;])([a-z-]+):", body))
              for name, body in re.findall(r"@keyframes ([\w-]+)\{((?:[^{}]*\{[^{}]*\})*)", css)}
    moves = {cls: frames.get(name, set()) for cls, name in re.findall(r"\.([\w-]+)\{[^}]*?animation:([\w-]+)", rules_outside_keyframes(svg))}
    bad = []
    for tag in re.findall(r"<[a-z]+\b[^>]*>", svg):
        names = (re.search(r'\sclass="([^"]*)"', tag) or [None, ""])[1].split()
        props = set().union(*(moves.get(n, set()) for n in names), frames.get((re.search(r"animation:([\w-]+)", tag) or [None, ""])[1], set()))
        bad += [tag for prop in props if re.search(rf'\s{prop}="', tag)]
    return bad


def test_animations_do_not_fight_attributes() -> None:
    from art import cards
    from art.theme import WINTER as T
    from content import ALSO_BUILT, PROJECTS
    fight = '<svg><style>.a{animation:x 1s}@keyframes x{0%{fill-opacity:1}}</style><path class="a" fill-opacity=".2"/></svg>'
    peace = '<svg><style>.a{animation:x 1s}@keyframes x{0%{fill-opacity:1}}</style><path class="a" fill="#fff"/></svg>'
    inline = '<svg><style>@keyframes x{to{transform:none}}</style><g style="animation:x 1s" transform="scale(2)"/></svg>'
    check("overridden: catches an attribute the animation replaces", len(overridden(fight)) == 1 and len(overridden(inline)) == 1)
    check("overridden: leaves the rest alone", overridden(peace) == [])
    check("hero: no animation fights an attribute", overridden(hero_svg()) == [])
    check("phone banner: no animation fights an attribute", overridden(hero_svg(phone=True)) == [])
    for p in PROJECTS:
        check(f'{p["title"]}: no animation fights an attribute', overridden(cards.project_card(T, p)) == [])
    check("wide card: no animation fights an attribute", overridden(cards.wide_card(T, ALSO_BUILT)) == [])


def test_no_dark_edge_under_the_words() -> None:
    """The night sky behind a card must stop just under the snow. Where dark paper lies under the
    light sheet all the way to the edge, it shows as a dark hairline around the words."""
    from art import cards
    from art.theme import WINTER as T
    from content import ALSO_BUILT, PROJECTS
    for p in PROJECTS:
        svg = cards.project_card(T, p)
        back = re.search(rf'<path class="back" d="([^"]*)" fill="{T["sky"][0]}"', svg)
        check(f'{p["title"]}: the sky stops under the snow', bool(back) and max(y for _, y in path_points(back.group(1))) <= 318)
    back = re.search(rf'<path class="back" d="([^"]*)" fill="{T["sky"][0]}"', cards.wide_card(T, ALSO_BUILT))
    top = [x for x, y in path_points(back.group(1)) if y == 0] if back else []
    check("wide card: the sky stops under the snow", bool(top) and max(top) <= 525 and max(y for _, y in path_points(back.group(1))) <= 400)


def test_no_dark_paper_under_the_bottom_corners() -> None:
    """The sky must end above the rounded bottom corners: under light snow it would show there as
    a dark hairline on a white page."""
    from art import goodnight, trail_map
    from art.theme import WINTER as T
    from content import TOOLKIT
    for name, svg in (("banner", hero_svg()), ("banner, phone", hero_svg(phone=True)), ("trail map", trail_map.trail_map(T, TOOLKIT)), ("trail map, phone", trail_map.trail_map_phone(T, TOOLKIT)),
                      ("goodnight", goodnight.goodnight(T)), ("goodnight, phone", goodnight.goodnight_phone(T))):
        back = re.search(r'<path class="back" d="([^"]*)"', svg)
        h = size_of(svg)[1]
        check(f"{name}: the sky ends above the bottom corners", bool(back) and max(y for _, y in path_points(back.group(1))) <= h - 24)
        whole = [r for r in re.findall(r'<rect width="[\d.]+" height="([\d.]+)" rx="24" fill="#', svg) if float(r) == h]
        check(f"{name}: and there is no other full sheet", whole == [])


def test_wide_card_has_round_corners() -> None:
    from art import cards
    from art.theme import WINTER as T
    from content import ALSO_BUILT
    svg = cards.wide_card(T, ALSO_BUILT)
    into = re.search(r"([\d.-]+) ([\d.-]+)H1256A24 24 0 0 1 1280 24", svg)
    check("wide card: the sheet turns its top corner from the very top edge", bool(into) and float(into.group(2)) == 0)


# ----- the toolkit as a trail map ------------------------------------------------------------


def contrast(a: str, b: str) -> float:
    """How well two colours stand apart, from 1 to 21; 4.5 is enough for any text."""
    def light(c):
        parts = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in parts]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    lo, hi = sorted((light(a), light(b)))
    return (hi + 0.05) / (lo + 0.05)


PAGE = {"dark": ("#0d1117", "#212830"), "light": ("#ffffff",)}      # GitHub's page colours


def movers(svg: str) -> int:
    """How many things have an animation of their own. The browser works out each of them again for every frame."""
    moving = set(re.findall(r"\.([\w-]+)\{[^}]*animation:", rules_outside_keyframes(svg)))
    return sum(bool(moving & set(re.findall(r"[\w-]+", (re.search(r'\sclass="([^"]*)"', tag) or [None, ""])[1]))) or "animation:" in tag
               for tag in re.findall(r"<[a-z]+\b[^>]*>", re.sub(r"<style>.*?</style>", "", svg, flags=re.S)))


def test_headings_have_a_scene_each_and_read_well() -> None:
    from art import headings
    from art.headings import LETTERS, SCENES, heading
    from art.theme import WINTER
    from content import HEADINGS
    scenes = [scene for _, scene in HEADINGS.values()]
    check("headings: each has a scene of its own", len(set(scenes)) == len(scenes) and set(scenes) <= set(SCENES))
    for mode, pages in PAGE.items():
        check(f"headings, {mode}: the words stand out from the page", all(contrast(LETTERS[mode][0], page) >= 4.5 for page in pages))
        for key, (title, scene) in HEADINGS.items():
            svg = heading(WINTER, title, mode, scene)
            check(f"heading {key}, {mode}: says its title", re.search(rf"<title[^>]*>{title}</title>", svg) is not None)
            check(f"heading {key}, {mode}: its scene moves", rules_outside_keyframes(svg).count("infinite") >= 2)
            check(f"heading {key}, {mode}: cheap to draw", group_opacity(svg) == [] and "<filter" not in svg)
            check(f"heading {key}, {mode}: no fights", overridden(svg) == [])
            check(f"heading {key}, {mode}: few things move by themselves ({movers(svg)})", movers(svg) <= 72)
        coat = headings._palette(WINTER, mode)["coat"]
        check(f"headings, {mode}: the penguins don't vanish into the page", all(contrast(coat, page) >= 2.4 for page in pages))
    check("headings: refuse a title that runs into the scene",
          raises_value_error(lambda: heading(WINTER, "A title much too long for this", "dark", scenes[0])))
    check("headings: refuse an unknown scene", raises_value_error(lambda: heading(WINTER, "About me", "dark", "volcano")))


def title_end(title: str, larger: float = 1.0) -> float:
    """Where the words of a heading end, when they are drawn this much larger."""
    from art.headings import LEFT, SIZE
    from art.typeset import display
    return LEFT + display().width(title, SIZE) * larger


def test_headings_reach_both_edges_of_the_page() -> None:
    """As wide as the banner and the cards around them, with something to see all the way to the right."""
    from art.headings import SIZE, heading
    from art.theme import WINTER
    from content import HEADINGS
    page = build.page()
    for key, (title, scene) in HEADINGS.items():
        img = re.search(rf'<img src="[^"]*/h-{key}-light\.svg"[^>]*>', page).group(0)
        check(f"heading {key}: as wide as the page", 'width="100%"' in img)
        for mode in PAGE:
            svg = heading(WINTER, title, mode, scene)
            w, h = size_of(svg)
            check(f"heading {key}, {mode}: its words keep their size on a laptop", 50 <= SIZE * LAPTOP_PX / w <= 62)
            pixels = drawn(at_rest(svg), 846)
            left, _, right, _ = pixels.getbbox()
            check(f"heading {key}, {mode}: the snow lies from edge to edge", left <= 3 and right >= 843)
            seen = filled_columns(pixels, 0, round(88 * 846 / w))[round((title_end(title) + 6) * 846 / w):]
            check(f"heading {key}, {mode}: no empty stretch beside the words ({widest_gap(seen)} px)", widest_gap(seen) <= 62)


def test_headings_read_well_on_a_phone() -> None:
    """The same file is shown a third as wide there. So on a narrow screen the picture draws its words larger, and
    leaves out the part of the scene that they need the room of."""
    from art.headings import SIZE, heading
    from art.theme import WINTER
    from content import HEADINGS
    for key, (title, scene) in HEADINGS.items():
        for mode in PAGE:
            svg = heading(WINTER, title, mode, scene)
            rule = re.search(r"@media\(max-width:(\d+)px\)\{((?:[^{}]*\{[^{}]*\})*)\}", svg)
            check(f"heading {key}, {mode}: has a rule for phones and tablets, not for laptops", rule is not None and TABLET_PX <= int(rule[1]) < LAPTOP_PX)
            if not rule:
                continue
            larger = float(re.search(r"\.words\{[^}]*scale\(([\d.]+)\)", rule[2])[1])
            w, h = size_of(svg)
            check(f"heading {key}, {mode}: letters at least 28 px tall on a phone", SIZE * larger * PHONE_PX / w >= 28)
            whole, words = drawn(on_a_phone(svg), 846), drawn(on_a_phone(only(svg, "words")), 846)
            end = round(title_end(title, larger) + 8)
            box = (0, 0, end, 92)
            check(f"heading {key}, {mode}: no word is cut off there", words.getbbox()[1] >= 2 and words.getbbox()[2] <= 846)
            check(f"heading {key}, {mode}: and nothing stands in the way of the words", difference(whole.crop(box), words.crop(box)) < 0.05)
            seen = filled_columns(whole, 0, 88)[end:]
            check(f"heading {key}, {mode}: there is still a scene beside them", sum(seen) >= 150 and seen[-60:].count(True) > 0)


def test_footprints_are_gone_before_the_next_climb() -> None:
    """Each shows when the climber passes, stays all the way to the top, and has gone before the loop starts again."""
    from art.headings import heading
    from art.theme import WINTER
    title, scene = "Experience", "climb"
    svg = heading(WINTER, title, "dark", scene)
    loops = {name: float(s) for name, s in re.findall(r"\.(print\d*)\{animation:print\d* ([\d.]+)s", svg)}
    lasts = {}      # the share of the loop after which a print of this kind is invisible for good
    for name, frames in re.findall(r"@keyframes (print\d*)\{((?:[^{}]*\{[^{}]*\})*)\}", svg):
        steps = [(float(at), float(o)) for at, o in re.findall(r"([\d.]+)%\{opacity:([\d.]+)\}", frames)]
        lasts[name] = min(at for at, _ in steps if at > 1 and all(o == 0 for later, o in steps if later >= at)) / 100
    prints = [(name, float(delay)) for name, delay in re.findall(r'class="(print\d*)" style="animation-delay:(-?[\d.]+)s"', svg)]
    check("footprints: there are plenty", len(prints) >= 25 and {name for name, _ in prints} == set(loops) == set(lasts))
    shown = [loops[name] + delay for name, delay in prints]         # seconds into the climb
    check("footprints: from first to last", shown == sorted(shown) and shown[0] >= 0)
    check("footprints: gone before the next climb", all(at + lasts[name] * loops[name] <= loops[name] for at, (name, _) in zip(shown, prints)))
    check("footprints: the first are still there when the climber reaches the top", min(at + lasts[name] * loops[name] for at, (name, _) in zip(shown, prints)) >= max(shown))


def test_every_project_has_a_snow_globe() -> None:
    """Five globes in the order of the projects below them, all there when motion is off, and shaken one after another."""
    from art.headings import heading
    from art.theme import WINTER
    from content import ALSO_BUILT, HEADINGS, PROJECTS
    title, scene = HEADINGS["work"]
    svg = heading(WINTER, title, "dark", scene)
    rules = rules_outside_keyframes(svg)
    globes = re.findall(r'class="globe" style="animation-delay:(-?[\d.]+)s"', svg)
    check("globes: one for every project", len(globes) == len(PROJECTS) + 1 and ALSO_BUILT is not None)
    check("globes: a model in each", has_class(svg, "mini") == len(globes))
    check("globes: and all of them in view at rest", not re.search(r"\.(?:mini|globe)\{[^}]*(?:scale\(0|opacity:0)", rules))
    turns = [float(g) for g in globes]
    check("globes: shaken one after another, from left to right", turns == sorted(turns) and len(set(turns)) == len(turns))


def size_of(svg: str) -> tuple[float, float]:
    w, h = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups()
    return float(w), float(h)


def test_link_signs_hang_side_by_side_on_a_phone() -> None:
    from art.signs import PLANK, SHOWN, SIZE, WORDS, link_sign
    from art.theme import WINTER
    from content import SIGNS
    row = 0.0
    for key, (label, icon) in SIGNS.items():
        svg = link_sign(WINTER, label, icon)
        w, h = size_of(svg)
        row += w * SHOWN / h
        check(f"sign {key}: says where it leads", re.search(rf"<title[^>]*>{label}</title>", svg) is not None)
        check(f"sign {key}: sways", "infinite" in rules_outside_keyframes(svg))
        check(f"sign {key}: its words are at least 14 px tall", SIZE * SHOWN / h >= 14)
        check(f"sign {key}: cheap to draw, no fights", group_opacity(svg) == [] and overridden(svg) == [] and "<filter" not in svg)
    check(f"signs: the words are easy to read on the wood", contrast(WINTER[WORDS], WINTER[PLANK]) >= 4.5)
    check(f"signs: all of them fit in one row on a small phone ({row:.0f} px)", row + 2 * 4.5 <= SMALL_PHONE_PX)
    check("signs: refuse an icon that doesn't exist", raises_value_error(lambda: link_sign(WINTER, "Blog", "feather")))


def drawn(svg: str, width: int):
    """The picture as pixels, `width` of them across, before anything moves."""
    (w, h), high = size_of(svg), math.ceil(width * size_of(svg)[1] / size_of(svg)[0])
    # A little empty room at the bottom makes the height whole pixels; otherwise resvg would stretch the picture to get there.
    svg = re.sub(r'width="[^"]*" height="[^"]*" viewBox="[^"]*"', f'width="{width}" height="{high}" viewBox="0 0 {w:g} {high * w / width:.6f}"', svg, count=1)
    # "optimize_speed" copies the pixels of a bitmap that is shown at its own size, instead of softening them
    return Image.open(io.BytesIO(resvg_py.svg_to_bytes(svg_string=svg, skip_system_fonts=True, image_rendering="optimize_speed"))).convert("RGBA")


def at_rest(svg: str) -> str:
    """A picture for `drawn`, with things where the CSS puts them before they move: the picture maker understands a
    transform there only if its numbers have no units."""
    return re.sub(r"transform:[^;}\"]*", lambda m: m[0].replace("px", ""), svg)


def on_a_phone(svg: str) -> str:
    """The same, on a screen narrow enough for the rules that the picture keeps for those."""
    return at_rest(re.sub(r"@media\(max-width:\d+px\)\{((?:[^{}]*\{[^{}]*\})*)\}", r"\1", svg))


def only(svg: str, name: str) -> str:
    """The picture without anything but the groups of this class."""
    root = ET.fromstring(svg)
    for e in list(root):
        if e.tag.rpartition("}")[2] not in ("title", "desc", "style", "defs") and name not in (e.get("class") or "").split():
            root.remove(e)
    return ET.tostring(root, encoding="unicode")


def filled_columns(im, top: int, bottom: int) -> list[bool]:
    """For each column of pixels: is there anything to see in it between these two heights?"""
    alpha = im.getchannel("A").crop((0, top, im.width, bottom)).point(lambda v: 1 if v > 90 else 0).tobytes()
    return [any(alpha[x::im.width]) for x in range(im.width)]


def widest_gap(filled: list[bool]) -> int:
    return max((len(list(run)) for there, run in itertools.groupby(filled) if not there), default=0)


def difference(a, b) -> float:
    """How far two pictures are apart: the average over all pixels, out of 255."""
    return max(ImageStat.Stat(ImageChops.difference(a, b)).mean)


def test_a_line_of_text_is_one_outline() -> None:
    """Every shape has to be drawn again for every frame, so letters are not shapes of their own."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from art.typeset import sans
    face, d = sans(600), Doc(200, 40, "t")
    line = face.text(d, "AV waves", 10, 28, 24, "#ff0000", tracking=0.05)
    check("text: one outline, marked as lettering", line.count("<") == 1 and 'class="ink"' in line)
    d.add(line)
    one_by_one, k = Doc(200, 40, "t"), 24 / face.upm
    for glyph, x in face.layout("AV waves", 0.05 * face.upm)[0]:
        pen = SVGPathPen(face.glyphset)
        face.glyphset[glyph].draw(pen)
        one_by_one.add(f'<path transform="translate({10 + x * k} 28) scale({k} {-k})" fill="#ff0000" d="{pen.getCommands()}"/>')
    a, b = drawn(d.render(), 400), drawn(one_by_one.render(), 400)
    check("text: the same letters in the same places", a.getbbox() is not None and difference(a, b) < 0.5)


MOVE = ".go{animation:go 1s infinite}@keyframes go{to{transform:translateX(9px)}}"


def scene(body: str, css: str = MOVE, defs: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="100" height="60" viewBox="0 0 100 60" fill="none"><title>t</title>'
            f"<style>{css}</style><defs>{defs}</defs>{body}</svg>")


def bits(color: str, n: int = 5, y: float = 10) -> str:
    """`n` little paper triangles in a row."""
    return "".join(f'<path d="M{18 * k + 4} {y}H{18 * k + 18}L{18 * k + 11} {y + 14}Z" fill="{color}"/>' for k in range(n))


def outline(svg: str) -> str:
    """The shapes of a picture in the order they are drawn: i for a bitmap, G for a group that moves, p for a path ..."""
    body = re.sub(r"<(title|style|defs)\b.*?</\1>|<defs ?/>", "", svg, flags=re.S)
    return " ".join("G" if "animation" in tag or 'class="go' in tag else {"image": "i", "path": "p", "use": "u", "g": "g"}.get(name, name)
                    for tag, name in re.findall(r"(<(\w+)[^>]*>)", body) if name != "svg")


def bitmaps(svg: str) -> list:
    return [Image.open(io.BytesIO(base64.b64decode(data))) for data in re.findall(r'href="data:image/webp;base64,([^"]+)"', svg)]


def test_prerender_draws_what_never_moves_ahead_of_time() -> None:
    from art.prerender import prerender
    word = '<path class="ink" d="M20 12H60V20H20Z" fill="#fff"/>'
    svg = scene(bits("#f00") + f'<g class="go">{bits("#0f0", 1)}</g>' + bits("#00f", y=30))
    done = prerender(svg, 2)
    check("prerender: a bitmap for each stretch, below and above what moves", outline(done) == "i G p i")
    check("prerender: looks the same", difference(drawn(svg, 200), drawn(done, 200)) < 0.6)
    under, over = bitmaps(done)
    check("prerender: as sharp as asked, and no bigger than needed", all(170 <= im.width <= 178 and 26 <= im.height <= 34 for im in (under, over)))
    check("prerender: without loss", under.convert("RGBA").getpixel((14, 6)) == (255, 0, 0, 255))
    check("prerender: lettering stays an outline", outline(prerender(scene(bits("#f00") + word + '<g class="go"/>'), 2)) == "i p G")
    check("prerender: art that covers lettering still does", outline(prerender(scene(bits("#f00") + word + bits("#0f0") + '<g class="go"/>'), 2)) == "i p i G")
    check("prerender: art beside lettering goes in the same bitmap", outline(prerender(scene(bits("#f00") + word + bits("#0f0", y=40) + '<g class="go"/>'), 2)) == "i p G")
    check("prerender: a shape or two is not worth it", outline(prerender(scene(bits("#f00", 2) + '<g class="go"/>'), 2)) == "p p G")
    used = scene(bits("#f00") + '<g class="go"><use href="#dot"/></g>', defs='<path id="dot" d="M0 0H9V9Z"/><path id="gone" d="M0 0H9V9Z"/>')
    check("prerender: definitions nobody needs any more are dropped", 'id="dot"' in prerender(used, 2) and "gone" not in prerender(used, 2))


def test_prerender_also_settles_the_inside_of_what_moves() -> None:
    """A paper boat moves as one piece, so it can be one bitmap."""
    from art.prerender import prerender
    boat = scene(f'<g transform="translate(50 30) scale(.5)" fill="#0f0"><g class="go">{bits("#f00", 4, -9)}<path d="M-9 0H9V9Z"/></g></g>')
    done = prerender(boat, 4)
    check("prerender: the inside of a moving thing is one bitmap that moves", outline(done) == "g G i")
    check("prerender: colours still come from the group around it", [drawn(s, 400).getpixel((208, 124)) for s in (boat, done)] == [(0, 255, 0, 255)] * 2)
    check("prerender: no sharper than its size on the page", all(150 <= im.width <= 170 for im in bitmaps(done)))
    grows = ".go{transform:scale(.25);animation:go 1s infinite}@keyframes go{0%{transform:scale(.1)}50%{transform:scale(.5) rotate(4deg)}}"
    check("prerender: a thing that grows is as sharp as at its biggest", [170 <= im.width <= 178 for im in bitmaps(prerender(scene(f'<g class="go">{bits("#f00")}</g>', grows), 4))] == [True])
    own_middle = ".go{transform-box:fill-box;transform-origin:center;animation:go 1s infinite}@keyframes go{to{transform:rotate(9deg)}}"
    check("prerender: leaves alone what turns round its own middle", outline(prerender(scene(f'<g class="go">{bits("#f00")}</g>', own_middle), 2)) == "G p p p p p")
    snow = '<g class="go"><g id="flakes">' + '<circle cx="9" cy="9" r="2" fill="#fff"/>' * 9 + '</g><use href="#flakes" y="-60"/></g>'
    check("prerender: snow that is shown twice stays as it is", outline(prerender(scene(snow), 2)).endswith("u") and "image" not in prerender(scene(snow), 2))
    framed = scene(f'<svg x="-10" width="120" height="60" viewBox="-10 0 120 60">{bits("#f00")}{snow}</svg>')
    check("prerender: works inside a frame too", outline(prerender(framed, 2)).startswith("i G") and difference(drawn(framed, 200), drawn(prerender(framed, 2), 200)) < 0.6)


def test_prerender_keeps_apart_what_a_narrow_screen_changes() -> None:
    """A rule for narrow screens can move or hide a group; drawn into one bitmap with its neighbours it no longer could."""
    from art.prerender import prerender
    css = MOVE + "@media(max-width:600px){.more{display:none}}"
    picture = scene(bits("#f00") + f'<g class="more">{bits("#0f0", y=22)}</g>' + bits("#00f", y=34) + '<g class="go"/>', css)
    done = prerender(picture, 2)
    check("prerender: a group with a rule for narrow screens stays a group", outline(done) == "i g i i G" and has_class(done, "more") == 1)
    check("prerender: it looks the same on a wide screen", difference(drawn(picture, 200), drawn(done, 200)) < 0.6)
    check("prerender: and on a narrow one", difference(drawn(on_a_phone(picture), 200), drawn(on_a_phone(done), 200)) < 0.6)


def test_prerendered_pictures_look_the_same() -> None:
    """Drawn both ways, a picture and its prerendered self are alike to the eye. (At half the size of the page's
    pictures, to save time, but the small things in a heading at their full size; `px` is how wide.)"""
    from art import banner, cards, goodnight, headings, trail_map
    from art.prerender import prerender
    from art.theme import WINTER as T
    from content import TOOLKIT
    pictures = [("banner", banner.hero(T), 846), ("trail map", trail_map.trail_map(T, TOOLKIT), 846), ("footer, phone", goodnight.goodnight_phone(T), 480),
                ("card", card_svg("grace"), 423), ("card, phone", cards.phone_card(T, ALSO_BUILT), 480), ("heading", headings.heading(T, "Featured work", "dark", "globe"), 1692)]

    for name, svg, px in pictures:
        done = prerender(svg, px / size_of(svg)[0])
        a, b = drawn(svg, px), drawn(done, px)
        # In still art not a pixel moves; things in groups of their own can end up half a pixel to the side.
        check(f"prerender, {name}: looks the same ({difference(a, b):.2f} of 255 off)", difference(a, b) < 0.6)
        far_off = ImageChops.difference(a, b).convert("RGB").convert("L").point(lambda v: 255 if v > 60 else 0)
        check(f"prerender, {name}: no patch looks different", far_off.resize((a.width // 5, a.height // 5), Image.BOX).getextrema()[1] <= 200)
        shapes = len(re.findall(r"<(?:path|use|rect|circle|ellipse)\b", re.sub(r"<defs>.*?</defs>", "", done, flags=re.S)))
        check(f"prerender, {name}: little is left to draw for each frame ({shapes} shapes)", shapes <= 170)


def test_goodnight_rests_on_the_happy_ending() -> None:
    """With motion off, Grace waves, the snow robot she built is awake and the penguins' lantern is in sight."""
    from art.goodnight import G, PHONE, WIDE, goodnight, goodnight_phone
    from art.theme import WINTER
    for name, lay, draw in (("desktop", WIDE, goodnight), ("phone", PHONE, goodnight_phone)):
        svg = draw(WINTER)
        rules = rules_outside_keyframes(svg)
        check(f"goodnight, {name}: says thanks", "Thanks for stopping by!" in svg)
        check(f"goodnight, {name}: her free arm is up", re.search(r"\.arm-l\{transform:rotate\(1\d\d", rules) is not None)
        check(f"goodnight, {name}: she smiles", re.search(r"\.eyes-happy\{opacity:1", rules) is not None and re.search(r"\.eyes-open\{opacity:0", rules) is not None)
        check(f"goodnight, {name}: the robot's eyes are lit", has_class(svg, "lamp") >= 2 and not re.search(r"\.lamp\{[^}]*opacity:0", rules))
        lead = float(re.search(r"\.march\{transform:translate\(([-\d.]+)px", rules).group(1))
        pine, her_left = max(x + 0.33 * tall for x, _, tall in lay.pines if x < lay.w / 2), lay.grace[0] - 340 * G
        check(f"goodnight, {name}: the penguin with the lantern stands clear of the pine and of Grace", pine < lead - 40 and lead + 14 < her_left)
        check(f"goodnight, {name}: cheap to draw, no fights", group_opacity(svg) == [] and overridden(svg) == [] and "<filter" not in svg)


def test_grace_sits_in_a_bucket_when_motion_is_off():
    from art.theme import WINTER
    from art.trail_map import trail_map
    from content import TOOLKIT
    svg = trail_map(WINTER, TOOLKIT)
    x = float(re.search(r"\.rider\{transform:translate\(([-\d.]+)px", svg).group(1))
    buckets = [float(b) for b in re.findall(r'<path d="M0 0V12M[^>]*style="transform:translate\(([-\d.]+)px', svg)]
    assert len(buckets) == 8, len(buckets)
    assert min(abs(x - b) for b in buckets) < 1.5, (x, buckets)


def test_grain_is_laid_the_cheap_way():
    """Smooth sampling of the grain took a third of every frame; nearest-point sampling looks the same."""
    from art import paper
    from art.svg import Doc
    d = Doc(200, 200, "t", "d", seed=1)
    d.add(paper.grain(d, 200, 200))
    assert re.search(r"<image[^>]*image-rendering:pixelated", d.render())


def test_trail_map_has_a_sign_for_every_tool() -> None:
    from art import trail_map
    from content import TOOLKIT
    for name, layout in (("desktop", trail_map.wide_layout), ("phone", trail_map.phone_layout)):
        plan = layout(TOOLKIT)
        want = [(g, tool) for g, (_, tools) in enumerate(TOOLKIT) for tool in tools]
        check(f"trail map, {name}: one sign per tool, on its own run", sorted((s.run, s.text) for s in plan.signs) == sorted(want))
        boxes = [(s.x, s.y, s.x + s.w, s.y + s.h, s.text) for s in plan.signs + plan.gates]
        clash = [(a[4], b[4]) for i, a in enumerate(boxes) for b in boxes[i + 1:]
                 if a[0] < b[2] + 6 and b[0] < a[2] + 6 and a[1] < b[3] + 6 and b[1] < a[3] + 6]
        check(f"trail map, {name}: no two signs touch {clash}", clash == [])
        check(f"trail map, {name}: every sign is inside the picture",
              all(a >= 10 and b >= 0 and c <= plan.w - 10 and e <= plan.h - 40 for a, b, c, e, _ in boxes))


def test_turning_round_takes_a_moment() -> None:
    """Paper skiers turn by flipping over; halfway through they are as thin as paper."""
    from art.travel import facing
    frames = facing([(0, 0), (100, 50), (0, 100), (100, 150)], 12, 3.0, 27.0)
    times = [t for t, _ in frames]
    way = [tuple(map(float, re.match(r"transform:translate\((\S+)px,(\S+)px\) scale\((\S+),(\S+)\)$", css).groups())) for _, css in frames]
    check("turning: starts and ends on time, in order", times[0] == 3.0 and times[-1] == 27.0 and times == sorted(times))
    flips = [b - a for a, b, p, q in zip(times, times[1:], way, way[1:]) if p[2] != q[2]]
    check("turning: twice on this way", len(flips) == 2)
    check("turning: done in a moment", all(0 < flip <= 0.2 for flip in flips))
    check("turning: never leaves the way", all(0 <= x <= 100 and abs(sx) == sy == 1 for x, y, sx, sy in way)
          and all(a[1] < b[1] for a, b in zip(way, way[1:])))


def test_skiers_never_cover_a_word() -> None:
    """They pass in front of the signs, so the words have to stay clear of the runs. (Gates are
    in front of the skiers.)"""
    from art import trail_map
    from content import TOOLKIT
    half, tall = 17, 49                                    # a skier around the skis
    for name, layout in (("desktop", trail_map.wide_layout), ("phone", trail_map.phone_layout)):
        plan = layout(TOOLKIT)
        words = [(s.x + trail_map.PAD, s.y + 11, s.x + s.w - trail_map.PAD, s.y + 28, s.text) for s in plan.signs]
        covered = set()
        for run in plan.runs:
            for (ax, ay), (bx, by) in zip(run, run[1:]):
                for k in range(8):
                    x, y = ax + (bx - ax) * k / 8, ay + (by - ay) * k / 8
                    covered |= {text for a, b, c, e, text in words if a < x + half and x - half < c and b < y and y - tall < e}
        check(f"trail map, {name}: no skier covers {covered or 'a word'}", covered == set())


def test_trail_map_says_when_it_is_full() -> None:
    from art import trail_map
    from content import TOOLKIT
    name, tools = TOOLKIT[0]
    crowded = [(name, tools + ["Something else"] * 6)] + TOOLKIT[1:]
    long = [(name, ["A tool with a name that is far too long"] + tools[1:])] + TOOLKIT[1:]
    check("trail map: too many tools on one run", raises_value_error(lambda: trail_map.wide_layout(crowded)))
    check("trail map: a name too long for its sign", raises_value_error(lambda: trail_map.wide_layout(long)))
    check("trail map: too long for the phone, too", raises_value_error(lambda: trail_map.phone_layout(long)))


def test_trail_map_moves_and_rests_well() -> None:
    from art import trail_map
    from art.theme import WINTER as T
    from content import TOOLKIT
    for name, draw in (("desktop", trail_map.trail_map), ("phone", trail_map.trail_map_phone)):
        svg = draw(T, TOOLKIT)
        rules = rules_outside_keyframes(svg)
        skiers = set(re.findall(r'class="(ski\d+|rider)"', svg))
        check(f"trail map, {name}: there are skiers", len(skiers) >= 3)
        check(f"trail map, {name}: with motion off they stand on the map",
              all(re.search(rf"\.{s}\{{transform:translate\(", rules) for s in skiers))
        check(f"trail map, {name}: no opacity on groups, no fights, no filters",
              group_opacity(svg) == [] and overridden(svg) == [] and "<filter" not in svg)
    check("trail map: Grace's trip is a whole number of buckets long, so she always lands in one",
          abs(trail_map.TRIP / trail_map.BUCKET_SECONDS - round(trail_map.TRIP / trail_map.BUCKET_SECONDS)) < 1e-9)


def test_animated_art_has_no_filters() -> None:
    import check as checker
    moving = '<svg><style>@keyframes a{}</style><defs><filter id="f"/></defs></svg>'
    still = '<svg><defs><filter id="f"/></defs></svg>'
    plain = '<svg><style>@keyframes a{}</style></svg>'
    check("filter check: flags a filter in an animated image", checker.filters_in_animation(moving) == ["f"])
    check("filter check: allows a filter in a still image", checker.filters_in_animation(still) == [])
    check("filter check: allows animation without filters", checker.filters_in_animation(plain) == [])
    check("hero: no filters", checker.filters_in_animation(hero_svg()) == [])


def test_checker_finds_art_that_is_slow_to_draw() -> None:
    import check as checker
    heavy = scene(bits("#f00", 300))
    check("checker: hundreds of shapes in a picture that moves", any("300 shapes" in p for p in checker.check_svg(heavy)))
    check("checker: they don't matter in a picture that stands still", not any("shapes" in p for p in checker.check_svg(scene(bits("#f00", 300), css=""))))
    check("checker: definitions aren't drawn", checker.shapes_in_each_frame(scene(bits("#f00", 2), defs=bits("#0f0"))) == 2)


def test_finished_pictures_are_sharp_and_quick_to_draw() -> None:
    """What goes into the repository: still art as bitmaps, twice as many pixels as the page shows it with."""
    import check as checker
    done = build.finished("card-sentrascope.svg")
    check("finished: still art is prerendered", len(bitmaps(done)) >= 3 and checker.shapes_in_each_frame(done) < 100)
    check("finished: nothing for the checker to find", checker.check_svg(done) == [])
    page = build.page()
    for name, draw in build.artwork().items():
        img = re.search(r"<img\b[^>]*>", page[page.index(f"/{name}"):] if name.startswith("h-") else page[page.rindex("<", 0, page.index(f"/{name}")):]).group(0)
        w, h = size_of(draw())
        by = re.search(r'\b(width|height)="(\d+)(%?)"', img)
        shown = PHONE_PX if name.endswith("-phone.svg") else 846 if not by or by[3] else int(by[2]) if by[1] == "width" else int(by[2]) * w / h
        check(f"finished: {name} is at least twice as sharp as it is shown", build.density(name) * w >= (3 if name.endswith("-phone.svg") else 2) * shown - 1)


if __name__ == "__main__":
    for test in [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]:
        try:
            test()
        except Exception as e:  # a test that cannot run is a failure too
            failures.append(f"{test.__name__}: {type(e).__name__}: {e}")
    for name in failures:
        print("FAIL", name)
    print(f"{passed} passed, {len(failures)} failed")
    sys.exit(1 if failures else 0)
