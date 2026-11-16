#!/usr/bin/env python3
"""Audit real Coc semantic-token groups against the semantic-coc profile."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MAPPING = REPO_ROOT / "src" / "icls2vim" / "data" / "mappings.json"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit semantic token groups emitted by Coc."
    )
    parser.add_argument("paths", nargs="+", type=Path, help="source files to audit")
    parser.add_argument(
        "--vimrc",
        default=str(Path.home() / ".vimrc"),
        help="Vim configuration used for Coc",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="workspace root passed to Vim",
    )
    parser.add_argument(
        "--mappings",
        type=Path,
        default=DEFAULT_MAPPING,
        help="mapping catalog with the semantic-coc profile",
    )
    parser.add_argument(
        "--timeout-ms",
        type=int,
        default=20000,
        help="time to wait for Coc semantic tokens",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="print every observed mapped group",
    )
    return parser.parse_args(argv)


def load_mapped_groups(path: Path) -> set[str]:
    data = json.loads(path.read_text(encoding="utf-8"))
    profile = data.get("profiles", {}).get("semantic-coc")
    if profile is None:
        raise ValueError(f"semantic-coc profile not found in {path}")
    return set(profile.get("group_links", {})) | set(
        profile.get("ignored_groups", [])
    )


def audit_file(
    vim: str,
    vimrc: Path,
    root: Path,
    path: Path,
    timeout_ms: int,
) -> tuple[Counter[str], str | None]:
    with tempfile.TemporaryDirectory() as temporary:
        work = Path(temporary)
        result = work / "groups.txt"
        script = work / "audit.vim"
        script.write_text(
            "\n".join(
                [
                    "function! Finish(timer) abort",
                    "  let rows = []",
                    "  if !get(g:, 'coc_service_initialized', 0)",
                    "    call add(rows, 'error|Coc not initialized')",
                    f"    call writefile(rows, {json.dumps(str(result))})",
                    "    qa!",
                    "  endif",
                    "  try",
                    "    if !CocHasProvider('semanticTokens')",
                    "      call add(rows, 'error|semanticTokens provider missing')",
                    "    endif",
                    "  catch",
                    "    call add(rows, 'error|' . v:exception)",
                    "  endtry",
                    "  for lnum in range(1, line('$'))",
                    "    for prop in prop_list(lnum)",
                    "      let type = get(prop, 'type', '')",
                    "      let prop_type = prop_type_get(type)",
                    "      let highlight = get(prop_type, 'highlight', '')",
                    "      if highlight =~# '^CocSem'",
                    "        call add(rows, 'group|' . highlight)",
                    "      endif",
                    "    endfor",
                    "  endfor",
                    f"  call writefile(rows, {json.dumps(str(result))})",
                    "  qa!",
                    "endfunction",
                    f"call timer_start({timeout_ms}, 'Finish')",
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        try:
            completed = subprocess.run(
                [
                    vim,
                    "--not-a-term",
                    "-Nu",
                    str(vimrc),
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-S",
                    str(script),
                    str(path),
                ],
                cwd=root,
                capture_output=True,
                text=True,
                timeout=(timeout_ms / 1000) + 10,
            )
        except subprocess.TimeoutExpired:
            return Counter(), "audit timed out"
        if completed.returncode:
            return Counter(), f"Vim exited with status {completed.returncode}"

        rows = result.read_text(encoding="utf-8").splitlines()
        errors = [
            row.split("|", 1)[1]
            for row in rows
            if row.startswith("error|")
        ]
        if errors:
            return Counter(), "; ".join(errors)
        groups = Counter(
            row.split("|", 1)[1]
            for row in rows
            if row.startswith("group|")
        )
        if not groups:
            return Counter(), "no CocSem semantic groups observed"
        return groups, None


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    vim = shutil.which("vim")
    if vim is None:
        print("audit: Vim is required", file=sys.stderr)
        return 2
    vimrc = Path(args.vimrc)
    if not vimrc.is_file():
        print(f"audit: Vim configuration not found: {vimrc}", file=sys.stderr)
        return 2
    root = args.root.resolve()
    if not root.is_dir():
        print(f"audit: workspace root not found: {root}", file=sys.stderr)
        return 2

    try:
        mapped = load_mapped_groups(args.mappings)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(f"audit: {error}", file=sys.stderr)
        return 2

    failed = False
    for requested in args.paths:
        path = requested.resolve()
        if not path.is_file():
            print(f"FAIL {path}: file not found")
            failed = True
            continue
        groups, error = audit_file(
            vim,
            vimrc,
            root,
            path,
            args.timeout_ms,
        )
        if error:
            print(f"FAIL {path}: {error}")
            failed = True
            continue

        observed = set(groups)
        unmapped = sorted(observed - mapped)
        print(
            f"{path}: observed={len(observed)} "
            f"mapped={len(observed & mapped)} unmapped={len(unmapped)}"
        )
        if args.verbose:
            for group in sorted(observed & mapped):
                print(f"  PASS {group} x{groups[group]}")
        for group in unmapped:
            print(f"  UNMAPPED {group} x{groups[group]}")
        failed = failed or bool(unmapped)

    if failed:
        print("audit: FAILED")
        return 1
    print("audit: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
