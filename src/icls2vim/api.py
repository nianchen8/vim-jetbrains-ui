"""High-level conversion API."""

from __future__ import annotations

import json
from pathlib import Path

from .mapping import DEFAULT_MAPPING_RESOURCE, load_mappings
from .model import ConversionReport, Scheme
from .render import make_vim_name, render_theme
from .schemes import load_schemes, parse_attribute_overlay, resolve_chain


PACKAGE_ROOT = Path(__file__).resolve().parent
DEFAULT_PARENT_RESOURCE = PACKAGE_ROOT / "data" / "DefaultColorSchemesManager.xml"
DEFAULT_OVERLAYS = (
    (PACKAGE_ROOT / "data" / "MarkdownDarcula.xml", "Darcula"),
)


def apply_bundled_overlays(index: dict[str, Scheme]) -> None:
    for overlay_path, target_name in DEFAULT_OVERLAYS:
        target = index.get(target_name)
        if target is None:
            continue
        target.attributes.update(parse_attribute_overlay(overlay_path))


def display_path(path: Path) -> str:
    """Prefer a portable path relative to the current working directory."""
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def convert_file(
    source: Path,
    parents: Path = DEFAULT_PARENT_RESOURCE,
    output: Path | None = None,
    *,
    output_dir: Path | None = None,
    scheme_name: str | None = None,
    output_name: str | None = None,
    report_path: Path | None = None,
    write_default_report: bool = False,
    mapping_path: Path = DEFAULT_MAPPING_RESOURCE,
    profiles: tuple[str, ...] = (),
    disable_italics: bool = False,
) -> ConversionReport:
    selected, index = load_schemes(source, parents, scheme_name)
    apply_bundled_overlays(index)
    chain = resolve_chain(selected, index)
    catalog = load_mappings(mapping_path, profiles)
    vim_name = make_vim_name(output_name or selected.name)
    theme, report = render_theme(
        selected,
        chain,
        catalog,
        vim_name,
        disable_italics=disable_italics,
    )

    output_path = output or (
        (output_dir or Path.cwd() / "colors") / f"{vim_name}.vim"
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(theme, encoding="utf-8")
    report.output = display_path(output_path)

    if report_path is None and write_default_report:
        report_path = Path.cwd() / "reports" / f"{vim_name}.json"
    if report_path:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(
            json.dumps(report.as_dict(), indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    return report
