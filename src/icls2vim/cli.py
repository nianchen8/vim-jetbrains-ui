"""Command-line orchestration for icls2vim."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .api import DEFAULT_PARENT_RESOURCE, convert_file
from .mapping import DEFAULT_MAPPING_RESOURCE
from .model import ConversionError


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Convert a JetBrains editor color scheme to Vim."
    )
    parser.add_argument("source", type=Path, help="JetBrains .icls input")
    parser.add_argument(
        "--parents",
        type=Path,
        default=DEFAULT_PARENT_RESOURCE,
        help="JetBrains DefaultColorSchemesManager.xml",
    )
    parser.add_argument(
        "--mappings",
        type=Path,
        default=DEFAULT_MAPPING_RESOURCE,
        help="JetBrains-to-Vim mapping catalog",
    )
    parser.add_argument(
        "--profile",
        action="append",
        default=[],
        dest="profiles",
        help="enable an optional mapping profile (repeatable)",
    )
    parser.add_argument(
        "--no-italics",
        action="store_true",
        dest="disable_italics",
        help="disable italic font styles for terminals with clipping glyphs",
    )
    parser.add_argument(
        "-V",
        "--version",
        action="version",
        version=f"icls2vim {__version__}",
    )
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument(
        "-o",
        "--output",
        type=Path,
        help="output file (default: colors/<scheme>.vim)",
    )
    output_group.add_argument(
        "--output-dir",
        type=Path,
        help="output directory (default: colors)",
    )
    parser.add_argument("--scheme", help="source scheme name when input has several")
    parser.add_argument("--name", help="Vim colors_name")
    report_group = parser.add_mutually_exclusive_group()
    report_group.add_argument(
        "--report",
        type=Path,
        help="output JSON report (default: reports/<scheme>.json)",
    )
    report_group.add_argument(
        "--no-report",
        action="store_true",
        help="do not write a JSON report",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        report = convert_file(
            args.source,
            args.parents,
            args.output,
            output_dir=args.output_dir,
            scheme_name=args.scheme,
            output_name=args.name,
            report_path=args.report,
            write_default_report=not args.no_report,
            mapping_path=args.mappings,
            profiles=tuple(args.profiles),
            disable_italics=args.disable_italics,
        )
    except ConversionError as error:
        print(f"icls2vim: {error}", file=sys.stderr)
        return 1

    print(
        f"Converted {report.source['name']} via {' -> '.join(report.chain)} "
        f"to {report.output}"
    )
    print(
        f"attributes={report.counts['mapped_attribute_keys']}/"
        f"{report.counts['attributes']} "
        f"colors={report.counts['mapped_color_keys']}/"
        f"{report.counts['colors']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
