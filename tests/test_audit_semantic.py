from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tools"))

import audit_semantic  # noqa: E402


class SemanticAuditTests(unittest.TestCase):
    def test_loads_semantic_coc_groups(self) -> None:
        groups = audit_semantic.load_mapped_groups(
            REPO_ROOT / "src" / "icls2vim" / "data" / "mappings.json"
        )

        self.assertIn("CocSemTypeClass", groups)
        self.assertIn("CocSemTypeModFunctionDeclaration", groups)
        self.assertIn("CocSemTypeFunction", groups)
        self.assertIn("CocSemTypeMethod", groups)

    @unittest.skipUnless(shutil.which("vim"), "Vim is required")
    def test_rejects_an_audit_with_no_observed_groups(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            vimrc = root / "vimrc"
            vimrc.write_text(
                "\n".join(
                    [
                        "set nocompatible",
                        "let g:coc_service_initialized = 1",
                        "function! CocHasProvider(name) abort",
                        "  return 1",
                        "endfunction",
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            source = root / "empty.cpp"
            source.write_text("int value = 0;\n", encoding="utf-8")

            groups, error = audit_semantic.audit_file(
                str(shutil.which("vim")),
                vimrc,
                root,
                source,
                10,
            )

            self.assertEqual({}, groups)
            self.assertEqual("no CocSem semantic groups observed", error)


if __name__ == "__main__":
    unittest.main()
