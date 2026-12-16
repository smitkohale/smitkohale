"""Small line icons for cards and chips, drawn in a 64 x 64 box."""
from __future__ import annotations

from .svg import Doc, f


def _stroke(color: str, w: float = 3.6) -> str:
    return f'stroke="{color}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round" fill="none"'


def shield(doc: Doc, c: str) -> str:
    return (f'<path d="M32 8L52 15V30C52 43 43 52 32 57C21 52 12 43 12 30V15Z" {_stroke(c)}/>'
            f'<path d="M23 32L30 39L42 25" {_stroke(c, 4.2)}/>')


def magnifier(doc: Doc, c: str) -> str:
    star = "M27 17L29.6 22.6L35.6 23.2L31 27.2L32.4 33.2L27 30L21.6 33.2L23 27.2L18.4 23.2L24.4 22.6Z"
    return (f'<circle cx="27" cy="26" r="16" {_stroke(c)}/><path d="M39 38L52 51" {_stroke(c, 5)}/>'
            f'<path d="{star}" fill="{c}"/>')


def globe(doc: Doc, c: str) -> str:
    doc.once("orbit", "@keyframes orbit{to{transform:rotate(360deg)}}.orbit{animation:orbit 9s linear infinite}")
    return (f'<circle cx="32" cy="32" r="17" {_stroke(c)}/>'
            f'<path d="M15 32H49M32 15C25 22 25 42 32 49M32 15C39 22 39 42 32 49" {_stroke(c, 2.6)}/>'
            f'<g transform="translate(32 32)"><g class="orbit"><g transform="translate(25 -6) rotate(30)">'
            f'<rect x="-4" y="-3" width="8" height="6" rx="1.5" fill="{c}"/>'
            f'<path d="M-10 0H-4M4 0H10" {_stroke(c, 2.6)}/></g></g></g>')


def grace_eyes(doc: Doc, c: str) -> str:
    """Grace's tray glyph: her two square eyes."""
    return (f'<rect x="12" y="16" width="15" height="25" rx="4" fill="{c}"/>'
            f'<rect x="37" y="16" width="15" height="25" rx="4" fill="{c}"/>'
            f'<rect x="17.5" y="24" width="4.5" height="12" rx="1.5" fill="#1a1327"/>'
            f'<rect x="42.5" y="24" width="4.5" height="12" rx="1.5" fill="#1a1327"/>'
            f'<path d="M14 50H22M18 46V54M42 50H50M46 46V54" {_stroke(c, 3)}/>')


def block_print(doc: Doc, c: str) -> str:
    """A carved printing block motif for Fern & Fable."""
    return (f'<rect x="10" y="10" width="44" height="44" rx="6" {_stroke(c)}/>'
            f'<path d="M32 18C38 24 38 30 32 36C26 30 26 24 32 18ZM32 36V46M32 40C36 38 40 38 44 40M32 40C28 38 24 38 20 40" {_stroke(c, 2.8)}/>')


def globe_link(doc: Doc, c: str) -> str:
    return (f'<circle cx="32" cy="32" r="18" {_stroke(c)}/>'
            f'<path d="M14 32H50M32 14C25 21 25 43 32 50M32 14C39 21 39 43 32 50" {_stroke(c, 2.8)}/>')


def linkedin(doc: Doc, c: str) -> str:
    return (f'<rect x="12" y="12" width="40" height="40" rx="8" {_stroke(c)}/>'
            f'<path d="M23 29V43M23 22V22.5M31 43V29M31 35C31 31 33.5 29 36.5 29C40 29 41.5 31 41.5 35V43" {_stroke(c, 4)}/>')


def mail(doc: Doc, c: str) -> str:
    return (f'<rect x="10" y="17" width="44" height="31" rx="5" {_stroke(c)}/>'
            f'<path d="M12 20L32 35L52 20" {_stroke(c)}/>')


ICONS = {"shield": shield, "magnifier": magnifier, "globe": globe, "grace": grace_eyes,
         "block": block_print, "web": globe_link, "linkedin": linkedin, "mail": mail}


def icon(doc: Doc, name: str, color: str, x: float, y: float, size: float) -> str:
    s = size / 64
    return f'<g transform="translate({f(x)} {f(y)}) scale({f(s, 4)})">{ICONS[name](doc, color)}</g>'
