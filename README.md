# icls2vim

Convert a JetBrains `.icls` editor color scheme and its parent schemes into a
standalone Vim color scheme.

Current release: `0.3.0`. See [`CHANGELOG.md`](CHANGELOG.md) and the
[`0.3.0 acceptance record`](resources/ACCEPTANCE.md).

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
let g:icls2vim_enable_cpp_modern = 1
let g:icls2vim_enable_python_enhanced = 1
let g:icls2vim_enable_semantic_coc = 1

call plug#begin()
Plug 'nianchen8/vim-jetbrains-ui'
if g:icls2vim_enable_cpp_modern
  Plug 'bfrg/vim-c-cpp-modern'
endif
if g:icls2vim_enable_semantic_coc
  Plug 'neoclide/coc.nvim', {'branch': 'release'}
  let g:coc_global_extensions = ['coc-clangd']
endif
call plug#end()

if g:icls2vim_enable_cpp_modern
  let g:cpp_builtin_types_as_statement = 1
  let g:cpp_member_highlight = 1
  let g:cpp_attributes_highlight = 1
endif
```

Python 3 is required only when running `:ICls2Vim`; loading an already generated
color scheme does not require Python.

The syntax profiles are optional. Without them, the generated color scheme
remains dependency-free and uses Vim's native groups. The C/C++ profile uses an
external syntax plugin; the Python profile extends Vim's maintained native
syntax through `after/syntax` and does not require an external plugin. The
semantic profile uses coc.nvim with clangd for C++ and Pyrefly for Python.

Each integration has one switch. Setting a switch to `0` prevents its plugin
from entering `runtimepath`, removes its profile from `g:icls2vim_profiles`, and
prevents its background runtime from starting. coc extensions are declared
through `g:coc_global_extensions`, so the official extension manager installs
and owns them.

The plugin builds `g:icls2vim_profiles` from these switches during startup.
Setting an explicit `g:icls2vim_profiles` list before `call plug#end()` remains
available as an advanced override.

The semantic switch requires Node.js LTS, `clangd`, and a `pyrefly` executable
on `PATH`. On Arch Linux, the current system package is:

```bash
yay -S pyrefly-bin
```

Configure Pyrefly through Coc's official generic language-server interface:

```json
{
  "semanticTokens.enable": true,
  "pyright.enable": false,
  "languageserver": {
    "pyrefly": {
      "command": "pyrefly",
      "args": ["lsp"],
      "filetypes": ["python"],
      "rootPatterns": [
        "pyrefly.toml",
        "pyproject.toml",
        ".git"
      ],
      "initializationOptions": {
        "pyrefly": {
          "typeCheckingMode": "default"
        }
      }
    }
  }
}
```

`pyright.enable` prevents a previously installed `coc-pyright` from starting a
second Python provider. Do not run `coc-pyright` and Pyrefly together.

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
  --profile python-enhanced \
  --profile semantic-coc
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
- Optional `python-enhanced` profile for finer Python builtin groups
- Optional `semantic-coc` profile for clangd/Pyrefly semantic tokens

The core scheme has no third-party plugin dependency. Syntax and semantic
profiles are opt-in; IDE chrome and further plugin profiles remain outside the
current scope.

## Tests

```bash
uv run python -m unittest discover -s tests -p 'test_*.py' -v
```

For a non-interactive acceptance run against the current `~/.vimrc`:

```bash
./tools/accept_theme.py
```

The script checks startup theme loading, profiles, representative C/C++/Python/
Markdown token styles, 256-color fallbacks and `:ICls2Vim` generation. Add
`--verbose` to print every accepted token. Add `--semantic` to wait for Coc and
verify clangd/Pyrefly semantic tokens.

Audit every `CocSem*` group emitted by real source files:

```bash
./tools/audit_semantic.py path/to/file.cpp path/to/module.py
```

The audit fails if an observed semantic highlight group has no
`semantic-coc` profile mapping or if Coc emits no semantic groups at all.
