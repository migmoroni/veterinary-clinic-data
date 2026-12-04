from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import ClassVar
from unittest.mock import patch

from vet_knowledge.io import Diagnostic, InputError, JSONValue, read_json, safe_relative
from vet_knowledge.model import Facts, Reference, Report
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import validate
from vet_knowledge.values import interval_errors

REPO = Path(__file__).resolve().parents[1]


def fixture_facts(value: dict[str, JSONValue]) -> Facts:
    data = value["data"]
    assert isinstance(data, dict)
    references: tuple[Reference, ...] = ()
    errors: tuple[tuple[str, str, str], ...] = ()
    if "related" in data:
        related = data["related"]
        assert isinstance(related, dict)
        assert isinstance(related["id"], str) and isinstance(related["profile"], str)
        references = (Reference("/data/related", related["id"], related["profile"]),)
    if "range" in data:
        interval = data["range"]
        assert isinstance(interval, dict)
        errors = interval_errors(interval, "/data/range")
    return Facts(references, errors)


class CommonTests(unittest.TestCase):
    store: ClassVar[SchemaStore]
    catalog: ClassVar[Catalog]
    sample: ClassVar[JSONValue]

    @classmethod
    def setUpClass(cls) -> None:
        cls.store = SchemaStore(fixture_root=REPO)
        cls.catalog = Catalog(cls.store, REPO / "tests/contracts/profiles.json")
        cls.sample = read_json(REPO, "tests/fixtures/common/knowledge/example/_entity.json")
        assert isinstance(cls.sample, dict)

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name) / "knowledge"
        self.root.mkdir()
        (self.root.parent / "knowledge-taxonomies").mkdir()
        assert isinstance(self.sample, dict)
        self.value: dict[str, JSONValue] = copy.deepcopy(self.sample)

    def write(self, value: JSONValue, folder: str = "example") -> Path:
        path = self.root / folder / "_entity.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
        return path

    def report(
        self, mode: str = "authoring", ids: tuple[str, ...] = (), locale: str | None = None
    ) -> Report:
        return validate(
            self.root,
            self.catalog,
            mode=mode,
            ids=ids,
            locale=locale,
            inspectors={"test.record": fixture_facts},
        )

    def assert_error(self, code: str, pointer: str | None = None) -> Diagnostic:
        report = self.report()
        self.assertFalse(report.valid)
        errors = [error for error in report.diagnostics if error.code == code]
        self.assertTrue(errors, report.to_dict())
        error = errors[0]
        self.assertEqual(error.file, "knowledge/example/_entity.json")
        if pointer is not None:
            self.assertEqual(error.pointer, pointer)
        return error

    def test_valid_authoring(self) -> None:
        self.write(self.value)
        report = self.report()
        self.assertTrue(report.valid, report.to_dict())
        self.store.validator("contracts/validation/report.schema.json").validate(report.to_dict())

    def test_schema_branch_diagnostic_keeps_code_without_dumping_entity(self) -> None:
        errors = self.store.errors(
            "contracts/knowledge/profiles/product.schema.json",
            {
                "id": "product",
                "profile": "catalog.product",
                "schemaVersion": 1,
                "localizedContent": {"name": {"en-US": "x" * 900}},
                "data": {
                    "kind": "general",
                    "formulation": {"kind": "single", "padding": "x" * 1001},
                },
            },
            "knowledge/catalog/products/editorial/product/_entity.json",
        )
        report = Report("authoring", 0, 0, tuple(errors))
        branch = next(d for d in report.diagnostics if d.code == "schema.not")
        self.assertEqual(branch.pointer, "/data")
        self.assertNotIn("x" * 900, branch.message)
        self.assertFalse(report.truncated)

    def test_unknown_field(self) -> None:
        self.value["surprise"] = 1
        self.write(self.value)
        self.assert_error("schema.additional_properties", "")

    def test_unknown_data_field(self) -> None:
        self.value["data"] = {"surprise": 1}
        self.write(self.value)
        self.assert_error("schema.additional_properties", "/data")

    def test_missing_identifier_system(self) -> None:
        self.value["identifiers"] = [{"value": "0001"}]
        self.write(self.value)
        self.assert_error("schema.required", "/identifiers/0")

    def test_invalid_uri(self) -> None:
        for uri in ("relative/path", "https://", "https://example.org/%ZZ", "urn:", "https://a b"):
            with self.subTest(uri=uri):
                self.value["identifiers"] = [{"system": uri, "value": "1"}]
                self.write(self.value)
                self.assertFalse(self.report().valid)

    def test_unknown_profile(self) -> None:
        self.value["profile"] = "missing.profile"
        self.write(self.value)
        self.assert_error("profile.unknown", "/profile")

    def test_unknown_version(self) -> None:
        self.value["schemaVersion"] = 2
        self.write(self.value)
        self.assert_error("profile.version", "/schemaVersion")

    def test_null_is_not_absence(self) -> None:
        self.value["identifiers"] = None
        self.write(self.value)
        self.assert_error("schema.type", "/identifiers")

    def test_locale_is_explicit(self) -> None:
        self.value["localizedContent"] = {"name": {"de-DE": "Name"}}
        self.write(self.value)
        self.assert_error("schema.additional_properties", "/localizedContent/name")

    def test_whitespace_name_rejected(self) -> None:
        self.value["localizedContent"] = {"name": {"pt-BR": " \n\t"}}
        self.write(self.value)
        self.assert_error("schema.pattern", "/localizedContent/name/pt-BR")

    def test_incomplete_authoring_allowed(self) -> None:
        self.value["localizedContent"] = {"name": {}}
        self.write(self.value)
        self.assertTrue(self.report().valid)
        report = self.report("publication", ("example-entity",), "pt-BR")
        self.assertEqual(report.diagnostics[0].code, "publication.translation")

    def test_publication_locale_no_fallback(self) -> None:
        self.write(self.value)
        self.assertTrue(self.report("publication", ("example-entity",), "en-US").valid)
        report = self.report("publication", ("example-entity",), "es-ES")
        self.assertFalse(report.valid)
        self.assertTrue(
            any(e.pointer == "/localizedContent/name/es-ES" for e in report.diagnostics)
        )

    def test_publication_requires_selection(self) -> None:
        self.write(self.value)
        self.assertTrue(
            any(
                e.code == "publication.selection"
                for e in self.report("publication", locale="pt-BR").diagnostics
            )
        )

    def test_publication_rejects_missing_repeated_and_empty_ids(self) -> None:
        self.write(self.value)
        for ids in (("missing",), ("example-entity", "example-entity"), ("",)):
            with self.subTest(ids=ids):
                self.assertFalse(self.report("publication", ids, "pt-BR").valid)

    def test_publication_requires_supported_locale(self) -> None:
        self.write(self.value)
        for locale in (None, "de-DE"):
            with self.subTest(locale=locale):
                self.assertFalse(self.report("publication", ("example-entity",), locale).valid)

    def test_authoring_rejects_publication_options(self) -> None:
        self.write(self.value)
        self.assertFalse(self.report(ids=("example-entity",)).valid)
        self.assertFalse(self.report(locale="pt-BR").valid)

    def test_global_duplicate_id(self) -> None:
        self.write(self.value)
        self.write(self.value, "other")
        report = self.report()
        self.assertFalse(report.valid)
        self.assertTrue(
            any(
                e.code == "id.duplicate" and e.related_id == "example-entity"
                for e in report.diagnostics
            )
        )

    def test_source_ids_local_and_unique(self) -> None:
        self.write(self.value)
        other = copy.deepcopy(self.value)
        other["id"] = "second"
        self.write(other, "other")
        self.assertTrue(self.report().valid)
        sources = self.value["sources"]
        assert isinstance(sources, list)
        sources.append(copy.deepcopy(sources[0]))
        self.write(self.value)
        self.assert_error("source.duplicate", "/sources/1/id")

    def test_identifier_source_must_exist_locally(self) -> None:
        self.value["identifiers"] = [
            {"system": "https://example.org", "value": "01", "sourceId": "missing"}
        ]
        self.write(self.value)
        self.assert_error("reference.source", "/identifiers/0/sourceId")

    def test_duplicate_external_identifier(self) -> None:
        self.value["identifiers"] = [
            {"system": "https://example.org", "value": "01"},
            {"system": "https://example.org", "value": "01", "version": "v1"},
        ]
        self.write(self.value)
        self.assertTrue(self.report().valid)
        self.value["identifiers"] = [
            {"system": "https://example.org", "value": "01"},
            {"system": "https://example.org", "value": "01", "sourceId": "reference-a"},
        ]
        self.write(self.value)
        self.assert_error("identifier.duplicate", "/identifiers/1")

    def test_invalid_date_asserted(self) -> None:
        self.value["sources"] = [{"id": "s", "title": "Test", "published": "2026-02-30"}]
        self.value["identifiers"] = []
        self.write(self.value)
        self.assert_error("schema.format", "/sources/0/published")

    def test_reference_resolution_and_closed_selection(self) -> None:
        self.value["data"] = {"related": {"id": "target", "profile": "test.record"}}
        self.write(self.value)
        self.assert_error("reference.missing", "/data/related")
        target = copy.deepcopy(self.value)
        target["id"] = "target"
        target["data"] = {}
        self.write(target, "target")
        self.assertTrue(self.report().valid)
        self.assertFalse(self.report("publication", ("example-entity",), "pt-BR").valid)
        self.assertTrue(self.report("publication", ("example-entity", "target"), "pt-BR").valid)
        self.value["data"] = {"related": {"id": "target", "profile": "other.profile"}}
        self.write(self.value)
        self.assert_error("reference.profile", "/data/related")

    def test_quantity_and_interval_contracts(self) -> None:
        invalid: tuple[dict[str, JSONValue], ...] = (
            {"measurement": {"value": 1, "unit": "banana"}},
            {"measurement": {"value": "1", "unit": "kg"}},
            {"range": {"unit": "kg"}},
            {"range": {"min": 3, "max": 2, "unit": "kg"}},
        )
        for data in invalid:
            with self.subTest(data=data):
                self.value["data"] = data
                self.write(self.value)
                self.assertFalse(self.report().valid)
        valid: tuple[dict[str, JSONValue], ...] = (
            {"range": {"min": 0, "unit": "kg"}},
            {"range": {"max": 1, "unit": "kg"}},
        )
        for data in valid:
            self.value["data"] = data
            self.write(self.value)
            self.assertTrue(self.report().valid)

    def test_key_order_and_folder_do_not_change_identity(self) -> None:
        old = self.write(self.value)
        self.assertTrue(self.report().valid)
        old.parent.rename(self.root / "renamed")
        new = self.root / "renamed/_entity.json"
        new.write_text(json.dumps(dict(reversed(list(self.value.items())))))
        self.assertTrue(self.report("publication", ("example-entity",), "pt-BR").valid)
        self.assertEqual(read_json(self.root, "renamed/_entity.json"), self.value)

    def test_editing_content_does_not_change_contract_version(self) -> None:
        self.value["localizedContent"] = {"name": {"pt-BR": "Outro nome"}}
        self.write(self.value)
        self.assertTrue(self.report().valid)
        self.assertEqual(self.value["schemaVersion"], 1)

    def test_duplicate_json_key_at_nested_pointer(self) -> None:
        path = self.write(self.value)
        path.write_text('{"data":{"x/y":{"~name":1,"~name":2}}}')
        self.assert_error("json.duplicate_key", "/data/x~1y/~0name")

    def test_nonfinite_numbers_rejected_with_pointer(self) -> None:
        path = self.write(self.value)
        for token in ("NaN", "Infinity", "-Infinity", "1e9999"):
            with self.subTest(token=token):
                path.write_text('{"data":{"number":' + token + "}}")
                self.assert_error("json.nonfinite", "/data/number")

    def test_invalid_json_line_and_column(self) -> None:
        path = self.write(self.value)
        path.write_text('{\n "a": }')
        error = self.assert_error("json.syntax", "")
        self.assertEqual(error.line, 2)
        self.assertIsNotNone(error.column)

    def test_invalid_utf8(self) -> None:
        self.write(self.value).write_bytes(b"\xff")
        self.assert_error("json.encoding", "")

    def test_json_size_and_depth_limits(self) -> None:
        path = self.write(self.value)
        with patch("vet_knowledge.io.MAX_JSON_BYTES", 5):
            self.assert_error("limit.bytes", "")
        path.write_text("[" * 66 + "0" + "]" * 66)
        self.assert_error("limit.depth")

    def test_forbidden_id_newline(self) -> None:
        self.value["id"] = "example\n"
        self.write(self.value)
        self.assertFalse(self.report().valid)

    def test_path_escape_and_absolute_paths(self) -> None:
        for name in (
            "../outside.json",
            "/etc/passwd",
            "a/../../outside",
            "C:\\outside",
            "a\\b",
            "https://example.org/x",
            "",
        ):
            with self.subTest(name=name), self.assertRaises(InputError):
                safe_relative(name)

    def test_symlinks_to_file_directory_and_exclusion_rejected(self) -> None:
        self.write(self.value)
        outside = Path(self.temporary.name) / "outside"
        outside.mkdir()
        for name in ("linked", ".work", "_entity.json"):
            with self.subTest(name=name):
                link = self.root / name
                link.symlink_to(outside, target_is_directory=True)
                self.assertTrue(any(e.code == "path.symlink" for e in self.report().diagnostics))
                link.unlink()

    def test_root_symlink_and_wrong_root_name_rejected(self) -> None:
        self.write(self.value)
        linked = Path(self.temporary.name) / "linked"
        linked.symlink_to(self.root, target_is_directory=True)
        for root in (linked, Path(self.temporary.name)):
            self.assertFalse(validate(root, self.catalog).valid)

    def test_json_reader_refuses_symlink_parent(self) -> None:
        path = self.write(self.value)
        (self.root / "shortcut").symlink_to(path.parent, target_is_directory=True)
        with self.assertRaises(InputError):
            read_json(self.root, "shortcut/_entity.json")

    def test_outside_backups_not_scanned_and_technical_directory_excluded(self) -> None:
        self.write(self.value)
        for directory in (
            Path(self.temporary.name) / "backups",
            Path(self.temporary.name) / "nao-usar",
            self.root / ".work",
            self.root / ".git",
        ):
            directory.mkdir()
            (directory / "_entity.json").write_text("invalid")
        self.assertTrue(self.report().valid)

    def test_reserved_directory_and_unknown_file_rejected(self) -> None:
        self.write(self.value)
        (self.root / "_unexpected").mkdir()
        self.assertTrue(any(e.code == "path.reserved" for e in self.report().diagnostics))
        (self.root / "_unexpected").rmdir()
        (self.root / "unknown.json").write_text("{}")
        self.assertTrue(any(e.code == "path.file" for e in self.report().diagnostics))

    def test_editorial_has_explicit_owner_and_root_registry(self) -> None:
        self.write(self.value)
        for name in ("_content", "_media"):
            folder = self.root / name
            folder.mkdir()
            self.assertTrue(any(e.code == "path.owner" for e in self.report().diagnostics))
            folder.rmdir()
        (self.root / "example/_standards").mkdir()
        self.assertTrue(any(e.code == "path.reserved" for e in self.report().diagnostics))

    def test_readme_is_allowed(self) -> None:
        self.write(self.value)
        (self.root / "README.md").write_text("Guia")
        self.assertTrue(self.report().valid)

    def test_empty_source_and_limits_fail(self) -> None:
        self.assertFalse(self.report().valid)
        self.write(self.value)
        with patch("vet_knowledge.validation.MAX_ENTITIES", 0):
            self.assertFalse(self.report().valid)
        with patch("vet_knowledge.validation.MAX_ENTRIES", 0):
            self.assertFalse(self.report().valid)

    def test_production_registry_cannot_use_test_profile(self) -> None:
        self.write(self.value)
        production = Catalog(SchemaStore())
        self.assertFalse(validate(self.root, production).valid)

    def test_cli_reports_json_failure_and_usage_error(self) -> None:
        self.write(self.value)
        command = [sys.executable, "-m", "vet_knowledge", "validate", "--root", str(self.root)]
        result = subprocess.run(command, cwd=REPO, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "invalid")
        self.assertEqual(report["report"]["diagnostics"][0]["code"], "profile.unknown")
        self.store.validator("contracts/validation/response.schema.json").validate(report)
        result = subprocess.run(
            [*command, "--registry", "tests/contracts/profiles.json"],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)

    def test_schema_remote_reference_rejected_without_network(self) -> None:
        temp = Path(self.temporary.name) / "schemas"
        shutil.copytree(SchemaStore().root / "contracts", temp / "contracts")
        path = temp / "contracts/knowledge/common/id.schema.json"
        path.write_text(
            json.dumps(
                {
                    "$schema": "https://json-schema.org/draft/2020-12/schema",
                    "$ref": "https://example.org/remote",
                }
            )
        )
        with patch("socket.socket", side_effect=AssertionError("Rede proibida")):
            with self.assertRaises(InputError) as caught:
                SchemaStore(temp)
        self.assertEqual(caught.exception.diagnostic.code, "schema.reference")

    def test_local_schema_missing_reference_and_duplicate_registry_fail(self) -> None:
        temp = Path(self.temporary.name) / "schemas"
        shutil.copytree(SchemaStore().root / "contracts", temp / "contracts")
        path = temp / "contracts/knowledge/common/id.schema.json"
        path.write_text(
            json.dumps(
                {
                    "$schema": "https://json-schema.org/draft/2020-12/schema",
                    "$ref": "missing.schema.json",
                }
            )
        )
        with self.assertRaises(InputError):
            SchemaStore(temp)
        registry = Path(self.temporary.name) / "profiles.json"
        binding = {
            "profile": "test.record",
            "schemaVersion": 1,
            "schema": "tests/contracts/record.schema.json",
        }
        registry.write_text(json.dumps({"schemaVersion": 1, "profiles": [binding, binding]}))
        # Registro precisa pertencer à raiz de contratos; não há abertura arbitrária.
        with self.assertRaises((InputError, ValueError)):
            Catalog(self.store, registry)

    def test_all_validation_works_offline(self) -> None:
        self.write(self.value)
        with patch("socket.socket", side_effect=AssertionError("Rede proibida")):
            store = SchemaStore(fixture_root=REPO)
            catalog = Catalog(store, REPO / "tests/contracts/profiles.json")
            report = validate(self.root, catalog, inspectors={"test.record": fixture_facts})
            self.assertTrue(report.valid, report.to_dict())

    def test_source_mutation_during_read_fails(self) -> None:
        import os

        path = self.write(self.value)
        original = os.fstat
        calls = 0

        def changing_stat(descriptor: int) -> os.stat_result:
            nonlocal calls
            status = original(descriptor)
            calls += 1
            if calls == 1:
                path.write_text("{}")
            return status

        with patch("vet_knowledge.io.os.fstat", side_effect=changing_stat):
            with self.assertRaises(InputError) as caught:
                read_json(self.root, "example/_entity.json")
        self.assertEqual(caught.exception.diagnostic.code, "source.changed")

    def test_registry_duplicate_profiles_rejected(self) -> None:
        temp = Path(self.temporary.name) / "contracts-repository"
        shutil.copytree(SchemaStore().root / "contracts", temp / "contracts")
        shutil.copytree(REPO / "tests/contracts", temp / "tests/contracts")
        path = temp / "tests/contracts/profiles.json"
        raw = read_json(temp, "tests/contracts/profiles.json")
        assert isinstance(raw, dict) and isinstance(raw["profiles"], list)
        raw["profiles"].insert(1, copy.deepcopy(raw["profiles"][0]))
        path.write_text(json.dumps(raw))
        with self.assertRaises(InputError) as caught:
            Catalog(SchemaStore(temp, fixture_root=temp), path)
        self.assertEqual(caught.exception.diagnostic.code, "profile.duplicate")
        self.assertEqual(caught.exception.diagnostic.pointer, "/profiles/1")

    def test_integer_valued_json_number_is_valid_version(self) -> None:
        self.value["schemaVersion"] = 1.0
        self.write(self.value)
        self.assertTrue(self.report().valid)

    def test_selected_invalid_id_is_reportable(self) -> None:
        self.write(self.value)
        for ids in (("",), ("bad id",), ("x" * 201,)):
            with self.subTest(ids=ids):
                report = self.report("publication", ids, "pt-BR")
                self.assertFalse(report.valid)
                self.store.validator("contracts/validation/report.schema.json").validate(
                    report.to_dict()
                )

    def test_schema_unknown_format_rejected(self) -> None:
        temp = Path(self.temporary.name) / "contracts-repository"
        shutil.copytree(SchemaStore().root / "contracts", temp / "contracts")
        path = temp / "contracts/knowledge/common/id.schema.json"
        raw = read_json(temp, "contracts/knowledge/common/id.schema.json")
        assert isinstance(raw, dict)
        raw["format"] = "unknown-format"
        path.write_text(json.dumps(raw))
        with self.assertRaises(InputError) as caught:
            SchemaStore(temp)
        self.assertEqual(caught.exception.diagnostic.code, "schema.format")

    def test_profile_without_semantic_checks_fails_closed(self) -> None:
        self.write(self.value)
        report = validate(self.root, self.catalog)
        self.assertFalse(report.valid)
        self.assertEqual(report.diagnostics[0].code, "profile.rules")

    def test_error_report_handles_whitespace_filename(self) -> None:
        self.write(self.value)
        (self.root / " ").write_text("irrelevante")
        report = self.report()
        self.assertFalse(report.valid)
        self.store.validator("contracts/validation/report.schema.json").validate(report.to_dict())
