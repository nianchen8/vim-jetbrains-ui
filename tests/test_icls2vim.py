from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE_ROOT = REPO_ROOT / "src"
sys.path.insert(0, str(SOURCE_ROOT))

from icls2vim import converter as icls2vim  # noqa: E402
from icls2vim.api import display_path  # noqa: E402
from icls2vim.mapping import load_mappings  # noqa: E402
from icls2vim.render import gui_flags  # noqa: E402
from icls2vim.schemes import parse_attribute_overlay  # noqa: E402


SOURCE = REPO_ROOT / "samples" / "Islands_Dark.icls"
PARENTS = (
    REPO_ROOT / "src" / "icls2vim" / "data" / "DefaultColorSchemesManager.xml"
)


def render_tokens(
    filetype: str,
    lines: list[str],
    positions: list[tuple[str, int, int]],
) -> list[str]:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        output = root / "colors" / "islands-dark.vim"
        icls2vim.convert_file(
            SOURCE,
            PARENTS,
            output,
            output_name="islands-dark",
        )
        result = root / "tokens.txt"
        script = root / "inspect-tokens.vim"
        script.write_text(
            "\n".join(
                [
                    f"set runtimepath^={root}",
                    "set termguicolors",
                    "filetype plugin indent on",
                    "syntax on",
                    "colorscheme islands-dark",
                    "enew",
                    "call setline(1, " + json.dumps(lines) + ")",
                    f"setlocal filetype={filetype}",
                    f"setlocal syntax={filetype}",
                    "syntax sync fromstart",
                    "let s:rows = []",
                    "for s:item in " + json.dumps(positions),
                    "  let s:id = synID(s:item[1], s:item[2], 1)",
                    "  let s:trans = synIDtrans(s:id)",
                    "  call add(s:rows, join([s:item[0],",
                    "        \\ synIDattr(s:id, 'name'), synIDattr(s:trans, 'name'),",
                    "        \\ synIDattr(s:trans, 'fg#', 'gui'),",
                    "        \\ synIDattr(s:trans, 'bg#', 'gui')], '|'))",
                    "endfor",
                    "call writefile(s:rows, '" + str(result) + "')",
                    "qa!",
                ]
            ),
            encoding="utf-8",
        )
        subprocess.run(
            [
                "vim",
                "-Nu",
                "NONE",
                "-i",
                "NONE",
                "-n",
                "-X",
                "-es",
                "-S",
                str(script),
            ],
            check=True,
            cwd=root,
            capture_output=True,
            text=True,
        )
        return result.read_text(encoding="utf-8").splitlines()


class ColorParsingTests(unittest.TestCase):
    def test_normalizes_jetbrains_integer_colors(self) -> None:
        self.assertEqual("#000000", icls2vim.parse_color("0").hex)
        self.assertEqual("#0000ff", icls2vim.parse_color("ff").hex)
        self.assertEqual("#008576", icls2vim.parse_color("8576").hex)
        self.assertEqual("#0da19e", icls2vim.parse_color("da19e").hex)

    def test_preserves_eight_digit_alpha(self) -> None:
        color = icls2vim.parse_color("ffffff33")
        self.assertIsNotNone(color)
        self.assertEqual("#ffffff", color.hex)
        self.assertEqual(0x33, color.alpha)
        self.assertEqual(
            icls2vim.Rgba(51, 51, 51),
            color.blend_over(icls2vim.Rgba(0, 0, 0)),
        )

    def test_rejects_empty_and_invalid_colors(self) -> None:
        self.assertIsNone(icls2vim.parse_color(""))
        self.assertIsNone(icls2vim.parse_color("not-a-color"))


class MappingCatalogTests(unittest.TestCase):
    def test_loads_external_mapping_catalog(self) -> None:
        catalog = load_mappings()
        self.assertEqual(("Statement", "Keyword"), catalog.roles["keyword"].groups[:2])
        self.assertEqual("macro", catalog.group_links["cDefine"])

    def test_core_mapping_has_no_third_party_cpp_groups(self) -> None:
        catalog = load_mappings()
        optional_groups = {
            "cUserFunction",
            "cUserFunctionPointer",
            "cStructMember",
            "cTypeName",
            "cppSTLnamespace",
            "cppSTLvariable",
            "cppSTLios",
            "cppSTLfunction",
            "cppSTLtype",
            "cppSTLtypedef",
            "cppSTLenum",
            "cppSTLconstant",
            "cppSTLbool",
            "cppSTLdefine",
            "cppSTLiterator",
            "cppSTLexception",
            "cppSTLconcept",
            "cppAttribute",
            "cppAttributeBrackets",
            "cppBuiltinType",
            "cppTemplateKeyword",
        }
        self.assertFalse(optional_groups & set(catalog.group_links))

    def test_loads_vim_cpp_modern_profile(self) -> None:
        catalog = load_mappings(profiles=("vim-cpp-modern",))

        expected = {
            "cBuiltinType": "keyword",
            "cType": "type",
            "cStructMember": "field",
            "cTypeName": "type",
            "cppBuiltinType": "keyword",
            "cppType": "keyword",
            "cppSTLbool": "keyword",
            "cppSTLtype": "type",
            "cppSTLtypedef": "type",
            "cppAttribute": "annotation",
        }
        for group, role in expected.items():
            with self.subTest(group=group):
                self.assertEqual(role, catalog.all_group_links.get(group))
        for group in (
            "cBuiltinType",
            "cppBuiltinType",
            "cppSTLbool",
            "cppSTLtype",
            "cppAttribute",
        ):
            with self.subTest(external_only=group):
                self.assertNotIn(group, catalog.group_links)

    def test_loads_python_enhanced_profile(self) -> None:
        catalog = load_mappings(profiles=("python-enhanced",))

        expected = {
            "pythonBuiltinFunc": "function_call",
            "pythonBuiltinObj": "identifier",
            "pythonBuiltinType": "type",
            "pythonEllipsis": "operator",
            "pythonExceptions": "type",
            "pythonNone": "keyword",
        }
        for group, role in expected.items():
            with self.subTest(group=group):
                self.assertEqual(role, catalog.group_links.get(group))

    def test_loads_multiple_profiles(self) -> None:
        catalog = load_mappings(
            profiles=("vim-cpp-modern", "python-enhanced", "semantic-coc")
        )

        self.assertEqual("keyword", catalog.external_group_links["cBuiltinType"])
        self.assertEqual("type", catalog.group_links["pythonBuiltinType"])
        self.assertEqual("type", catalog.external_group_links["CocSemTypeClass"])

    def test_loads_coc_semantic_profile(self) -> None:
        catalog = load_mappings(profiles=("semantic-coc",))

        expected = {
            "CocInlayHint": "inlay_hint",
            "CocInlayHintParameter": "inlay_hint",
            "CocInlayHintType": "inlay_hint",
            "CocSemTypeBracket": "delimiter",
            "CocSemTypeClass": "type",
            "CocSemTypeEnumMember": "enum",
            "CocSemTypeFunction": "function_call",
            "CocSemTypeMethod": "function_call",
            "CocSemTypeSelfParameter": "parameter",
            "CocSemTypeModClassDeclarationDefinitionConstructorOrDestructorClassScope":
                "type",
            "CocSemTypeModClassDeclarationDefinitionGlobalScope": "type",
            "CocSemTypeModClassDefaultLibrary": "type",
            "CocSemTypeModClassDefaultLibraryBuiltin": "type",
            "CocSemTypeModEnumDeclaration": "enum",
            "CocSemTypeModEnumDeclarationGlobalScope": "enum",
            "CocSemTypeModEnumMemberDeclaration": "enum",
            "CocSemTypeModEnumMemberDeclarationReadonlyGlobalScope": "enum",
            "CocSemTypeModFunctionDeclaration": "function",
            "CocSemTypeModFunctionDeclarationDefinitionGlobalScope": "function",
            "CocSemTypeModFunctionDefaultLibrary": "function_call",
            "CocSemTypeModFunctionDefaultLibraryBuiltin": "function_call",
            "CocSemTypeModFunctionGlobalScope": "function_call",
            "CocSemTypeModMethodClassMember": "method",
            "CocSemTypeModMethodClassScope": "method",
            "CocSemTypeModMethodDeclaration": "method",
            "CocSemTypeModMethodDeclarationClassMember": "method",
            "CocSemTypeModMethodDeclarationDefinitionClassScope": "method",
            "CocSemTypeModMethodDeclarationDefinitionReadonlyClassScope":
                "method",
            "CocSemTypeModMethodDefinition": "method",
            "CocSemTypeModMethodReadonly": "method",
            "CocSemTypeModMethodReadonlyClassScope": "method",
            "CocSemTypeModNamespaceDeclaration": "namespace",
            "CocSemTypeModNamespaceDeclarationGlobalScope": "namespace",
            "CocSemTypeModNamespaceGlobalScope": "namespace",
            "CocSemTypeModParameterDeclaration": "parameter",
            "CocSemTypeModParameterDeclarationDefinitionFunctionScope":
                "parameter",
            "CocSemTypeModParameterDeclarationParameter": "parameter",
            "CocSemTypeModParameterFunctionScope": "parameter",
            "CocSemTypeModParameterParameter": "parameter",
            "CocSemTypeParameter": "parameter",
            "CocSemTypeModParameterSelfParameter": "parameter",
            "CocSemTypeProperty": "field",
            "CocSemTypeModPropertyClassScope": "field",
            "CocSemTypeModPropertyDeclaration": "field",
            "CocSemTypeModPropertyDeclarationClassScope": "field",
            "CocSemTypeModPropertyStatic": "static_field",
            "CocSemTypeModPropertyStaticClassMember": "static_field",
            "CocSemTypeModSelfParameterDeclaration": "parameter",
            "CocSemTypeModSelfParameterDeclarationParameter": "parameter",
            "CocSemTypeModSelfParameterParameter": "parameter",
            "CocSemTypeModTypeDeduced": "type",
            "CocSemTypeModTypeDeducedDefaultLibraryGlobalScope": "type",
            "CocSemTypeModTypeParameterClassScope": "type_parameter",
            "CocSemTypeModTypeParameterDeclaration": "type_parameter",
            "CocSemTypeModTypeParameterDeclarationDefinitionClassScope":
                "type_parameter",
            "CocSemTypeModTypeParameterReadonly": "type_parameter",
            "CocSemTypeTypeParameter": "type_parameter",
            "CocSemTypeVariable": "local_variable",
            "CocSemTypeModVariableDeclaration": "local_variable",
            "CocSemTypeModVariableDeclarationDefinitionFunctionScope":
                "local_variable",
            "CocSemTypeModVariableDeclarationDefinitionReadonlyFunctionScope":
                "local_variable",
            "CocSemTypeModVariableFunctionScope": "local_variable",
            "CocSemTypeModVariableReadonly": "local_variable",
            "CocSemTypeModVariableReadonlyFunctionScope": "local_variable",
        }
        for group, role in expected.items():
            with self.subTest(group=group):
                self.assertEqual(role, catalog.external_group_links.get(group))
                self.assertNotIn(group, catalog.group_links)

        self.assertEqual(
            "INLAY_TEXT_WITHOUT_BACKGROUND",
            catalog.roles["inlay_hint"].keys[0],
        )

    def test_rejects_unknown_mapping_profile(self) -> None:
        with self.assertRaisesRegex(
            icls2vim.ConversionError,
            "unknown mapping profile 'missing'",
        ):
            load_mappings(profiles=("missing",))

    def test_loads_official_markdown_overlay(self) -> None:
        overlay = parse_attribute_overlay(
            REPO_ROOT / "src" / "icls2vim" / "data" / "MarkdownDarcula.xml"
        )
        self.assertTrue(
            {
                "MARKDOWN_BLOCK_QUOTE",
                "MARKDOWN_CODE_BLOCK",
                "MARKDOWN_CODE_SPAN",
                "MARKDOWN_HEADER",
            }
            <= set(overlay)
        )

    def test_effect_type_flags(self) -> None:
        self.assertEqual(
            ["strikethrough"],
            gui_flags(icls2vim.TextStyle(effect_type=3)),
        )
        self.assertEqual(
            ["bold", "undercurl"],
            gui_flags(icls2vim.TextStyle(effect_type=5)),
        )

    def test_can_disable_italic_font_style(self) -> None:
        style = icls2vim.TextStyle(font_type=2, effect_type=1)

        self.assertEqual(["italic", "underline"], gui_flags(style))
        self.assertEqual(
            ["underline"],
            gui_flags(style, disable_italics=True),
        )

    def test_native_cpp_group_links(self) -> None:
        expected = {
            "cBadContinuation": "error",
            "cComment": "comment",
            "cConditional": "keyword",
            "cError": "error",
            "cFormat": "string_escape",
            "cFunction": "function",
            "cFunctionPointer": "function",
            "cLabel": "label",
            "cOperator": "operator",
            "cRepeat": "keyword",
            "cStandardAttribute": "keyword",
            "cTodo": "todo",
            "cppAttributeBracket": "delimiter",
            "cppCast": "keyword",
            "cppModule": "preprocessor",
            "cppOperator": "operator",
            "cppRawStringDelimiter": "delimiter",
            "cppSpecialError": "invalid_escape",
        }
        catalog = load_mappings()
        for group, role in expected.items():
            with self.subTest(group=group):
                self.assertEqual(role, catalog.group_links.get(group))

    def test_native_python_group_links(self) -> None:
        expected = {
            "pythonAsync": "keyword",
            "pythonBoolean": "keyword",
            "pythonBytes": "string",
            "pythonClass": "type",
            "pythonClassVar": "parameter",
            "pythonComment": "comment",
            "pythonConditional": "keyword",
            "pythonConstant": "constant",
            "pythonDecorator": "annotation",
            "pythonDecoratorName": "annotation",
            "pythonEscape": "string_escape",
            "pythonException": "keyword",
            "pythonFString": "string",
            "pythonFStringDelimiter": "string_escape",
            "pythonFunction": "function",
            "pythonInclude": "preprocessor",
            "pythonOperator": "operator",
            "pythonRawString": "string",
            "pythonRepeat": "keyword",
            "pythonStatement": "keyword",
            "pythonString": "string",
            "pythonTodo": "todo",
            "pythonType": "type",
            "pythonUnicodeEscape": "string_escape",
        }
        catalog = load_mappings()
        for group, role in expected.items():
            with self.subTest(group=group):
                self.assertEqual(role, catalog.group_links.get(group))

    def test_native_markdown_group_links(self) -> None:
        expected = {
            "markdownAutomaticLink": "markdown_auto_link",
            "markdownBlockquote": "markdown_blockquote",
            "markdownCodeDelimiter": "delimiter",
            "markdownEscape": "string_escape",
            "markdownError": "error",
            "markdownHeadingDelimiter": "delimiter",
            "markdownLinkText": "markdown_link",
            "markdownListMarker": "keyword",
            "markdownOrderedListMarker": "keyword",
            "markdownRule": "comment",
            "markdownUrl": "markdown_link",
            "markdownUrlTitle": "string",
        }
        catalog = load_mappings()
        self.assertEqual(
            "MARKDOWN_LINK_TEXT",
            catalog.roles["markdown_link"].keys[0],
        )
        self.assertEqual(
            "MARKDOWN_AUTO_LINK",
            catalog.roles["markdown_auto_link"].keys[0],
        )
        for group, role in expected.items():
            with self.subTest(group=group):
                self.assertEqual(role, catalog.group_links.get(group))


class SchemeResolutionTests(unittest.TestCase):
    def test_resolves_three_layer_chain(self) -> None:
        selected, index = icls2vim.load_schemes(SOURCE, PARENTS)
        chain = icls2vim.resolve_chain(selected, index)
        self.assertEqual(["Default", "Darcula", "Islands Dark"], [s.name for s in chain])

    def test_reads_text_metadata(self) -> None:
        selected, _ = icls2vim.load_schemes(SOURCE, PARENTS)
        self.assertEqual("2026.2.4.1.0.0", selected.metadata["ideVersion"])

    def test_resolves_parent_colors(self) -> None:
        selected, index = icls2vim.load_schemes(SOURCE, PARENTS)
        chain = icls2vim.resolve_chain(selected, index)
        selection = icls2vim.lookup_color(chain, "SELECTION_BACKGROUND")
        self.assertIsNotNone(selection)
        self.assertEqual("Darcula", selection[1])

    def test_whole_key_child_style_does_not_merge_parent_fields(self) -> None:
        parent = icls2vim.Scheme(
            name="Parent",
            version="1",
            parent=None,
            metadata={},
            colors={},
            attributes={
                "KEYWORD": icls2vim.AttributeEntry(
                    style=icls2vim.TextStyle(
                        foreground=icls2vim.Rgba(1, 2, 3),
                        background=icls2vim.Rgba(4, 5, 6),
                        font_type=1,
                    )
                )
            },
        )
        child = icls2vim.Scheme(
            name="Child",
            version="1",
            parent="Parent",
            metadata={},
            colors={},
            attributes={
                "KEYWORD": icls2vim.AttributeEntry(
                    style=icls2vim.TextStyle(
                        foreground=icls2vim.Rgba(7, 8, 9),
                    )
                )
            },
        )
        found = icls2vim.lookup_attribute([parent, child], "KEYWORD")
        self.assertIsNotNone(found)
        self.assertEqual("#070809", found[0].foreground.hex)
        self.assertIsNone(found[0].background)
        self.assertEqual(0, found[0].font_type)

    def test_reports_missing_parent(self) -> None:
        child = icls2vim.Scheme(
            name="Child",
            version="1",
            parent="Missing",
            metadata={},
            colors={},
            attributes={},
        )
        with self.assertRaisesRegex(icls2vim.ConversionError, "missing parent"):
            icls2vim.resolve_chain(child, {"Child": child})

    def test_reports_cyclic_parent(self) -> None:
        first = icls2vim.Scheme(
            name="First",
            version="1",
            parent="Second",
            metadata={},
            colors={},
            attributes={},
        )
        second = icls2vim.Scheme(
            name="Second",
            version="1",
            parent="First",
            metadata={},
            colors={},
            attributes={},
        )
        with self.assertRaisesRegex(icls2vim.ConversionError, "cyclic"):
            icls2vim.resolve_chain(first, {"First": first, "Second": second})


class ConversionTests(unittest.TestCase):
    def test_report_path_is_relative_when_inside_working_tree(self) -> None:
        path = Path.cwd() / "colors" / "example.vim"
        self.assertEqual("colors/example.vim", display_path(path))

    def test_generates_theme_and_report(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "colors" / "islands-dark.vim"
            report_path = root / "report.json"
            report = icls2vim.convert_file(
                SOURCE,
                PARENTS,
                output,
                output_name="islands-dark",
                report_path=report_path,
            )
            theme = output.read_text(encoding="utf-8")
            persisted = json.loads(report_path.read_text(encoding="utf-8"))

            self.assertEqual(report.as_dict(), persisted)
            self.assertIn("let g:colors_name = 'islands-dark'", theme)
            self.assertIn(
                "let g:icls2vim_colorscheme = 'islands-dark'",
                theme,
            )
            self.assertIn(
                "highlight Normal guifg=#bcbec4 guibg=#191a1c",
                theme,
            )
            self.assertEqual(str(output), report.output)
            self.assertIn(
                "highlight CursorLine guifg=NONE guibg=#1f2024",
                theme,
            )
            self.assertIn("highlight Visual guifg=#ffffff guibg=#214283", theme)
            self.assertNotIn("highlight! link cppSTLtype", theme)
            self.assertEqual(
                ["Default", "Darcula", "Islands Dark"],
                report.chain,
            )
            self.assertEqual(301, report.counts["attributes"])
            self.assertEqual(130, report.counts["colors"])

    def test_cli_output_dir_places_scheme_in_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output_dir = Path(temporary) / "vim-colors"
            exit_code = icls2vim.main(
                [
                    str(SOURCE),
                    "--output-dir",
                    str(output_dir),
                    "--no-report",
                ]
            )

            self.assertEqual(0, exit_code)
            self.assertTrue((output_dir / "islands-dark.vim").is_file())

    def test_generated_theme_can_disable_italics(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "colors" / "islands-dark.vim"
            icls2vim.convert_file(
                SOURCE,
                PARENTS,
                output,
                output_name="islands-dark",
                disable_italics=True,
            )
            theme = output.read_text(encoding="utf-8")

            self.assertNotIn("gui=italic", theme)
            self.assertNotIn("cterm=italic", theme)
            self.assertIn("gui=underline", theme)

    def test_cli_parses_no_italics(self) -> None:
        args = icls2vim.parse_args(["--no-italics", str(SOURCE)])

        self.assertTrue(args.disable_italics)

    def test_generates_internal_profile_links_only(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "colors" / "islands-dark.vim"
            icls2vim.convert_file(
                SOURCE,
                PARENTS,
                output,
                output_name="islands-dark",
                profiles=(
                    "vim-cpp-modern",
                    "python-enhanced",
                    "semantic-coc",
                ),
            )
            theme = output.read_text(encoding="utf-8")

            self.assertIn("highlight! link pythonBuiltinType Type", theme)
            self.assertIn(
                "highlight! link pythonBuiltinFunc IclsFunctionCall",
                theme,
            )
            self.assertIn(
                "highlight IclsInlayHint guifg=#727782 guibg=NONE",
                theme,
            )
            for group in (
                "CocInlayHint",
                "CocInlayHintType",
                "CocInlayHintParameter",
                "CocSemTypeClass",
                "cBuiltinType",
                "cppSTLtype",
            ):
                with self.subTest(group=group):
                    self.assertNotIn(f"highlight! link {group} ", theme)

    @unittest.skipUnless(shutil.which("vim"), "Vim is required")
    def test_python_profile_reapplies_links_after_native_syntax(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            icls2vim.convert_file(
                SOURCE,
                PARENTS,
                root / "colors" / "islands-dark.vim",
                output_name="islands-dark",
                profiles=("python-enhanced",),
            )
            result = root / "colors.txt"
            script = root / "inspect.vim"
            script.write_text(
                "\n".join(
                    [
                        "set nocompatible",
                        f"set runtimepath^={root}",
                        f"set runtimepath+={REPO_ROOT / 'after'}",
                        "filetype plugin indent on",
                        "let g:icls2vim_profiles = ['python-enhanced']",
                        "syntax on",
                        "colorscheme islands-dark",
                        "enew",
                        "call setline(1, ['int print True None'])",
                        "setlocal filetype=python",
                        "setlocal syntax=python",
                        "syntax sync fromstart",
                        "let s:rows = []",
                        "for s:item in [[1, 'int'], [5, 'print'], [11, 'True'], [16, 'None']]",
                        "  let s:id = synID(1, s:item[0], 1)",
                        "  let s:trans = synIDtrans(s:id)",
                        "  call add(s:rows, join([s:item[1],",
                        "        \\ synIDattr(s:id, 'name'),",
                        "        \\ synIDattr(s:trans, 'name'),",
                        "        \\ synIDattr(s:trans, 'fg#', 'gui')], '|'))",
                        "endfor",
                        f"call writefile(s:rows, {json.dumps(str(result))})",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    str(shutil.which("vim")),
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                capture_output=True,
                text=True,
            )

            self.assertEqual(
                [
                    "int|pythonBuiltinType|Type|#bcbec4",
                    "print|pythonBuiltinFunc|IclsFunctionCall|#bcbec4",
                    "True|pythonBoolean|Statement|#cf8e6d",
                    "None|pythonNone|Statement|#cf8e6d",
                ],
                result.read_text(encoding="utf-8").splitlines(),
            )

    @unittest.skipUnless(shutil.which("vim"), "Vim is required")
    def test_generated_theme_loads_in_vim(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "colors" / "islands-dark.vim"
            icls2vim.convert_file(
                SOURCE,
                PARENTS,
                output,
                output_name="islands-dark",
            )
            script = root / "inspect.vim"
            result = root / "result.txt"
            script.write_text(
                "\n".join(
                    [
                        f"set runtimepath^={root}",
                        "set termguicolors",
                        "colorscheme islands-dark",
                        "let s:rows = []",
                        "for s:group in ['Normal', 'CursorLine', 'Visual', 'LineNr', 'Pmenu']",
                        "  call add(s:rows, join([s:group,",
                        "        \\ synIDattr(synIDtrans(hlID(s:group)), 'fg#', 'gui'),",
                        "        \\ synIDattr(synIDtrans(hlID(s:group)), 'bg#', 'gui')], '|'))",
                        "endfor",
                        "call writefile(s:rows, '" + str(result) + "')",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    "vim",
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                capture_output=True,
                text=True,
            )
            rows = result.read_text(encoding="utf-8").splitlines()

        self.assertEqual(
            [
                "Normal|#bcbec4|#191a1c",
                "CursorLine||#1f2024",
                "Visual|#ffffff|#214283",
                "LineNr|#4b5059|#313335",
                "Pmenu|#bcbec4|#27282b",
            ],
            rows,
        )

    @unittest.skipUnless(shutil.which("vim"), "Vim is required")
    def test_generated_theme_has_256_color_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            output = root / "colors" / "islands-dark.vim"
            icls2vim.convert_file(
                SOURCE,
                PARENTS,
                output,
                output_name="islands-dark",
            )
            script = root / "inspect-cterm.vim"
            result = root / "cterm.txt"
            script.write_text(
                "\n".join(
                    [
                        f"set runtimepath^={root}",
                        "set notermguicolors",
                        "set t_Co=256",
                        "colorscheme islands-dark",
                        "let s:rows = []",
                        "for s:group in ['Normal', 'Statement']",
                        "  call add(s:rows, join([s:group,",
                        "        \\ synIDattr(synIDtrans(hlID(s:group)), 'fg', 'cterm'),",
                        "        \\ synIDattr(synIDtrans(hlID(s:group)), 'bg', 'cterm')], '|'))",
                        "endfor",
                        "call writefile(s:rows, '" + str(result) + "')",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    "vim",
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                capture_output=True,
                text=True,
            )
            rows = result.read_text(encoding="utf-8").splitlines()

        self.assertEqual(
            [
                "Normal|250|234",
                "Statement|173|",
            ],
            rows,
        )


@unittest.skipUnless(shutil.which("vim"), "Vim is required")
class NativeLanguageRenderingTests(unittest.TestCase):
    def test_cpp_tokens_use_native_groups(self) -> None:
        rows = render_tokens(
            "cpp",
            [
                "#define LIMIT 10",
                "#ifndef LIMIT",
                "if (true) {",
                "    return 0;",
                "}",
            ],
            [
                ("define", 1, 2),
                ("ifndef", 2, 2),
                ("if", 3, 1),
                ("true", 3, 5),
                ("return", 4, 5),
            ],
        )
        self.assertEqual(
            [
                "define|cDefine|Define|#b3ae60|",
                "ifndef|cPreCondit|PreProc|#cf8e6d|",
                "if|cConditional|Statement|#cf8e6d|",
                "true|cppBoolean|Statement|#cf8e6d|",
                "return|cStatement|Statement|#cf8e6d|",
            ],
            rows,
        )

    def test_python_tokens_use_native_groups(self) -> None:
        rows = render_tokens(
            "python",
            [
                "@decorator",
                "if value:",
                '    return f"Hello"',
            ],
            [
                ("decorator", 1, 1),
                ("if", 2, 1),
                ("return", 3, 5),
                ("fstring", 3, 12),
            ],
        )
        self.assertEqual(
            [
                "decorator|pythonDecorator|IclsAnnotation|#bbb529|",
                "if|pythonConditional|Statement|#cf8e6d|",
                "return|pythonStatement|Statement|#cf8e6d|",
                "fstring|pythonQuotes|String|#6aab73|",
            ],
            rows,
        )

    def test_markdown_tokens_use_native_groups(self) -> None:
        rows = render_tokens(
            "markdown",
            [
                "# Heading",
                "`code`",
                "[link](https://example.com)",
                "- item",
                "> quote",
            ],
            [
                ("heading", 1, 3),
                ("code", 2, 2),
                ("link", 3, 2),
                ("list", 4, 1),
                ("quote", 5, 1),
            ],
        )
        self.assertEqual(
            [
                "heading|markdownH1|IclsMarkdownHeading|#bbbbbb|#3c3f41",
                "code|markdownCode|IclsMarkdownCode|#a9b7c6|#3c3d3d",
                "link|markdownLinkText|IclsMarkdownLink|#56a8f5|",
                "list|markdownListMarker|Statement|#cf8e6d|",
                "quote|markdownBlockquote|IclsMarkdownBlockquote||#3c3d3d",
            ],
            rows,
        )


@unittest.skipUnless(shutil.which("vim"), "Vim is required")
class PythonEnhancedProfileTests(unittest.TestCase):
    def syntax_groups(self, *, enabled: bool) -> list[str]:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            runtime = root / "runtime"
            (runtime / "syntax").mkdir(parents=True)
            (runtime / "syntax" / "python.vim").write_text(
                "syntax keyword pythonBuiltin int print\n"
                "syntax keyword pythonConstant None\n"
                "let b:current_syntax = 'python'\n",
                encoding="utf-8",
            )
            result = root / "groups.txt"
            script = root / "inspect.vim"
            profile_line = (
                "let g:icls2vim_profiles = ['python-enhanced']"
                if enabled
                else "let g:icls2vim_profiles = []"
            )
            script.write_text(
                "\n".join(
                    [
                        "set nocompatible",
                        f"set runtimepath^={REPO_ROOT}",
                        f"set runtimepath^={runtime}",
                        f"set runtimepath+={REPO_ROOT / 'after'}",
                        "filetype plugin indent on",
                        profile_line,
                        "syntax on",
                        "enew",
                        "call setline(1, ['int print None'])",
                        "setlocal filetype=python",
                        "setlocal syntax=python",
                        "syntax sync fromstart",
                        "call writefile([",
                        "      \\ synIDattr(synID(1, 1, 1), 'name'),",
                        "      \\ synIDattr(synID(1, 5, 1), 'name'),",
                        "      \\ synIDattr(synID(1, 11, 1), 'name'),",
                        f"      \\ ], {json.dumps(str(result))})",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    str(shutil.which("vim")),
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                capture_output=True,
                text=True,
            )
            return result.read_text(encoding="utf-8").splitlines()

    def test_python_profile_splits_builtin_groups(self) -> None:
        self.assertEqual(
            [
                "pythonBuiltinType",
                "pythonBuiltinFunc",
                "pythonNone",
            ],
            self.syntax_groups(enabled=True),
        )

    def test_python_profile_is_inactive_by_default(self) -> None:
        self.assertEqual(
            ["pythonBuiltin", "pythonBuiltin", "pythonConstant"],
            self.syntax_groups(enabled=False),
        )


@unittest.skipUnless(
    shutil.which("vim") and shutil.which("python3"),
    "Vim and Python are required",
)
class VimCommandTests(unittest.TestCase):
    def test_plugin_builds_profiles_from_feature_switches(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            result = root / "profiles.json"
            script = root / "profiles.vim"
            script.write_text(
                "\n".join(
                    [
                        "set nocompatible",
                        f"set runtimepath^={REPO_ROOT}",
                        "let g:icls2vim_enable_cpp_modern = 1",
                        "let g:icls2vim_enable_python_enhanced = 1",
                        "let g:icls2vim_enable_semantic_coc = 1",
                        "runtime plugin/icls2vim.vim",
                        "call writefile([json_encode(g:icls2vim_profiles)], "
                        + json.dumps(str(result))
                        + ")",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    str(shutil.which("vim")),
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                capture_output=True,
                text=True,
            )

            self.assertEqual(
                ["vim-cpp-modern", "python-enhanced", "semantic-coc"],
                json.loads(result.read_text(encoding="utf-8")),
            )

    def test_external_integration_is_opt_in_and_reversible(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            result = root / "integration.json"
            script = root / "integration.vim"
            script.write_text(
                "\n".join(
                    [
                        "set nocompatible",
                        f"set runtimepath^={REPO_ROOT}",
                        "syntax on",
                        "let g:icls2vim_profiles = []",
                        "runtime plugin/icls2vim.vim",
                        "colorscheme islands-dark",
                        "let g:rows = {}",
                        "let g:coc_global_extensions = ['external-coc']",
                        "let g:rows.before = json_encode(hlget('CocInlayHint'))",
                        "let g:rows.before_fg = synIDattr("
                        "synIDtrans(hlID('CocInlayHintType')), 'fg#', 'gui')",
                        "highlight CocInlayHint guifg=#112233 guibg=NONE "
                        "guisp=NONE gui=NONE",
                        "let g:baseline = json_encode(hlget('CocInlayHint'))",
                        "ICls2VimProfileEnable semantic-coc",
                        "let g:rows.enabled = "
                        "index(g:icls2vim_profiles, 'semantic-coc') >= 0",
                        "let g:rows.enabled_fg = synIDattr("
                        "synIDtrans(hlID('CocInlayHintType')), 'fg#', 'gui')",
                        "let g:rows.enabled_bg = synIDattr("
                        "synIDtrans(hlID('CocInlayHintType')), 'bg#', 'gui')",
                        "ICls2VimProfileDisable semantic-coc",
                        "let g:rows.disabled = "
                        "index(g:icls2vim_profiles, 'semantic-coc') < 0",
                        "let g:rows.restored = "
                        "json_encode(hlget('CocInlayHint')) ==# g:baseline",
                        "let g:rows.coc_config = g:coc_global_extensions",
                        f"call writefile([json_encode(g:rows)], "
                        f"{json.dumps(str(result))})",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    str(shutil.which("vim")),
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                capture_output=True,
                text=True,
            )

            rows = json.loads(result.read_text(encoding="utf-8"))
            self.assertNotEqual("#727782", rows["before_fg"])
            self.assertTrue(rows["enabled"])
            self.assertEqual("#727782", rows["enabled_fg"])
            self.assertEqual("", rows["enabled_bg"])
            self.assertTrue(rows["disabled"])
            self.assertTrue(rows["restored"])
            self.assertEqual(["external-coc"], rows["coc_config"])

    def test_external_integration_syncs_when_theme_precedes_plugin_load(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            result = root / "startup-order.json"
            script = root / "startup-order.vim"
            script.write_text(
                "\n".join(
                    [
                        "set nocompatible",
                        f"set runtimepath^={REPO_ROOT}",
                        "syntax on",
                        "let g:icls2vim_profiles = ['semantic-coc']",
                        "colorscheme islands-dark",
                        "runtime plugin/icls2vim.vim",
                        "let g:rows = {",
                        "      \\ 'status': icls2vim#integration#status(),",
                        "      \\ 'inlay': hlget('CocInlayHint'),",
                        "      \\ 'type': hlget('CocInlayHintType'),",
                        "      \\ }",
                        f"call writefile([json_encode(g:rows)], "
                        f"{json.dumps(str(result))})",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    str(shutil.which("vim")),
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                capture_output=True,
                text=True,
            )

            rows = json.loads(result.read_text(encoding="utf-8"))
            self.assertEqual(["semantic-coc"], rows["status"]["active"])
            self.assertEqual("IclsInlayHint", rows["inlay"][0]["linksto"])
            self.assertEqual("IclsInlayHint", rows["type"][0]["linksto"])

    def test_external_integration_reapplies_when_same_theme_reloads(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            result = root / "theme-reload.json"
            script = root / "theme-reload.vim"
            script.write_text(
                "\n".join(
                    [
                        "set nocompatible",
                        f"set runtimepath^={REPO_ROOT}",
                        "syntax on",
                        "let g:icls2vim_profiles = ['semantic-coc']",
                        "colorscheme islands-dark",
                        "runtime plugin/icls2vim.vim",
                        "let g:rows = {'before': hlget('CocInlayHint')}",
                        "colorscheme islands-dark",
                        "let g:rows.after = hlget('CocInlayHint')",
                        "let g:rows.status = icls2vim#integration#status()",
                        f"call writefile([json_encode(g:rows)], "
                        f"{json.dumps(str(result))})",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    str(shutil.which("vim")),
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                capture_output=True,
                text=True,
            )

            rows = json.loads(result.read_text(encoding="utf-8"))
            self.assertEqual("IclsInlayHint", rows["before"][0]["linksto"])
            self.assertEqual("IclsInlayHint", rows["after"][0]["linksto"])
            self.assertEqual(["semantic-coc"], rows["status"]["active"])

    def test_external_integration_detaches_when_theme_changes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            colors = root / "colors"
            colors.mkdir()
            (colors / "other.vim").write_text(
                "highlight clear\nlet g:colors_name = 'other'\n",
                encoding="utf-8",
            )
            result = root / "theme-switch.json"
            script = root / "theme-switch.vim"
            script.write_text(
                "\n".join(
                    [
                        "set nocompatible",
                        f"set runtimepath^={root}",
                        f"set runtimepath^={REPO_ROOT}",
                        "syntax on",
                        "let g:icls2vim_profiles = ['semantic-coc']",
                        "runtime plugin/icls2vim.vim",
                        "colorscheme islands-dark",
                        "let g:rows = {}",
                        "let g:rows.active_fg = synIDattr("
                        "synIDtrans(hlID('CocInlayHintType')), 'fg#', 'gui')",
                        "colorscheme other",
                        "let g:rows.other_fg = synIDattr("
                        "synIDtrans(hlID('CocInlayHintType')), 'fg#', 'gui')",
                        f"call writefile([json_encode(g:rows)], "
                        f"{json.dumps(str(result))})",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    str(shutil.which("vim")),
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                capture_output=True,
                text=True,
            )

            rows = json.loads(result.read_text(encoding="utf-8"))
            self.assertEqual("#727782", rows["active_fg"])
            self.assertNotEqual("#727782", rows["other_fg"])

    def capture_vim_error(self, script_lines: list[str]) -> str:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            script = root / "run-command.vim"
            vim_error = root / "vim-error.txt"
            script.write_text(
                "\n".join(
                    [
                        f"set runtimepath^={REPO_ROOT}",
                        "runtime plugin/icls2vim.vim",
                        "try",
                        *script_lines,
                        "catch",
                        "  call writefile([v:exception], '" + str(vim_error) + "')",
                        "endtry",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    str(shutil.which("vim")),
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                capture_output=True,
                text=True,
            )
            return vim_error.read_text(encoding="utf-8").strip()

    def test_vim_command_reports_missing_source_path(self) -> None:
        error = self.capture_vim_error(["ICls2Vim /path/to/Theme.icls"])

        self.assertIn(
            "source file is missing or unreadable: /path/to/Theme.icls",
            error,
        )

    def test_vim_command_reports_missing_current_buffer(self) -> None:
        error = self.capture_vim_error(["enew", "ICls2Vim"])

        self.assertIn(
            "no source file; pass an .icls path or open a saved file",
            error,
        )

    def test_vim_command_converts_local_icls(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            colors_dir = root / "colors"
            tools_dir = root / "tools"
            tools_dir.mkdir()
            (tools_dir / "python3").symlink_to(shutil.which("python3"))
            vim = shutil.which("vim")
            script = root / "run-command.vim"
            vim_error = root / "vim-error.txt"
            script.write_text(
                "\n".join(
                    [
                        f"set runtimepath^={REPO_ROOT}",
                        "filetype plugin indent on",
                        "syntax on",
                        "runtime plugin/icls2vim.vim",
                        f"let g:icls2vim_colors_dir = '{colors_dir}'",
                        "let g:icls2vim_profiles = "
                        "['vim-cpp-modern', 'python-enhanced', 'semantic-coc']",
                        "let g:icls2vim_disable_italics = 1",
                        f"ICls2Vim {SOURCE}",
                        "call writefile([v:errmsg], '" + str(vim_error) + "')",
                        "qa!",
                    ]
                ),
                encoding="utf-8",
            )
            subprocess.run(
                [
                    str(vim),
                    "-Nu",
                    "NONE",
                    "-i",
                    "NONE",
                    "-n",
                    "-X",
                    "-es",
                    "-S",
                    str(script),
                ],
                check=True,
                cwd=root,
                env={
                    **os.environ,
                    "PATH": str(tools_dir),
                },
                capture_output=True,
                text=True,
            )
            output = colors_dir / "islands-dark.vim"
            self.assertTrue(output.is_file())
            self.assertIn(
                "let g:colors_name = 'islands-dark'",
                output.read_text(encoding="utf-8"),
            )
            self.assertIn(
                "highlight! link pythonBuiltinType Type",
                output.read_text(encoding="utf-8"),
            )
            self.assertNotIn(
                "highlight! link cBuiltinType ",
                output.read_text(encoding="utf-8"),
            )
            self.assertNotIn(
                "highlight! link CocSemTypeClass ",
                output.read_text(encoding="utf-8"),
            )
            self.assertNotIn(
                "gui=italic",
                output.read_text(encoding="utf-8"),
            )
            self.assertEqual(
                "",
                vim_error.read_text(encoding="utf-8").strip(),
            )


if __name__ == "__main__":
    unittest.main()
