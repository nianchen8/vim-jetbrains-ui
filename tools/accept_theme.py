#!/usr/bin/env python3
"""Run headless visual acceptance against a real Vim configuration."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class TokenExpectation:
    label: str
    filetype: str
    line: int
    column: int
    group: str
    foreground: str
    background: str = ""
    cterm_foreground: str = ""
    cterm_background: str = ""
    style: tuple[str, ...] = ()


@dataclass(frozen=True)
class SemanticCase:
    label: str
    filename: str
    lines: tuple[str, ...]
    line: int
    column: int
    highlight: str
    compatible_highlights: tuple[str, ...] = ()


FIXTURES = {
    "cpp": (
        "#include <vector>",
        "",
        "struct Point {",
        "    int x;",
        "    int y;",
        "};",
        "",
        "int main() {",
        "    bool enabled = true;",
        "    auto value = 1;",
        "    wchar_t letter = L'x';",
        "    size_t count = 0;",
        "    std::vector<int> numbers;",
        "    Point point;",
        "    point.x = 1;",
        "    return 0;",
        "}",
    ),
    "c": (
        "#include <stdio.h>",
        "",
        "int main() {",
        "    size_t count = 0;",
        "    FILE *stream = NULL;",
        "    return 0;",
        "}",
    ),
    "python": (
        "from dataclasses import dataclass",
        "",
        "@dataclass(frozen=True)",
        "class User:",
        "    name: str",
        "    age: int",
        "",
        "def fetch(value: int) -> dict[str, int]:",
        "    match value:",
        "        case True:",
        "            print(None)",
        "        case _:",
        '            raise ValueError("missing")',
        "",
        "type Alias = int",
        "lazy from module import value",
    ),
    "markdown": (
        "# Heading",
        "`code`",
        "> quote",
        "[link](https://example.com)",
    ),
}


TOKENS = (
    TokenExpectation("cpp.int", "cpp", 4, 5, "cBuiltinType", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("cpp.bool", "cpp", 9, 5, "cppBuiltinType", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("cpp.auto", "cpp", 10, 5, "cppBuiltinType", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("cpp.wchar_t", "cpp", 11, 5, "cppType", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("cpp.size_t", "cpp", 12, 5, "cType", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("cpp.std", "cpp", 13, 5, "cppSTLnamespace", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("cpp.vector", "cpp", 13, 10, "cppSTLtype", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("cpp.template_int", "cpp", 13, 17, "cBuiltinType", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("cpp.struct", "cpp", 3, 1, "cStructure", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("cpp.type_name", "cpp", 3, 8, "cTypeName", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("cpp.member", "cpp", 15, 11, "cStructMember", "#c77dbb", cterm_foreground="175"),
    TokenExpectation("cpp.function", "cpp", 8, 5, "cUserFunction", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("c.int", "c", 3, 1, "cBuiltinType", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("c.main", "c", 3, 5, "cUserFunction", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("c.size_t", "c", 4, 5, "cType", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("c.FILE", "c", 5, 5, "cType", "#bcbec4", cterm_foreground="250"),
    TokenExpectation(
        "c.NULL",
        "c",
        5,
        20,
        "cConstant",
        "#c77dbb",
        cterm_foreground="175",
    ),
    TokenExpectation(
        "python.decorator",
        "python",
        3,
        2,
        "pythonDecoratorName",
        "#bbb529",
        cterm_foreground="142",
        style=("underline",),
    ),
    TokenExpectation("python.class_keyword", "python", 4, 1, "pythonStatement", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("python.class_name", "python", 4, 7, "pythonClass", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("python.str", "python", 5, 11, "pythonBuiltinType", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("python.int", "python", 6, 10, "pythonBuiltinType", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("python.function", "python", 8, 5, "pythonFunction", "#56a8f5", cterm_foreground="75"),
    TokenExpectation("python.dict", "python", 8, 26, "pythonBuiltinType", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("python.match", "python", 9, 5, "pythonConditional", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("python.case", "python", 10, 9, "pythonConditional", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("python.True", "python", 10, 14, "pythonBoolean", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("python.print", "python", 11, 13, "pythonBuiltinFunc", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("python.None", "python", 11, 19, "pythonNone", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation("python.exception", "python", 13, 19, "pythonExceptions", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("python.type_alias", "python", 15, 6, "pythonType", "#bcbec4", cterm_foreground="250"),
    TokenExpectation("python.lazy", "python", 16, 1, "pythonInclude", "#cf8e6d", cterm_foreground="173"),
    TokenExpectation(
        "markdown.heading",
        "markdown",
        1,
        3,
        "markdownH1",
        "#bbbbbb",
        "#3c3f41",
        cterm_foreground="250",
        cterm_background="237",
    ),
    TokenExpectation(
        "markdown.code",
        "markdown",
        2,
        2,
        "markdownCode",
        "#a9b7c6",
        "#3c3d3d",
        cterm_foreground="146",
        cterm_background="237",
    ),
    TokenExpectation(
        "markdown.quote",
        "markdown",
        3,
        1,
        "markdownBlockquote",
        "",
        "#3c3d3d",
        cterm_background="237",
    ),
    TokenExpectation(
        "markdown.link",
        "markdown",
        4,
        2,
        "markdownLinkText",
        "#56a8f5",
        cterm_foreground="75",
        style=("underline",),
    ),
)


CPP_SEMANTIC_LINES = (
    "struct Point {",
    "    int x;",
    "};",
    "",
    "int add(int lhs, int rhs) {",
    "    return lhs + rhs;",
    "}",
    "",
    "int main() {",
    "    Point point;",
    "    point.x = 1;",
    "    return add(point.x, 2);",
    "}",
)

PYTHON_SEMANTIC_LINES = (
    "class User:",
    "    def __init__(self, name: str):",
    "        self.name: str = name",
    "",
    "def greet(user: User, times: int) -> str:",
    "    value = user.name",
    "    return value * times",
    "",
    'user = User("Ada")',
    "print(greet(user, 2))",
)


SEMANTIC_CASES = (
    SemanticCase(
        "coc.cpp.class",
        "semantic.cpp",
        CPP_SEMANTIC_LINES,
        1,
        8,
        "CocSemTypeClass",
    ),
    SemanticCase(
        "coc.cpp.function_declaration",
        "semantic.cpp",
        CPP_SEMANTIC_LINES,
        5,
        5,
        "CocSemTypeModFunctionDeclaration",
        compatible_highlights=(
            "CocSemTypeModFunctionDeclarationDefinitionGlobalScope",
        ),
    ),
    SemanticCase(
        "coc.cpp.property",
        "semantic.cpp",
        CPP_SEMANTIC_LINES,
        11,
        11,
        "CocSemTypeProperty",
    ),
    SemanticCase(
        "coc.cpp.function_call",
        "semantic.cpp",
        CPP_SEMANTIC_LINES,
        12,
        12,
        "CocSemTypeModFunctionGlobalScope",
    ),
    SemanticCase(
        "coc.python.class",
        "semantic.py",
        PYTHON_SEMANTIC_LINES,
        1,
        7,
        "CocSemTypeClass",
    ),
    SemanticCase(
        "coc.python.method",
        "semantic.py",
        PYTHON_SEMANTIC_LINES,
        2,
        9,
        "CocSemTypeModMethodDeclaration",
        compatible_highlights=(
            "CocSemTypeModMethodDeclarationClassMember",
        ),
    ),
    SemanticCase(
        "coc.python.function",
        "semantic.py",
        PYTHON_SEMANTIC_LINES,
        5,
        5,
        "CocSemTypeModFunctionDeclaration",
    ),
    SemanticCase(
        "coc.python.type_annotation",
        "semantic.py",
        PYTHON_SEMANTIC_LINES,
        2,
        30,
        "CocSemTypeModClassDefaultLibrary",
        compatible_highlights=(
            "CocSemTypeModClassDefaultLibraryBuiltin",
        ),
    ),
    SemanticCase(
        "coc.python.call",
        "semantic.py",
        PYTHON_SEMANTIC_LINES,
        10,
        1,
        "CocSemTypeModFunctionDefaultLibrary",
        compatible_highlights=(
            "CocSemTypeModFunctionDefaultLibraryBuiltin",
        ),
    ),
)

BASEDPYRIGHT_PROVIDERS = (
    "callHierarchy",
    "codeAction",
    "declaration",
    "definition",
    "documentHighlight",
    "documentSymbol",
    "hover",
    "implementation",
    "inlayHint",
    "reference",
    "rename",
    "semanticTokens",
    "signature",
    "typeDefinition",
    "workspaceSymbols",
)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run headless Vim token acceptance for icls2vim."
    )
    parser.add_argument(
        "--vimrc",
        default=str(Path.home() / ".vimrc"),
        help="Vim configuration to test",
    )
    parser.add_argument(
        "--colorscheme",
        default="islands-dark",
        help="expected automatically loaded colorscheme",
    )
    parser.add_argument(
        "--profile",
        action="append",
        dest="profiles",
        default=None,
        help="required icls2vim profile (repeatable)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="print every accepted token",
    )
    parser.add_argument(
        "--semantic",
        action="store_true",
        help="also wait for Coc and verify clangd/Basedpyright semantic tokens",
    )
    return parser.parse_args(argv)


def vim_string(value: str) -> str:
    return json.dumps(value)


def build_script(
    root: Path,
    colorscheme: str,
) -> str:
    fixture_paths = {}
    for filetype, lines in FIXTURES.items():
        suffix = ".py" if filetype == "python" else f".{filetype}"
        path = root / f"sample{suffix}"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        fixture_paths[filetype] = path

    rows_path = root / "rows.txt"
    meta_path = root / "meta.json"
    generated_dir = root / "generated"
    script = [
        "set nocompatible",
        "set termguicolors",
        "let s:rows = []",
        "function! Capture(label, line, col) abort",
        "  let id = synID(a:line, a:col, 1)",
        "  let trans = synIDtrans(id)",
        "  let style = []",
        "  for attr in ['bold', 'italic', 'underline', 'undercurl', 'strikethrough']",
        "    if synIDattr(trans, attr) ==# '1'",
        "      call add(style, attr)",
        "    endif",
        "  endfor",
        "  call add(s:rows, join([a:label,",
        "        \\ synIDattr(id, 'name'),",
        "        \\ synIDattr(trans, 'fg#', 'gui'),",
        "        \\ synIDattr(trans, 'bg#', 'gui'),",
        "        \\ synIDattr(trans, 'fg', 'cterm'),",
        "        \\ synIDattr(trans, 'bg', 'cterm'),",
        "        \\ join(style, ',')], '|'))",
        "endfunction",
    ]
    for filetype in FIXTURES:
        script.extend(
            [
                f"execute 'edit ' . fnameescape({vim_string(str(fixture_paths[filetype]))})",
                "syntax sync fromstart",
            ]
        )
        for token in TOKENS:
            if token.filetype == filetype:
                script.append(
                    f"call Capture({vim_string(token.label)}, {token.line}, {token.column})"
                )

    script.extend(
        [
            f"let g:icls2vim_colors_dir = {vim_string(str(generated_dir))}",
            "execute 'ICls2Vim ' . fnameescape("
            + vim_string(str(REPO_ROOT / "samples" / "Islands_Dark.icls"))
            + ")",
            f"call writefile(s:rows, {vim_string(str(rows_path))})",
            "call writefile([json_encode({",
            "      \\ 'colors_name': get(g:, 'colors_name', ''),",
            "      \\ 'profiles': get(g:, 'icls2vim_profiles', []),",
            "      \\ 'command': exists(':ICls2Vim'),",
            "      \\ })], " + vim_string(str(meta_path)) + ")",
            "qa!",
        ]
    )
    return "\n".join(script) + "\n"


def actual_tokens(path: Path) -> dict[str, tuple[str, ...]]:
    rows = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        label, group, fg, bg, cterm_fg, cterm_bg, style = line.split("|")
        rows[label] = (
            group,
            fg,
            bg,
            cterm_fg,
            cterm_bg,
            tuple(style.split(",")) if style else (),
        )
    return rows


def expected_token(token: TokenExpectation) -> tuple[object, ...]:
    return (
        token.group,
        token.foreground,
        token.background,
        token.cterm_foreground,
        token.cterm_background,
        token.style,
    )


def semantic_failures(
    vim: str,
    vimrc: Path,
    root: Path,
    timeout_ms: int = 15000,
) -> list[str]:
    failures = []
    by_filename = {}
    for case in SEMANTIC_CASES:
        by_filename.setdefault(case.filename, []).append(case)

    for filename, cases in by_filename.items():
        path = root / filename
        path.write_text(
            "\n".join(cases[0].lines) + "\n",
            encoding="utf-8",
        )
        result = root / f"{filename}.semantic.txt"
        checks = [
            [case.label, case.line, case.column, case.highlight]
            for case in cases
        ]
        script = root / f"{filename}.semantic.vim"
        script.write_text(
            "\n".join(
                [
                    "function! Finish(timer) abort",
                    "  let rows = []",
                    "  call add(rows, 'initialized|' . get(g:, "
                    "'coc_service_initialized', 0))",
                    "  try",
                    "    call add(rows, 'provider|' . CocHasProvider("
                    "'semanticTokens'))",
                    "  catch",
                    "    call add(rows, 'error|' . v:exception)",
                    "  endtry",
                    *(
                        [
                            "  for name in " + json.dumps(BASEDPYRIGHT_PROVIDERS),
                            "    try",
                            "      call add(rows, 'provider.' . name . '|' . "
                            "CocHasProvider(name))",
                            "    catch",
                            "      call add(rows, 'error|' . v:exception)",
                            "    endtry",
                            "  endfor",
                        ]
                        if filename == "semantic.py"
                        else []
                    ),
                    "  for check in " + json.dumps(checks),
                    "    let highlights = []",
                    "    for prop in prop_list(check[1])",
                    "      let length = get(prop, 'length', 0)",
                    "      if length > 0",
                    "            \\ && check[2] >= get(prop, 'col', 0)",
                    "            \\ && check[2] < get(prop, 'col', 0) + length",
                    "        let type = get(prop, 'type', '')",
                    "        let prop_type = prop_type_get(type)",
                    "        let highlight = get(prop_type, 'highlight', '')",
                    "        if !empty(highlight)",
                    "          call add(highlights, highlight)",
                    "        endif",
                    "      endif",
                    "    endfor",
                    "    call add(rows, join([check[0], join(highlights, ',')], '|'))",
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
            failures.append(f"{filename}|semantic timeout")
            continue
        if completed.returncode:
            failures.append(
                f"{filename}|semantic Vim exit|{completed.returncode}"
            )
            continue

        rows = {}
        for row in result.read_text(encoding="utf-8").splitlines():
            label, value = row.split("|", 1)
            rows[label] = value
        if rows.get("initialized") != "1":
            failures.append(f"{filename}|Coc not initialized")
            continue
        if rows.get("provider") != "v:true":
            failures.append(f"{filename}|semanticTokens provider missing")
            continue
        if "error" in rows:
            failures.append(f"{filename}|semantic error|{rows['error']}")
            continue
        if filename == "semantic.py":
            for provider in BASEDPYRIGHT_PROVIDERS:
                if rows.get(f"provider.{provider}") != "v:true":
                    failures.append(f"{filename}|provider missing|{provider}")
        for case in cases:
            highlights = rows.get(case.label, "").split(",")
            expected = (case.highlight, *case.compatible_highlights)
            if not any(highlight in highlights for highlight in expected):
                failures.append(
                    f"{case.label}|expected|{' or '.join(expected)}"
                    f"|got|{','.join(highlights)}"
                )
    return failures


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    vimrc = Path(args.vimrc)
    if vimrc != Path("NONE") and not vimrc.is_file():
        print(f"accept: Vim configuration not found: {vimrc}", file=sys.stderr)
        return 2

    vim = shutil.which("vim")
    if vim is None:
        print("accept: Vim is required", file=sys.stderr)
        return 2

    required_profiles = tuple(
        args.profiles
        if args.profiles is not None
        else ("vim-cpp-modern", "python-enhanced", "semantic-coc")
    )
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        script = root / "accept.vim"
        script.write_text(
            build_script(root, args.colorscheme),
            encoding="utf-8",
        )
        completed = subprocess.run(
            [
                vim,
                "-Nu",
                str(vimrc),
                "-i",
                "NONE",
                "-n",
                "-X",
                "-es",
                "-S",
                str(script),
            ],
            cwd=root,
            capture_output=True,
            text=True,
        )
        if completed.returncode:
            if completed.stdout:
                print(completed.stdout, end="", file=sys.stderr)
            if completed.stderr:
                print(completed.stderr, end="", file=sys.stderr)
            print(
                f"accept: Vim exited with status {completed.returncode}",
                file=sys.stderr,
            )
            return 1

        meta = json.loads((root / "meta.json").read_text(encoding="utf-8"))
        failures = []
        if meta["colors_name"] != args.colorscheme:
            failures.append(
                f"startup|expected|{args.colorscheme}|got|{meta['colors_name']}"
            )
        missing_profiles = set(required_profiles) - set(meta["profiles"])
        if missing_profiles:
            failures.append(
                "profiles|missing|" + ",".join(sorted(missing_profiles))
            )
        if meta["command"] != 2:
            failures.append("ICls2Vim|missing")

        actual = actual_tokens(root / "rows.txt")
        for token in TOKENS:
            got = actual.get(token.label, ())
            expected = expected_token(token)
            if got != expected:
                failures.append(
                    f"{token.label}|expected|{'|'.join(map(str, expected))}"
                    f"|got|{'|'.join(map(str, got))}"
                )
            elif args.verbose:
                print(f"PASS {token.label}: {got}")

        generated = root / "generated" / f"{args.colorscheme}.vim"
        if not generated.is_file() or generated.stat().st_size == 0:
            failures.append(f"generated theme|missing|{generated.name}")

        semantic_count = 0
        if args.semantic and not failures:
            semantic_failures_result = semantic_failures(
                vim,
                vimrc,
                root,
            )
            failures.extend(semantic_failures_result)
            semantic_count = len(SEMANTIC_CASES)

        if failures:
            for failure in failures:
                print(f"FAIL {failure}")
            print(f"accept: {len(failures)} failure(s)")
            return 1

    suffix = f", {semantic_count} semantic tokens" if args.semantic else ""
    print(f"accept: PASS ({len(TOKENS)} tokens{suffix}, startup, profiles and ICls2Vim)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
