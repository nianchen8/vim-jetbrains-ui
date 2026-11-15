"""JetBrains scheme loading, inheritance and key lookup."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable

from .colors import parse_color
from .model import (
    AttributeEntry,
    ConversionError,
    Rgba,
    Scheme,
    TextStyle,
)


def parse_int(value: str | None, default: int = 0) -> int:
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def parse_text_style(value_node: ET.Element) -> TextStyle:
    values = {
        (option.get("name") or "").lower(): option.get("value")
        for option in value_node.findall("./option")
        if option.get("name")
    }
    return TextStyle(
        foreground=parse_color(values.get("foreground")),
        background=parse_color(values.get("background")),
        effect_color=parse_color(values.get("effect_color")),
        font_type=parse_int(values.get("font_type")),
        effect_type=parse_int(values.get("effect_type")),
    )


def parse_attribute_entry(option: ET.Element) -> tuple[str, AttributeEntry] | None:
    name = option.get("name")
    if not name:
        return None
    value_node = option.find("./value")
    return name, AttributeEntry(
        style=parse_text_style(value_node) if value_node is not None else None,
        base=option.get("baseAttributes") or None,
    )


def parse_scheme_element(node: ET.Element, source: Path | None = None) -> Scheme:
    metadata: dict[str, str] = {}
    for prop in node.findall("./metaInfo/property"):
        name = prop.get("name")
        value = prop.get("value")
        if name and value is None:
            value = (prop.text or "").strip()
        if name and value is not None:
            metadata[name] = value

    colors: dict[str, Rgba | None] = {}
    for option in node.findall("./colors/option"):
        name = option.get("name")
        if name:
            colors[name] = parse_color(option.get("value"))

    attributes: dict[str, AttributeEntry] = {}
    for option in node.findall("./attributes/option"):
        parsed = parse_attribute_entry(option)
        if parsed is not None:
            attributes[parsed[0]] = parsed[1]

    return Scheme(
        name=node.get("name") or (source.stem if source else "Imported Scheme"),
        version=node.get("version"),
        parent=node.get("parent_scheme") or None,
        metadata=metadata,
        colors=colors,
        attributes=attributes,
        source=source,
    )


def parse_scheme_file(path: Path) -> list[Scheme]:
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as error:
        raise ConversionError(f"cannot parse {path}: {error}") from error

    if root.tag == "scheme":
        return [parse_scheme_element(root, path)]
    if root.tag == "component":
        schemes = [
            parse_scheme_element(node, path) for node in root.findall("./scheme")
        ]
        if schemes:
            return schemes
    raise ConversionError(f"{path} does not contain a JetBrains color scheme")


def parse_attribute_overlay(path: Path) -> dict[str, AttributeEntry]:
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as error:
        raise ConversionError(f"cannot parse attribute overlay {path}: {error}") from error

    if root.tag != "list":
        raise ConversionError(f"{path} is not an attribute overlay")

    attributes: dict[str, AttributeEntry] = {}
    for option in root.findall("./option"):
        parsed = parse_attribute_entry(option)
        if parsed is not None:
            attributes[parsed[0]] = parsed[1]
    return attributes


def load_schemes(
    source_path: Path,
    parent_path: Path,
    source_name: str | None = None,
) -> tuple[Scheme, dict[str, Scheme]]:
    source_schemes = parse_scheme_file(source_path)
    if source_name:
        matches = [scheme for scheme in source_schemes if scheme.name == source_name]
        if not matches:
            raise ConversionError(f"source scheme {source_name!r} was not found")
        selected = matches[0]
    elif len(source_schemes) == 1:
        selected = source_schemes[0]
    else:
        raise ConversionError(
            f"{source_path} contains multiple schemes; select one with --scheme"
        )

    index: dict[str, Scheme] = {}
    for scheme in parse_scheme_file(parent_path):
        index[scheme.name] = scheme
    index[selected.name] = selected
    return selected, index


def resolve_chain(selected: Scheme, index: dict[str, Scheme]) -> list[Scheme]:
    chain: list[Scheme] = []
    seen: set[str] = set()
    current = selected
    while True:
        if current.name in seen:
            names = " -> ".join([item.name for item in chain] + [current.name])
            raise ConversionError(f"cyclic scheme inheritance: {names}")
        seen.add(current.name)
        chain.append(current)
        if not current.parent:
            break
        parent = index.get(current.parent)
        if parent is None:
            raise ConversionError(
                f"scheme {current.name!r} requires missing parent {current.parent!r}"
            )
        current = parent
    chain.reverse()
    return chain


def lookup_attribute(
    chain: Iterable[Scheme],
    key: str,
    seen: frozenset[str] = frozenset(),
) -> tuple[TextStyle, str] | None:
    if key in seen:
        return None
    schemes = list(chain)
    for scheme in reversed(schemes):
        entry = scheme.attributes.get(key)
        if entry is None:
            continue
        if entry.style is not None:
            return entry.style, scheme.name
        if entry.base:
            inherited = lookup_attribute(schemes, entry.base, seen | {key})
            if inherited is not None:
                return inherited
    return None


def lookup_color(chain: Iterable[Scheme], key: str) -> tuple[Rgba, str] | None:
    schemes = list(chain)
    for scheme in reversed(schemes):
        color = scheme.colors.get(key)
        if color is not None:
            return color, scheme.name
    return None
