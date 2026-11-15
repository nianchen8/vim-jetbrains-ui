"""JetBrains color parsing and terminal color approximation."""

from __future__ import annotations

import re
import sys

from .model import Rgba


def parse_color(value: str | None) -> Rgba | None:
    if value is None:
        return None
    candidate = value.strip().lstrip("#")
    if not candidate or not re.fullmatch(r"[0-9a-fA-F]+", candidate):
        return None

    # JetBrains treats values shorter than six digits as integers, not CSS shorthand.
    if len(candidate) < 6:
        candidate = candidate.zfill(6)
    if len(candidate) == 6:
        return Rgba(
            int(candidate[0:2], 16),
            int(candidate[2:4], 16),
            int(candidate[4:6], 16),
        )
    if len(candidate) == 8:
        return Rgba(
            int(candidate[0:2], 16),
            int(candidate[2:4], 16),
            int(candidate[4:6], 16),
            int(candidate[6:8], 16),
        )
    return None


def color_luminance(color: Rgba) -> float:
    def linearize(channel: int) -> float:
        value = channel / 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4

    return (
        0.2126 * linearize(color.red)
        + 0.7152 * linearize(color.green)
        + 0.0722 * linearize(color.blue)
    )


def xterm_palette() -> list[Rgba]:
    values = [0, 95, 135, 175, 215, 255]
    palette = [
        Rgba(red, green, blue)
        for red in values
        for green in values
        for blue in values
    ]
    palette.extend(Rgba(value, value, value) for value in range(8, 248, 10))
    return palette


XTERM_PALETTE = xterm_palette()


def nearest_xterm(color: Rgba) -> int:
    best_index = 16
    best_distance = sys.maxsize
    for offset, candidate in enumerate(XTERM_PALETTE):
        distance = (
            (color.red - candidate.red) ** 2
            + (color.green - candidate.green) ** 2
            + (color.blue - candidate.blue) ** 2
        )
        if distance < best_distance:
            best_index = 16 + offset
            best_distance = distance
    return best_index


def solid(color: Rgba | None, background: Rgba) -> Rgba | None:
    if color is None:
        return None
    return color.blend_over(background)
