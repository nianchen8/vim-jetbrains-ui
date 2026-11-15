# Recorded resources

This directory records the source material used by the `.icls` conversion work.
It contains data only; it does not define converter behavior.

## Islands Dark input

- Path: `samples/Islands_Dark.icls`
- Scheme name: `Islands Dark`
- Scheme version: `142`
- Declared parent: `Darcula`
- Exported by: CLion `2026.2.4.1.0.0`
- Local source: `/mnt/sdcard/Download/WeiXin/Islands_Dark.icls`
- Explicit colors: 66
- Explicit text attributes: 154
- SHA-256: `5182f37619ccf51977d0c91fc5a565edcb7857aa70000fee5bf75cc5e33022fe`

## JetBrains parent schemes

- Path: `src/icls2vim/data/DefaultColorSchemesManager.xml`
- Repository: `JetBrains/intellij-community`
- Repository commit:
  `5de83e69eddf0cd73c3661c67dce64939c695f18`
- Upstream path:
  `platform/platform-resources/src/DefaultColorSchemesManager.xml`
- Immutable source URL:
  <https://github.com/JetBrains/intellij-community/blob/5de83e69eddf0cd73c3661c67dce64939c695f18/platform/platform-resources/src/DefaultColorSchemesManager.xml>
- Snapshot date: 2026-11-15
- SHA-256: `e8eef86e79a25de2ab827c6535280019c1428afe7ff4688af94a7a50e3c9ea08`

The file is a `DefaultColorSchemesManager` component containing multiple
schemes, not a standalone `.icls` file.

Relevant schemes:

| Scheme | Parent | Version | Colors | Text attributes |
| --- | --- | ---: | ---: | ---: |
| `Default` | none | 1 | 115 | 193 |
| `Darcula` | `Default` | 1 | 111 | 240 |

The required inheritance chain is:

```text
Default
  -> Darcula
    -> Islands Dark
```

Resolution order must be `Default`, then `Darcula`, then `Islands Dark`, with
the child scheme overriding inherited values.

When shipped with a JetBrains IDE, this resource is normally inside:

```text
Linux:   <IDE>/lib/app-client.jar
Windows: <IDE>\lib\app-client.jar
macOS:   <IDE>.app/Contents/lib/app-client.jar
```

The resource path inside the JAR is `DefaultColorSchemesManager.xml`.

## Mapping catalog

- Path: `src/icls2vim/data/mappings.json`
- Version: 1
- SHA-256: `34f299b1b2fb3772fc11cbd386a8b27db87d1b265044783752b756d31e20b346`

This file contains the editable JetBrains-to-Vim role mapping and C/C++ group
links. It is package data and is not generated during conversion.

## Optional syntax profiles

- Profile: `vim-cpp-modern`
- Repository: `bfrg/vim-c-cpp-modern`
- Repository commit:
  `b194a25209ed99ae73175cc5cbc94b2d5684f657`
- Relevant upstream files:
  - `after/syntax/c.vim`
  - `after/syntax/cpp.vim`
- Snapshot date: 2026-11-15

The repository is not vendored. The optional profile references the syntax
groups defined by the plugin and remains inactive unless the user explicitly
selects it with `g:icls2vim_profiles`.

The upstream C++ syntax file defines `cppBuiltinType` only when
`g:cpp_builtin_types_as_statement` is enabled. The profile does not override
native `cType`, which may contain library typedefs. It remaps the explicit
builtin groups to keyword color and keeps `cppType` as a keyword fallback for
builtin C++ types not listed by the plugin.

### Python syntax profile

- Profile: `python-syntax`
- Repository: `vim-python/python-syntax`
- Repository commit:
  `2cc00ba72929ea5f9456a26782db57fb4cc56a65`
- Relevant upstream file: `syntax/python.vim`
- Snapshot date: 2026-11-15

The repository is not vendored. Its syntax file replaces Vim's coarser native
Python syntax groups for builtins, calls, exceptions and related constructs.
The 2020 syntax snapshot predates several modern Python constructs, so the
optional `after/syntax/python.vim` component restores `match`/`case`, `type`
aliases and `lazy import` using the current Vim runtime definitions.

## Official language overlays

- Path: `src/icls2vim/data/MarkdownDarcula.xml`
- Upstream path:
  `plugins/markdown/core/resources/colorSchemes/MarkdownDarcula.xml`
- Repository commit:
  `5de83e69eddf0cd73c3661c67dce64939c695f18`
- Applies to scheme: `Darcula`
- SHA-256: `6c315e998baa86c78e47a1fa243672b5608fd1a08600d8a62e4c364531ad425d`

This is an `additionalTextAttributes` overlay. It supplies Markdown heading,
quote, fenced-code and inline-code styles that are not present in the base
scheme manager resource.

## Official documentation

Research precedence for future changes:

1. JetBrains product documentation
2. IntelliJ Platform SDK documentation
3. Official bundled XML resources
4. Official source code for details absent from documentation
5. Third-party Vim plugin documentation for its actual group names

Relevant CLion documentation:

- [Colors and fonts](https://www.jetbrains.com/help/clion/configuring-colors-and-fonts.html)
- [Color Scheme reference](https://www.jetbrains.com/help/clion/settings-colors-and-fonts.html)
- [User interface themes](https://www.jetbrains.com/help/clion/user-interface-themes.html)

Relevant IntelliJ Platform SDK documentation:

- [Color Scheme Management](https://plugins.jetbrains.com/docs/intellij/color-scheme-management.html)
- [Syntax and Error Highlighting](https://plugins.jetbrains.com/docs/intellij/syntax-highlighting-and-error-highlighting.html)
- [Syntax Highlighter and Color Settings Page](https://plugins.jetbrains.com/docs/intellij/syntax-highlighter-and-color-settings-page.html)
- [Supporting Islands Theme](https://plugins.jetbrains.com/docs/intellij/supporting-islands-theme.html)

Verified implications:

- An editor color scheme is distinct from an interface theme.
- Language highlighting keys may inherit standard roles through
  `TextAttributesKey` fallback chains.
- Language plugins may add scheme-specific attributes through
  `com.intellij.additionalTextAttributes`.
- If an attribute defines any values, those values replace the base
  attribute; the base fields are not merged.
- Semantic highlighting and annotator output are runtime layers, not complete
  static color-scheme data.
- Vim-side group names should be verified against `:help highlight`,
  `:help group-name`, and the relevant syntax plugin documentation.

## License

- Upstream license snapshot: `src/icls2vim/data/LICENSE.txt`
- Source:
  <https://github.com/JetBrains/intellij-community/blob/5de83e69eddf0cd73c3661c67dce64939c695f18/LICENSE.txt>
- SHA-256: `3f382c8820a51e4d1e22b2f50408a52eb6fe6cfff36bcf8a8dfe104df00251a3`

