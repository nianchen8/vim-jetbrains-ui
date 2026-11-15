# Changelog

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
