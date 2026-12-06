# icls2vim

Convert a JetBrains `.icls` editor color scheme and its parent schemes into a
standalone Vim color scheme.

Current release: `0.5.0`. See [`CHANGELOG.md`](CHANGELOG.md) and the
[`0.5.0 acceptance record`](resources/ACCEPTANCE.md).

The repository is also a Vim plugin, so conversion can run from inside Vim.
The generated color scheme has no runtime dependency on Python or another Vim
plugin, and the plugin does not change terminal colors or editor behavior.

## Architecture

The project has three isolated layers:

```text
core theme and converter
internal optional profiles
external plugin/process integrations
```

The core is dependency-free. `python-enhanced` is an internal, opt-in syntax
profile. `vim-cpp-modern` and `semantic-coc` are external integrations.

External mappings are never written into the generated colorscheme. They are
applied by a runtime adapter only when:

1. the integration is listed in `g:icls2vim_profiles`;
2. the generated `islands-dark` theme is active.

Switching to another colorscheme or disabling the profile restores the
third-party highlight groups that were present before activation.

This keeps a separately installed Coc or `vim-cpp-modern` configuration
unchanged unless the user explicitly requests the integration.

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
let g:icls2vim_disable_italics = 0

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
semantic profile uses coc.nvim with clangd for C++ and Basedpyright for Python.

Each integration has one switch. Setting a switch to `0` prevents its plugin
from entering `runtimepath`, removes its profile from `g:icls2vim_profiles`, and
prevents its background runtime from starting. coc extensions are declared
through `g:coc_global_extensions`, so the official extension manager installs
and owns them.

The plugin builds `g:icls2vim_profiles` from these switches during startup.
Setting an explicit `g:icls2vim_profiles` list before `call plug#end()` remains
available as an advanced override.

External integrations can also be controlled at runtime:

```vim
:ICls2VimProfileEnable semantic-coc
:ICls2VimProfileDisable semantic-coc
:ICls2VimIntegrationStatus
```

`semantic-coc` configures visible Coc UI mappings. It does not install or
enable Coc, clangd, or Basedpyright on the user's behalf.

Set `g:icls2vim_disable_italics = 1` before running `:ICls2Vim` when the
terminal clips italic glyphs. Only the italic component is removed:

```vim
let g:icls2vim_disable_italics = 1
```

The semantic switch requires Node.js LTS, `clangd`, and a
`basedpyright-langserver` executable on `PATH`. On Arch Linux, the current
system package is:

```bash
yay -S basedpyright-bin
```

Configure Basedpyright through Coc's generic language-server interface:

```json
{
  "semanticTokens.enable": true,
  "languageserver": {
    "basedpyright": {
      "command": "basedpyright-langserver",
      "args": ["--stdio"],
      "filetypes": ["python"],
      "rootPatterns": [
        "pyrightconfig.json",
        "pyproject.toml",
        ".git"
      ]
    }
  }
}
```

Do not run `coc-pyright`, Pyrefly, and Basedpyright as simultaneous Python
providers. The project currently standardizes on Basedpyright.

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

For terminals with italic clipping, generate an upright variant:

```bash
icls2vim samples/Islands_Dark.icls --no-italics
```

By default this writes:

```text
colors/islands-dark.vim
reports/islands-dark.json
```

Use `-o/--output` and `--report` to override the destinations, or
`--no-report` to omit the JSON report.

Use `--profile` for internal profile links that should be embedded in a
standalone generated theme:

```bash
uv run icls2vim samples/Islands_Dark.icls \
  --profile python-enhanced
```

`vim-cpp-modern` and `semantic-coc` require the Vim plugin runtime adapter.
Passing those profiles to the CLI does not bake third-party group links into a
standalone colorscheme.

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
- Optional upright variant for terminals that clip italic glyphs
- Core editor and syntax highlight groups
- Native Vim C/C++ group links
- Bundled official Markdown `additionalTextAttributes` overlay
- Truecolor output and deterministic 256-color approximation
- JSON report for mapped and unmapped source keys
- External mapping catalog, parent XML, and package data included in the wheel
- In-editor `:ICls2Vim` command with no global shell-command installation
- Optional `vim-cpp-modern` profile for finer C/C++ syntax groups
- Optional `python-enhanced` profile for finer Python builtin groups
- Optional `semantic-coc` profile for clangd/Basedpyright semantic tokens
- Runtime-only external integration mappings with restore on detach

The core scheme has no third-party plugin dependency. Internal and external
profiles are opt-in. External integrations are isolated from the core theme
and from each other.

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
verify clangd/Basedpyright semantic tokens.

Audit every `CocSem*` group emitted by real source files:

```bash
./tools/audit_semantic.py path/to/file.cpp path/to/module.py
```

The audit fails if an observed semantic highlight group has no
`semantic-coc` profile mapping or if Coc emits no semantic groups at all. The
catalog accepts both legacy partial modifier names and combined modifier names
emitted by current coc.nvim releases.
