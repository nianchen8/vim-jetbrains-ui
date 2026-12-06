# JetBrains to Vim compatibility contract

## Objective

Convert the editor color-scheme portion of `Islands_Dark.icls` and its parent
chain into a standalone Vim color scheme.

The converter is a data transformation:

```text
DefaultColorSchemesManager.xml
  + Islands_Dark.icls
  -> resolve scheme inheritance
  -> resolve attribute fallbacks
  -> project JetBrains keys to Vim highlight groups
  -> emit a standalone Vim colorscheme
```

It is not an IDE emulator and does not install editor behavior or third-party
Vim plugins.

## Measured source data

- Scheme chain: `Default -> Darcula -> Islands Dark`
- Merged color keys: 130
- Merged text-attribute keys: 291
- Missing local `baseAttributes` targets: 0
- Cyclic inheritance: 0
- Explicit attribute values: 271
- Attributes that only declare inheritance: 11
- Attributes with neither a value nor inheritance target: 9

The nine empty attribute entries do not create a local style. They continue
through the normal fallback path.

## JetBrains semantics to preserve

### Scheme inheritance

JetBrains resolves a scheme key in this order:

```text
current scheme
  -> fallback key declared by the platform, if any
  -> parent scheme
  -> platform defaults
```

Source:

- `EditorColorsSchemeImpl.getAttributes`
- `EditorColorsSchemeImpl.getColor`

An explicitly defined child attribute replaces the complete attribute object;
it is not merged field-by-field with the parent attribute. A key absent from
the child is looked up in the parent.

`baseAttributes="..."` entries in an exported scheme represent inheritance.
They must not be treated as a complete explicit style.

### Color values

JetBrains accepts normal six-digit RGB values and shorter integer-form values.
Shorter values must be left-padded to six hexadecimal digits.

Examples present in the source:

```text
0      -> #000000
ff     -> #0000ff
8576   -> #008576
8000   -> #008000
da19e  -> #0da19e
```

Eight-digit values contain an alpha component. The observed data uses the
`RRGGBBAA` layout. Vim highlight colors do not support alpha, so translucent
colors must either be blended onto the effective background or explicitly
omitted.

The merged source has:

- 97 six-digit color-key values
- 29 eight-digit color-key values
- 4 empty color-key values
- 7 attribute colors with 1, 2, 4 or 5 hexadecimal digits
- 3 eight-digit effect colors

Empty colors mean that no explicit color is defined. They must not be converted
to black.

### Effects

JetBrains effect numbers map to these meanings:

| Value | JetBrains effect | Vim approximation |
| ---: | --- | --- |
| 0 | boxed | no direct equivalent |
| 1 | line underline | `underline` |
| 2 | wave underline | `undercurl` |
| 3 | strikeout | `strikethrough` |
| 4 | bold line underline | approximate with `bold,underline` |
| 5 | bold dotted underline | approximate with `bold,undercurl` or `bold,underline` |
| 6 | faded text | no direct equivalent; blend toward background |

The merged source uses effects 1, 2, 3, 5 and 6.

### Font styles

JetBrains `FONT_TYPE` is a bit mask:

- `0`: plain
- `1`: bold
- `2`: italic
- `3`: bold and italic

These map directly to Vim `bold` and `italic`.

Some terminal fonts calculate italic overhang incorrectly and clip word edges.
The `--no-italics` CLI option or `g:icls2vim_disable_italics = 1` removes only
the italic flag while preserving every other color and text effect.

## Portable subset

The following groups have a direct or near-direct Vim representation.

### Core text

| JetBrains keys | Vim targets |
| --- | --- |
| `TEXT`, `DEFAULT_IDENTIFIER` | `Normal`, `Identifier` |
| `DEFAULT_KEYWORD` | `Statement`, `Keyword` |
| `DEFAULT_STRING` | `String`, `Character` |
| `DEFAULT_NUMBER` | `Number`, `Float` |
| `DEFAULT_CONSTANT` | `Constant`, `Boolean` |
| `DEFAULT_LINE_COMMENT`, `DEFAULT_BLOCK_COMMENT` | `Comment` |
| `DEFAULT_DOC_COMMENT`, `DEFAULT_DOC_COMMENT_TAG` | `SpecialComment` |
| `DEFAULT_FUNCTION_DECLARATION`, `DEFAULT_FUNCTION_CALL` | `Function` |
| `DEFAULT_OPERATION_SIGN` | `Operator` |
| `DEFAULT_BRACES`, `DEFAULT_PARENTHS`, `DEFAULT_BRACKETS` | `Delimiter` or syntax-specific groups |
| `DEFAULT_COMMA`, `DEFAULT_DOT`, `DEFAULT_SEMICOLON` | `Delimiter` |
| `DEFAULT_INSTANCE_FIELD`, `STATIC_FIELD_ATTRIBUTES` | syntax/plugin member groups |
| `DEFAULT_INSTANCE_METHOD`, `DEFAULT_STATIC_METHOD` | `Function` |
| `DEFAULT_CLASS_REFERENCE` | `Type` or syntax-specific type group |
| `DEFAULT_VALID_STRING_ESCAPE` | `SpecialChar` |
| `DEFAULT_INVALID_STRING_ESCAPE` | error/special group |

### Diagnostics and navigation

| JetBrains keys | Vim targets |
| --- | --- |
| `ERRORS_ATTRIBUTES`, `TEXT_STYLE_ERROR` | `Error`, diagnostic groups |
| `WARNING_ATTRIBUTES`, `TEXT_STYLE_WARNING` | `WarningMsg`, diagnostic groups |
| `TODO_DEFAULT_ATTRIBUTES` | `Todo` |
| `HYPERLINK_ATTRIBUTES` | `Underlined` |
| `SEARCH_RESULT_ATTRIBUTES` | `Search` |
| `TEXT_SEARCH_RESULT_ATTRIBUTES` | `IncSearch`, `CurSearch` |
| `MATCHED_BRACE_ATTRIBUTES` | `MatchParen` |
| `UNMATCHED_BRACE_ATTRIBUTES` | `Error` or plugin group |
| `FOLDED_TEXT_ATTRIBUTES` | `Folded` |
| `DIFF_INSERTED`, `DIFF_MODIFIED`, `DIFF_DELETED` | diff groups |

### Editor surface

| JetBrains color keys | Vim targets |
| --- | --- |
| `CARET_COLOR` | `Cursor` |
| `CARET_ROW_COLOR` | `CursorLine`, `CursorColumn` |
| `SELECTION_BACKGROUND`, `SELECTION_FOREGROUND` | `Visual` |
| `LINE_NUMBERS_COLOR` | `LineNr` |
| `LINE_NUMBER_ON_CARET_ROW_COLOR` | `CursorLineNr` |
| `WHITESPACES` | `SpecialKey`, `Whitespace` |
| `INDENT_GUIDE`, `SELECTED_INDENT_GUIDE` | indent-guide plugin groups |
| `RIGHT_MARGIN_COLOR` | `ColorColumn` |
| `LOOKUP_COLOR` | `Pmenu`, `NormalFloat` |
| `GUTTER_BACKGROUND` | `SignColumn`, `FoldColumn` |

## Plugin-dependent subset

These values can be emitted as highlight groups, but have no visible effect
unless a syntax or UI plugin uses those groups:

- HTML/XML/CSS/JavaScript groups
- Kotlin and Rust groups
- Markdown groups
- Coc semantic, inlay-hint and floating-window groups through the opt-in
  `semantic-coc` runtime adapter
- indent-guide and VCS-gutter groups

External language and UI mappings must be applied by runtime adapters rather
than embedded in the core theme. The adapters save and restore affected
third-party groups when detached.

### `vim-cpp-modern` profile

The opt-in `vim-cpp-modern` profile maps the plugin's additional C/C++
syntax groups:

| Plugin groups | Vim target |
| --- | --- |
| `cBuiltinType`, `cppBuiltinType` | `Statement` |
| `cppSTLtype`, `cppSTLtypedef`, `cppSTLenum` | `Type`, `Typedef` |
| `cppSTLbool` | `Boolean` |
| `cppSTLconstant`, `cppSTLdefine` | `Constant`, `Define` |
| `cppSTLnamespace` | `IclsNamespace` |
| `cTypeName` | `Type` |
| `cUserFunction`, `cUserFunctionPointer` | function groups |
| `cStructMember`, `cMemberAccess` | field and operator groups |
| `cppAttribute`, `cppAttributeBrackets` | annotation and delimiter groups |

Vim's native `cType` and `cppType` cover several builtin and library types in
one group. With `g:cpp_builtin_types_as_statement` enabled, the plugin promotes
the covered C/C++ builtin types to `cBuiltinType` and `cppBuiltinType`. The
profile maps those groups to keyword color and leaves native `cType` mapped to
type color. `cppType` remains a keyword fallback for builtin C++ types not yet
listed by the plugin.

This profile is external. Its mappings are applied only while the generated
theme and integration are both active.

### `python-enhanced` profile

The opt-in `python-enhanced` profile extends Vim's maintained Python syntax:

| Vim groups | Target |
| --- | --- |
| `pythonBuiltinType`, `pythonExceptions` | `Type` |
| `pythonBuiltinFunc` | `IclsFunctionCall` |
| `pythonBuiltinObj` | `Identifier` |
| `pythonNone` | `Keyword` |

Vim's native `pythonBuiltin` combines builtin types, functions, objects and
constants in one group. The optional local `after/syntax` component splits that
group so the profile can assign the corresponding JetBrains roles. Vim's
native syntax continues to provide modern constructs such as `match`/`case`,
`type` aliases and `lazy import`.

### `semantic-coc` profile

The opt-in `semantic-coc` profile maps coc semantic-token groups to JetBrains
roles:

| Coc groups | Target |
| --- | --- |
| `CocSemTypeClass`, `CocSemTypeStruct`, `CocSemTypeType` | type |
| `CocSemTypeModTypeDeduced` | type |
| `CocSemTypeParameter` | parameter |
| `CocSemTypeTypeParameter` | type parameter |
| `CocSemTypeModTypeParameterDeclaration`, `CocSemTypeModTypeParameterClassScope`, `CocSemTypeModTypeParameterReadonly` | type parameter |
| `CocSemTypeModClassDefaultLibrary` | type |
| `CocSemTypeSelfParameter` | parameter |
| `CocSemTypeModSelfParameterDeclaration`, `CocSemTypeModSelfParameterParameter` | parameter |
| `CocSemTypeModParameterParameter` | parameter |
| `CocSemTypeModParameterSelfParameter` | parameter |
| `CocSemTypeVariable` | local variable |
| `CocSemTypeModVariableDeclaration`, `CocSemTypeModVariableFunctionScope`, `CocSemTypeModVariableReadonly` | local variable |
| `CocSemTypeProperty`, `CocSemTypeEnumMember` | field and enum |
| `CocSemTypeModPropertyDeclaration`, `CocSemTypeModPropertyClassScope` | field |
| `CocSemTypeModPropertyStatic` | static field |
| `CocSemTypeModEnumDeclaration`, `CocSemTypeModEnumMemberDeclaration` | enum |
| `CocSemTypeFunction`, `CocSemTypeMethod` | function call |
| `CocSemTypeModFunctionDefaultLibrary` | function call |
| `CocSemTypeModFunctionDeclaration`, `CocSemTypeModFunctionDefinition` | function declaration |
| `CocSemTypeModMethodDeclaration`, `CocSemTypeModMethodDefinition`, `CocSemTypeModMethodClassMember`, `CocSemTypeModMethodClassScope`, `CocSemTypeModMethodReadonly` | method |
| `CocSemTypeNamespace`, `CocSemTypeModNamespaceDeclaration`, `CocSemTypeModNamespaceGlobalScope` | namespace |
| `CocSemTypeBracket` | delimiter |
| `CocSemTypeKeyword`, `CocSemTypeModifier` | keyword |
| `CocSemTypeComment`, `CocSemTypeString`, `CocSemTypeNumber` | lexical roles |
| `CocSemTypeDecorator` | annotation |

coc applies changed semantic tokens as Vim text properties. The profile also
maps declaration, definition, class-scope and function-scope modifier groups so
specific combos take precedence over their base token types. The representative
clangd and Basedpyright audit fixtures are kept under `tests/fixtures/`.

Current coc.nvim releases combine all token modifiers into one group name,
while older releases emitted only the first modifier. Both naming forms are
kept in the profile so upgrades do not silently drop semantic distinctions.

Inlay hints use `INLAY_TEXT_WITHOUT_BACKGROUND`. Type and parameter hints map to
`IclsInlayHint` with foreground `#727782` and no background, avoiding Coc's
default SignColumn background.

`semantic-coc` is an external runtime integration. It does not install or
configure Coc, clangd, or Basedpyright automatically, and it restores the
previous highlight state when disabled or when another colorscheme is loaded.

Basedpyright exposes type-aware semantic groups through Coc's generic
`languageserver` interface. Declarations, definitions, class members,
self-parameters, static properties and readonly type parameters retain distinct
modifier groups. `@` and simple decorator names use `Decorator`; complex
decorator calls leave their individual callable symbols to normal function
classification.

## Approximate subset

- Dotted and bold-dotted underline effects
- Faded text
- Translucent colors
- Selected indent guides
- Current and modified whitespace colors
- Search-result overlays with both foreground and background
- Code-lens border and inlay button variants
- VCS annotation color scales
- Diff separator wave and conflict states

## Not portable as Vim highlight

- IDE window chrome
- Breadcrumb controls
- Scrollbar geometry and transparency
- Notification and promotion panels
- Debugger execution-point UI
- Live-template popups and inline AI prompts
- Full `LOOKUP` UI behavior
- Block-terminal rounded blocks and gradients
- File-status icons
- IDE layout, fonts, ligatures and animations

Their colors may still be recorded in the conversion report, but emitting
invented Vim groups would provide no functionality.

## Vim renderer limits

- A highlight group does not create syntax recognition.
- Vim does not preserve alpha in `guifg`, `guibg` or `guisp`.
- Vim cannot render JetBrains' full effect-type set exactly.
- Native Vim has no universal semantic groups for fields, methods, parameters
  or function calls; the optional CoC profile supplies them at runtime.
- Syntax plugins may use different group names for the same language concept.
- UI chrome belongs to the terminal or GUI, not the colorscheme.

## Initial implementation scope

The first converter should implement:

1. Scheme and attribute inheritance across `Default -> Darcula -> Islands Dark`
2. Complete JetBrains color normalization
3. Whole-key scheme fallback
4. Vim core groups listed under the portable subset
5. Native Vim C/C++ groups that require no additional plugin
6. Truecolor output plus deterministic 256-color fallback
7. A JSON report containing mapped, approximated, plugin-dependent and
   unsupported keys
8. An opt-in compatibility profile for `vim-cpp-modern`
9. An opt-in compatibility profile for native Python syntax
10. An opt-in semantic profile for coc.nvim with clangd and Basedpyright

Frontend, Kotlin, Rust, IDE chrome and third-party plugin profiles should be
added only after the core conversion is verified.

