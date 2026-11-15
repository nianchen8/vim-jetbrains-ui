# icls2vim

Convert a JetBrains `.icls` editor color scheme and its parent schemes into a
standalone Vim color scheme.

The repository is also a Vim plugin, so conversion can run from inside Vim.
The generated color scheme has no runtime dependency on Python or another Vim
plugin, and the plugin does not change terminal colors or editor behavior.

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

Install the repository with vim-plug:

```vim
call plug#begin()
Plug 'nianchen8/vim-jetbrains-ui'
Plug 'bfrg/vim-c-cpp-modern'
Plug 'vim-python/python-syntax'
call plug#end()

let g:cpp_builtin_types_as_statement = 1
let g:cpp_member_highlight = 1
let g:cpp_attributes_highlight = 1
let g:python_highlight_builtins = 1
let g:python_highlight_func_calls = 1
let g:python_highlight_class_vars = 1
let g:python_highlight_exceptions = 1
let g:python_highlight_operators = 1
let g:icls2vim_profiles = ['vim-cpp-modern', 'python-syntax']
```

Python 3 is required only when running `:ICls2Vim`; loading an already generated
color scheme does not require Python.

The syntax plugins and their profiles are optional. Without them, the generated
color scheme remains dependency-free and uses Vim's native groups. The profiles
add finer C/C++ and Python groups without imposing a runtime dependency on the
core color scheme.

## In Vim

```vim
:ICls2Vim samples/Islands_Dark.icls
```

With no argument, `:ICls2Vim` converts the current `.icls` buffer after it has
been saved. The path must refer to a real file; run the example from the
repository root or use an absolute path. Generated themes go to
`~/.vim/colors` by default.

Relevant optional configuration:

```vim
let g:icls2vim_python = 'python3'
let g:icls2vim_colors_dir = expand('~/.vim/colors')
```

## Standalone CLI

The same converter remains available as an optional shell command for batch
conversion and development:

```bash
uv run icls2vim samples/Islands_Dark.icls
```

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

Use `--profile vim-cpp-modern` when generating a theme that will be used with
the optional syntax profiles:

```bash
uv run icls2vim samples/Islands_Dark.icls \
  --profile vim-cpp-modern \
  --profile python-syntax
```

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
- In-editor `:ICls2Vim` command with no global shell-command installation
- Optional `vim-cpp-modern` profile for finer C/C++ syntax groups
- Optional `python-syntax` profile for finer Python syntax groups

The core scheme has no third-party plugin dependency. Syntax enhancement
profiles are opt-in; IDE chrome and other plugin profiles remain outside the
current scope.

## Tests

```bash
uv run python -m unittest discover -s tests -p 'test_*.py' -v
```
