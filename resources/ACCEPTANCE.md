# 0.1.0 acceptance record

## Environment

- Date: 2026-11-15
- Vim: 9.2, included patches 1-1178
- Python: 3.14.10
- uv: 0.13.8
- Platform: Arch Linux
- Active profiles: `vim-cpp-modern`, `python-enhanced`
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

## Conversion command

The following command generated a readable color scheme in a temporary output
directory:

```vim
:ICls2Vim samples/Islands_Dark.icls
```

The acceptance run did not require the global `icls2vim` executable.

## Known boundary

The accepted build performs static colorscheme conversion plus opt-in lexical
syntax enhancement. It does not provide AST/LSP semantic highlighting or a
JetBrains IDE-chrome reproduction.
