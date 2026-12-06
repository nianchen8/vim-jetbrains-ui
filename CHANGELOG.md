# Changelog

## 0.5.0 - 2026-12-05

### Changed

- External integration mappings are applied by a runtime adapter instead of
  being embedded in generated colorschemes.
- `vim-cpp-modern` and `semantic-coc` now detach and restore third-party
  highlight groups when disabled or when another colorscheme becomes active.
- Core, internal, and external capability boundaries are explicit in the
  mapping catalog.

### Added

- `:ICls2VimProfileEnable`, `:ICls2VimProfileDisable`, and
  `:ICls2VimIntegrationStatus`.
- JetBrains inlay-hint styling using
  `INLAY_TEXT_WITHOUT_BACKGROUND`.
- Repository working agreement in `AGENTS.md`.

### Fixed

- Runtime integrations now reconcile the active colorscheme when the plugin
  is loaded after the theme during startup.
- Re-sourcing the active theme reapplies owned runtime mappings without
  duplicating saved-highlight reference counts.
- Coc semantic mappings now cover current combined modifier group names while
  retaining compatibility with legacy partial modifier names.

### Verified

- Opt-in and restore behavior covered by real Vim tests.
- External profile links are absent from standalone generated themes.

## 0.4.1 - 2026-11-16

### Added

- `--no-italics` CLI option and `g:icls2vim_disable_italics` Vim switch for
  terminals whose italic glyphs overflow or clip.

### Fixed

- Italic font styles can be disabled without changing colors, bold,
  underline, undercurl or strikeout.

## 0.4.0 - 2026-11-16

### Changed

- Replaced the Python semantic backend with Basedpyright through coc.nvim's
  generic `languageserver` interface.
- Restored distinct function, method, decorator, self-parameter, class-member
  and readonly semantic groups.

### Added

- Basedpyright `SelfParameter`, `ClassMember`, `Static` and `Parameter`
  modifier mappings.
- Provider capability acceptance for the supported Basedpyright LSP surface.

### Verified

- Python semantic audit covers 23 observed `CocSem*` groups.
- Imported functions, decorated callables and declaration modifiers now use
  separate semantic groups.

## 0.3.0 - 2026-11-16

### Changed

- Replaced the Python semantic backend with Pyrefly through coc.nvim's
  official generic `languageserver` configuration.
- Removed the `coc-pyright` annotation-color workaround. Pyrefly distinguishes
  real type parameters from ordinary type annotations.

### Added

- Pyrefly `DefaultLibrary` and `selfParameter` compatibility mappings.
- Type-aware Python semantic diagnostics and provider capability acceptance.
- Explicit native-syntax fallback for Pyrefly's combined function and method
  base groups.

### Verified

- Coc exposes all 19 tested Pyrefly language-server providers.
- Representative Python and C++ files have complete semantic-group coverage.

## 0.2.3 - 2026-11-15

### Fixed

- Python type annotations no longer inherit the cyan type-parameter color from
  `coc-pyright`'s broad `typeParameter` classification.
- C++ modifier-specific type-parameter groups retain the cyan JetBrains color.

### Verified

- Python semantic acceptance covers annotated built-in types.
- C++ semantic audit still maps all observed type-parameter groups.

## 0.2.2 - 2026-11-15

### Added

- Automated audit of every `CocSem*` group emitted by representative C++ and
  Python source files.
- Coverage for declaration, scope, readonly and deduced coc semantic groups
  observed from clangd.

### Verified

- C++ audit: 34 of 34 observed groups mapped.
- Python audit: 13 of 13 observed groups mapped.
- Removing a mapping or suppressing semantic-token collection makes the audit
  fail.

## 0.2.1 - 2026-11-15

### Added

- Independent configuration switches for C++, Python and semantic integrations.
- Automatic `g:icls2vim_profiles` construction from enabled feature switches.
- Safe semantic disablement when Node.js or clangd is unavailable.
- Explicit `g:icls2vim_profiles` override for advanced configurations.

### Changed

- Disabled integrations no longer enter Vim's runtime path or start background
  services.

## 0.2.0 - 2026-11-15

### Added

- Optional `semantic-coc` profile for clangd and Pyright semantic tokens.
- coc-managed `coc-clangd` and `coc-pyright` extension installation.
- Multiple opt-in profiles in one conversion.
- `--semantic` automated acceptance for Coc text properties.

### Changed

- Moved the semantic runtime to Node.js 24 LTS.
- `coc-pyright` supplies its own Pyright runtime; no system Pyright package is
  required.

### Verified

- Native syntax, profile mappings, startup loading and `:ICls2Vim`.
- Real clangd C++ and Pyright Python semantic token application.

## 0.1.0 - 2026-11-15

### Added

- JetBrains `Default -> Darcula -> Islands Dark` inheritance resolution.
- Dependency-free Vim colorscheme generation with truecolor and 256-color output.
- Core editor, cterm, C/C++, Python and Markdown highlight mappings.
- In-editor `:ICls2Vim` command and optional standalone CLI.
- Opt-in `vim-cpp-modern` profile for finer C/C++ groups.
- Opt-in `python-enhanced` profile extending Vim's native Python syntax.
- JSON conversion reports and provenance records for bundled resources.

### Verified

- 35 automated tests, including real Vim token assertions.
- Real-vim acceptance for automatic theme loading, C, C++, Python, Markdown
  and `:ICls2Vim` output.
- Python 3.14.10, Vim 9.2 and uv 0.13.8 on Arch Linux.

### Scope

- The core theme has no third-party Vim plugin dependency.
- Semantic highlighting, IDE chrome and non-code UI are outside this release.
