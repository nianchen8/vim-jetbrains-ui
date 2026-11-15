# icls2vim

Convert a JetBrains `.icls` editor color scheme and its parent schemes into a
standalone Vim color scheme.

The converter handles data only. It does not install a Vim runtime plugin,
change terminal colors, configure editor behavior, or modify a user's Vim
configuration.

## Inputs

- A single JetBrains `.icls` scheme
- `DefaultColorSchemesManager.xml` containing the required parent schemes

The recorded `Islands Dark` sample uses:

```text
Default -> Darcula -> Islands Dark
```

Source provenance and checksums are documented in
[`resources/README.md`](resources/README.md). The supported conversion surface
and known incompatibilities are documented in
[`resources/COMPATIBILITY.md`](resources/COMPATIBILITY.md).

The JetBrains-to-Vim mapping catalog is external data:

```text
src/icls2vim/data/mappings.json
```

## Install

With uv as a global tool:

```bash
uv tool install --editable .
```

For development, `uv run` exposes the same command without installing it:

```bash
uv run icls2vim samples/Islands_Dark.icls
```

## Usage

```bash
icls2vim samples/Islands_Dark.icls
```

By default this writes:

```text
colors/islands-dark.vim
reports/islands-dark.json
```

Use `-o/--output` and `--report` to override the destinations, or
`--no-report` to omit the JSON report.

Use `--mappings` to select an alternate external mapping catalog.

The parent resource defaults to:

```text
src/icls2vim/data/DefaultColorSchemesManager.xml
```

The default parent resource is installed with the Python package.

Use `--parents` to provide another frozen JetBrains resource. Use `--scheme`
when the source file itself contains multiple `<scheme>` elements.

Load the generated file as a normal Vim color scheme:

```vim
set termguicolors
colorscheme islands-dark
```

## Current scope

- Three-level scheme inheritance
- Text-attribute and color-key fallback
- JetBrains integer and eight-digit color formats
- Bold, italic, underline, undercurl and strikeout effects
- Core editor and syntax highlight groups
- Native Vim C/C++ group links
- Bundled official Markdown `additionalTextAttributes` overlay
- Truecolor output and deterministic 256-color approximation
- JSON report for mapped and unmapped source keys
- External mapping catalog, parent XML, and package data included in the wheel

The core scheme has no third-party plugin dependency. Optional
`vim-cpp-modern`, IDE chrome and other plugin profiles are intentionally
outside the first implementation.

## Tests

```bash
uv run python -m unittest discover -s tests -p 'test_*.py' -v
```
