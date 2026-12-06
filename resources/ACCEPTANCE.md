# 0.5.0 acceptance record

## Environment

- Date: 2026-12-06
- Vim: 9.2, included patches 1-1178
- Python: 3.14.10
- uv: 0.13.8
- Platform: Arch Linux
- Node.js: 24.22.3 LTS
- clangd: 23.1.5
- coc.nvim: release branch `ca71918`
- coc extensions: `coc-clangd` 0.33.0
- Python language server: system Basedpyright 1.40.2
- Active profiles: `vim-cpp-modern`, `python-enhanced`, `semantic-coc`
- Italic styles: disabled with `g:icls2vim_disable_italics = 1`
- Global `icls2vim` command: not installed

## Automatic startup

- `g:colors_name`: `islands-dark`
- Theme loaded directly from `~/.vim/colors/islands-dark.vim`
- No manual `:colorscheme` command required

## Token checks

| Area | Check | Group | Result |
| --- | --- | --- | --- |
| C++ | builtin types | `cBuiltinType`, `cppBuiltinType`, `cppType` | pass |
| C++ | library and class types | `cType`, `cppSTLtype`, `cTypeName` | pass |
| C++ | namespace and function | `cppSTLnamespace`, `cUserFunction` | pass |
| C++ | struct member | `cStructMember` | pass |
| C | builtin and library types | `cBuiltinType`, `cType` | pass |
| Python | builtin types and calls | `pythonBuiltinType`, `pythonBuiltinFunc` | pass |
| Python | class and function | `pythonClass`, `pythonFunction` | pass |
| Python | modern syntax | `pythonConditional`, `pythonType`, `pythonInclude` | pass |
| Python | constants and exceptions | `pythonBoolean`, `pythonNone`, `pythonExceptions` | pass |
| Markdown | heading, code, quote, link | official overlay groups | pass |
| C++ semantics | class, function, property, call | Coc semantic tokens | pass |
| Python semantics | class, method, function, call, annotation | Coc semantic tokens | pass |
| C++ semantics | type parameters retain modifier color | Coc type-parameter groups | pass |
| C++ semantic audit | 37 observed `CocSem*` groups | zero unmapped | pass |
| Python semantic audit | 23 observed `CocSem*` groups | zero unmapped | pass |
| Basedpyright capabilities | completion, navigation, diagnostics and semantic providers | 15 providers | pass |
| External theme isolation | third-party links absent from generated theme | no `Coc*` or external C/C++ links | pass |
| Runtime opt-in | enable `semantic-coc` for the active theme | mappings applied | pass |
| Runtime detach | disable profile or switch theme | previous groups restored | pass |
| Startup order | colorscheme loads before plugin initialization | mappings applied | pass |
| Theme reload | re-source the active colorscheme | mappings remain applied | pass |
| Coc modifier names | legacy partial and current combined names | both mapped | pass |
| Coc inlay hint | type and parameter hints | `#727782` foreground, no background | pass |

## Conversion command

The following command generated a readable color scheme in a temporary output
directory:

```vim
:ICls2Vim samples/Islands_Dark.icls
```

The acceptance run did not require the global `icls2vim` executable.

The semantic acceptance waits for Coc to initialize and reads the actual Vim
text properties created by clangd and Basedpyright.

The semantic audit runs both representative fixtures and rejects unknown
groups, zero observations and provider startup failures:

```bash
./tools/audit_semantic.py \
  tests/fixtures/semantic_audit.cpp \
  tests/fixtures/semantic_audit.py
```

Feature-switch acceptance verifies that disabling C++, Python or semantic
integration removes its profile and runtime plugin/service from startup.

External integrations are runtime adapters. `vim-cpp-modern` and
`semantic-coc` mappings are not embedded in the standalone color scheme. Real
Vim checks cover explicit enable, theme switching, and restoration of saved
highlight groups.

## Known boundary

The accepted build performs static colorscheme conversion plus opt-in lexical
and LSP semantic enhancement. IDE chrome remains outside the supported scope.
