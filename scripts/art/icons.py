"""Small line icons for the link signs, drawn in a 64 x 64 box."""
from __future__ import annotations

from .svg import f


def _stroke(color: str, w: float = 3.6) -> str:
    return f'stroke="{color}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round" fill="none"'


def globe(c: str) -> str:
    return (f'<circle cx="32" cy="32" r="18" {_stroke(c)}/>'
            f'<path d="M14 32H50M32 14C25 21 25 43 32 50M32 14C39 21 39 43 32 50" {_stroke(c, 2.8)}/>')


def linkedin(c: str) -> str:
    return (f'<rect x="12" y="12" width="40" height="40" rx="8" {_stroke(c)}/>'
            f'<path d="M23 29V43M23 22V22.5M31 43V29M31 35C31 31 33.5 29 36.5 29C40 29 41.5 31 41.5 35V43" {_stroke(c, 4)}/>')


def mail(c: str) -> str:
    return (f'<rect x="10" y="17" width="44" height="31" rx="5" {_stroke(c)}/>'
            f'<path d="M12 20L32 35L52 20" {_stroke(c)}/>')


ICONS = {"web": globe, "linkedin": linkedin, "mail": mail}


def icon(name: str, color: str, x: float, y: float, size: float) -> str:
    return f'<g transform="translate({f(x)} {f(y)}) scale({f(size / 64, 4)})">{ICONS[name](color)}</g>'
