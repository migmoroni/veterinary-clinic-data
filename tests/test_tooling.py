from __future__ import annotations

import contextlib
import importlib.metadata
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from markdown_it import MarkdownIt

from tools.testing import run
from vet_knowledge.io import read_json
from vet_knowledge.schemas import SchemaStore

REPO = Path(__file__).resolve().parents[1]


class ToolingTests(unittest.TestCase):
    def test_runner_rejects_empty_suite(self) -> None:
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(run(folder, "test_missing.py"), 1)

    def test_runner_rejects_skipped_case(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test_skipped_contract.py"
            path.write_text(
                "import unittest\nclass Case(unittest.TestCase):\n"
                ' @unittest.skip("skip")\n def test_required(self): pass\n'
            )
            result = subprocess.run(
                [sys.executable, "-m", "tools.testing", "--directory", folder],
                cwd=REPO,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("ignorados", result.stdout)

    def test_locked_environment_matches_reviewed_versions(self) -> None:
        pins: dict[str, str] = {}
        for name in ("requirements.txt", "requirements-dev.txt"):
            for line in (REPO / name).read_text().splitlines():
                if not line or line.startswith(("#", "-r ")):
                    continue
                match = re.fullmatch(
                    r"([A-Za-z0-9_-]+)==([0-9.]+) --hash=sha256:([a-f0-9]{64})", line
                )
                self.assertIsNotNone(match, line)
                assert match is not None
                package, version = match[1], match[2]
                self.assertNotIn(package, pins)
                pins[package] = version
                self.assertEqual(importlib.metadata.version(package), version)
        self.assertTrue({"jsonschema", "markdown-it-py", "ruff", "mypy"} <= pins.keys())
        installed = {
            d.metadata["Name"].replace("_", "-").lower() for d in importlib.metadata.distributions()
        }
        self.assertEqual(installed - {"pip", "vet-knowledge"}, pins.keys())

    def test_authoring_snippet_matches_common_and_fixture_schema(self) -> None:
        raw = read_json(REPO, ".vscode/knowledge.code-snippets")
        assert isinstance(raw, dict)
        entry = raw["Knowledge entity"]
        assert isinstance(entry, dict) and isinstance(entry["body"], list)
        lines = entry["body"]
        assert all(isinstance(line, str) for line in lines)
        body = "\n".join(str(line) for line in lines)
        expanded = re.sub(r"\$\{[0-9]+:([^}]+)\}", lambda match: match[1], body)
        expanded = expanded.replace("choose-profile", "test.record").replace(
            "$UUID", "429b2032-878c-4698-a50b-d436506bed4d"
        )
        store = SchemaStore(fixture_root=REPO)
        store.validator("tests/contracts/record.schema.json").validate(json.loads(expanded))
        settings = read_json(REPO, ".vscode/settings.json")
        assert isinstance(settings, dict)
        self.assertIs(settings["json.schemaDownload.enable"], False)

    def test_document_links_resolve_using_commonmark(self) -> None:
        parser = MarkdownIt("commonmark", {"html": False})
        documents = [
            REPO / "README.md",
            REPO / "knowledge/README.md",
            REPO / "knowledge-test/README.md",
            REPO / "knowledge-authoring.md",
            REPO / "docs/knowledge-test-organization.md",
            REPO / "docs/common-contract.md",
            REPO / "docs/shared-contract.md",
            REPO / "docs/life-contract.md",
            REPO / "docs/descriptive-taxonomies.md",
            REPO / "docs/substances-contract.md",
            REPO / "docs/substance-taxonomies.md",
            REPO / "authoring/models/substance-classification.md",
            REPO / "docs/conditions-contract.md",
            REPO / "docs/catalog-contract.md",
            REPO / "docs/product-regulatory.md",
            REPO / "authoring/models/product-regulatory.md",
            REPO / "docs/editorial-contract.md",
            REPO / "docs/protocols-contract.md",
            REPO / "authoring/examples/protocols/README.md",
            REPO / "authoring/models/protocol.md",
            REPO / "authoring/models/life-entry.md",
            REPO / "authoring/models/life-taxon.md",
            REPO / "authoring/models/life-breed-classification.md",
            REPO / "authoring/examples/life/README.md",
            REPO / "authoring/examples/editorial/README.md",
            REPO / "authoring/examples/catalog/README.md",
            REPO / "authoring/models/condition-monograph.md",
            REPO / "authoring/examples/conditions/README.md",
            REPO / "docs/toolchain.md",
            REPO / "docs/validator-package.md",
            REPO / "docs/validator-inventory.md",
            REPO / "docs/dependency-review.md",
            REPO / "docs/knowledge-standards.md",
            *sorted((REPO / "docs/plans/knowledge-reform").rglob("*.md")),
            *sorted((REPO / "docs/plans/knowledge-validator").rglob("*.md")),
        ]
        checked = 0
        for document in documents:
            for token in parser.parse(document.read_text()):
                for child in token.children or []:
                    if child.type != "link_open":
                        continue
                    href = child.attrGet("href")
                    assert isinstance(href, str)
                    if ":" in href or href.startswith("#"):
                        continue
                    target = document.parent / href.split("#", 1)[0]
                    self.assertTrue(target.exists(), (document, href))
                    checked += 1
        self.assertGreater(checked, 20)

    def test_markdown_configuration_treats_html_as_text(self) -> None:
        parser = MarkdownIt("commonmark", {"html": False})
        rendered = parser.render("<script>alert(1)</script>")
        self.assertNotIn("<script>", rendered)
        self.assertIn("&lt;script&gt;", rendered)
