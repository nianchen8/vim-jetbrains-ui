"""Shared data models for icls2vim."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


class ConversionError(Exception):
    """Raised when a scheme cannot be resolved or converted."""


@dataclass(frozen=True)
class Rgba:
    red: int
    green: int
    blue: int
    alpha: int = 255

    @property
    def hex(self) -> str:
        return f"#{self.red:02x}{self.green:02x}{self.blue:02x}"

    def blend_over(self, background: Rgba) -> Rgba | None:
        if self.alpha == 0:
            return None
        if self.alpha == 255:
            return self
        inverse = 255 - self.alpha
        return Rgba(
            round((self.red * self.alpha + background.red * inverse) / 255),
            round((self.green * self.alpha + background.green * inverse) / 255),
            round((self.blue * self.alpha + background.blue * inverse) / 255),
        )


@dataclass(frozen=True)
class TextStyle:
    foreground: Rgba | None = None
    background: Rgba | None = None
    effect_color: Rgba | None = None
    font_type: int = 0
    effect_type: int = 0


@dataclass(frozen=True)
class AttributeEntry:
    style: TextStyle | None
    base: str | None = None


@dataclass
class Scheme:
    name: str
    version: str | None
    parent: str | None
    metadata: dict[str, str]
    colors: dict[str, Rgba | None]
    attributes: dict[str, AttributeEntry]
    source: Path | None = None


@dataclass
class ConversionReport:
    source: dict[str, object]
    chain: list[str]
    counts: dict[str, int]
    output: str | None = None
    mapped_attributes: dict[str, list[str]] = field(default_factory=dict)
    mapped_colors: dict[str, list[str]] = field(default_factory=dict)
    unmapped_attributes: list[str] = field(default_factory=list)
    unmapped_colors: list[str] = field(default_factory=list)
    approximations: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, object]:
        return {
            "source": self.source,
            "chain": self.chain,
            "counts": self.counts,
            "output": self.output,
            "mapped_attributes": dict(sorted(self.mapped_attributes.items())),
            "mapped_colors": dict(sorted(self.mapped_colors.items())),
            "unmapped_attributes": sorted(self.unmapped_attributes),
            "unmapped_colors": sorted(self.unmapped_colors),
            "approximations": sorted(set(self.approximations)),
        }
