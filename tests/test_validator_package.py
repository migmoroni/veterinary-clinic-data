from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from vet_knowledge.api import (
    AuthoringRequest,
    IdentityMismatch,
    MediaFact,
    PublicationRequest,
    validate,
)
from vet_knowledge.identity import describe, installed_identity
from vet_knowledge.inventory import MediaInventory
from vet_knowledge.io import Diagnostic, InputError, JSONValue, decode_json
from vet_knowledge.model import Report
from vet_knowledge.schemas import Catalog, SchemaStore

REPO = Path(__file__).resolve().parents[1]
PYTHON = REPO / ".work/validator-acceptance/bin/python"
BUILD = REPO / ".work/package/build.json"


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


class ValidatorPackageTests(unittest.TestCase):
    def setUp(self) -> None:
        self.assertTrue(PYTHON.is_file(), "Preparar explicitamente o ambiente de aceite")
        self.assertTrue(BUILD.is_file(), "Executar package:build antes do gate")
        temporary = tempfile.TemporaryDirectory(prefix="validator-package-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        shutil.copytree(REPO / "authoring/examples/editorial", self.base, dirs_exist_ok=True)
        self.root = self.base / "knowledge"
        self.identity = installed_identity()

    def run_cli(
        self, *arguments: str, content: str | None = None
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(PYTHON), "-I", "-B", "-m", "vet_knowledge", *arguments],
            cwd=self.base,
            input=content,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
            check=False,
        )

    def request(self, mode: str = "authoring") -> dict[str, JSONValue]:
        value: dict[str, JSONValue] = {
            "protocolVersion": 1,
            "action": "validate",
            "root": str(self.root),
            "mode": mode,
            "expectedIdentity": self.identity.to_dict(),
        }
        if mode == "publication":
            value.update(ids=["example-entity"], locale="pt-BR")
        return value

    def document(self) -> Path:
        return next(self.root.rglob("_entity.json"))

    def test_import_origin_is_regular_installation_outside_checkout(self) -> None:
        result = subprocess.run(
            [
                str(PYTHON),
                "-I",
                "-B",
                "-c",
                "import importlib.metadata as m,json,vet_knowledge; "
                "d=m.distribution('vet-knowledge'); "
                "print(json.dumps({'path':vet_knowledge.__file__,'origin':d.read_text('direct_url.json')}))",
            ],
            cwd=self.base,
            capture_output=True,
            text=True,
            check=True,
        )
        value = json.loads(result.stdout)
        self.assertIn(str(PYTHON.parent.parent), value["path"])
        self.assertNotIn(str(REPO / "src"), value["path"])
        self.assertNotIn('"editable": true', value["origin"] or "")

    def test_wheel_contains_code_and_contracts_and_excludes_authoring(self) -> None:
        build = json.loads(BUILD.read_text())
        wheel = REPO / build["wheel"]["path"]
        self.assertEqual(hashlib.sha256(wheel.read_bytes()).hexdigest(), build["wheel"]["sha256"])
        with zipfile.ZipFile(wheel) as archive:
            names = archive.namelist()
        self.assertIn("vet_knowledge/py.typed", names)
        self.assertIn("vet_knowledge/contracts/knowledge/profiles.json", names)
        self.assertIn("vet_knowledge/contracts/validation/request.schema.json", names)
        self.assertIn("vet_knowledge/_build.json", names)
        forbidden = {
            "tools",
            "tests",
            "knowledge-test",
            "knowledge-taxonomies",
            "_media",
            "_content",
        }
        for name in names:
            self.assertFalse(forbidden & set(Path(name).parts), name)
            self.assertFalse(
                name.endswith((".pth", ".pyc", ".md")) and "licenses/" not in name, name
            )

    def test_describe_and_request_describe_agree_with_installed_identity(self) -> None:
        direct = self.run_cli("describe")
        machine = self.run_cli(
            "request", content=json.dumps({"protocolVersion": 1, "action": "describe"})
        )
        self.assertEqual(direct.returncode, 0, direct.stderr)
        self.assertEqual(machine.returncode, 0, machine.stderr)
        self.assertEqual(json.loads(direct.stdout), describe().to_dict())
        self.assertEqual(json.loads(machine.stdout), json.loads(direct.stdout))
        self.assertEqual(len(describe().profiles), 13)

    def test_api_authoring_and_both_cli_interfaces_have_equal_results(self) -> None:
        with patch("socket.socket", side_effect=AssertionError("Rede proibida")):
            expected = validate(AuthoringRequest(self.root)).to_dict()
        authored = self.run_cli("validate", "--root", str(self.root))
        machine = self.run_cli("request", content=json.dumps(self.request()))
        self.assertEqual(authored.returncode, 0, authored.stderr)
        self.assertEqual(machine.returncode, 0, machine.stderr)
        self.assertEqual(json.loads(authored.stdout), expected)
        self.assertEqual(json.loads(machine.stdout), expected)

    def test_all_thirteen_profiles_use_installed_schemas(self) -> None:
        other = self.base / "all-profiles"
        shutil.copytree(REPO / "tests/fixtures/reading-regulation", other)
        additions = [
            (
                "knowledge/biomedical/life/editorial/package",
                "package-life",
                "life.entry",
                {"classification": {"id": "taxon-species", "profile": "life.taxon"}},
            ),
            (
                "knowledge/clinical/protocol/editorial/package",
                "package-protocol",
                "clinical.protocol",
                {},
            ),
            (
                "knowledge-taxonomies/biomedical/life/taxonomies/biological/genus/species/breeds",
                "package-breeds",
                "life.breed-classification",
                {"taxonId": "taxon-species"},
            ),
        ]
        for folder, identifier, profile, data in additions:
            target = other / folder / "_entity.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(
                json.dumps(
                    {
                        "id": identifier,
                        "profile": profile,
                        "schemaVersion": 1,
                        "data": data,
                        "localizedContent": {"name": {}},
                    }
                )
            )
        for taxonomy, entity in (("mesh", "mesh-class"), ("chebi", "chebi-class")):
            source = REPO / (
                "authoring/examples/substances/enriched/knowledge-taxonomies/"
                f"biomedical/substance/taxonomies/{taxonomy}/{entity}/_entity.json"
            )
            value = json.loads(source.read_text())
            del value["editorial"]
            target = other / (
                f"knowledge-taxonomies/biomedical/substance/taxonomies/{taxonomy}/{entity}/_entity.json"
            )
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(value))
        profiles = {json.loads(p.read_text())["profile"] for p in other.rglob("_entity.json")}
        self.assertEqual(profiles, set(Catalog(SchemaStore()).bindings))
        result = validate(AuthoringRequest(other / "knowledge"))
        self.assertTrue(result.report.valid, result.to_dict())
        process = self.run_cli("validate", "--root", str(other / "knowledge"))
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)

    def test_publication_and_authoring_keep_distinct_requirements(self) -> None:
        value = json.loads(self.document().read_text())
        value["localizedContent"]["name"] = {}
        self.document().write_text(json.dumps(value))
        self.assertTrue(validate(AuthoringRequest(self.root)).report.valid)
        result = validate(PublicationRequest(self.root, (value["id"],), "pt-BR"))
        self.assertFalse(result.report.valid)
        self.assertTrue(any(d.code.startswith("publication.") for d in result.report.diagnostics))

    def test_json_diagnostics_preserve_file_pointer_and_line(self) -> None:
        self.document().write_text('{\n"id":\n}')
        result = self.run_cli("validate", "--root", str(self.root))
        self.assertEqual(result.returncode, 1)
        raw = json.loads(result.stdout)
        diagnostic = next(d for d in raw["report"]["diagnostics"] if d["code"] == "json.syntax")
        self.assertTrue(diagnostic["file"].startswith("knowledge/"))
        self.assertIn("line", diagnostic)
        self.assertIn("column", diagnostic)
        self.assertIn("pointer", diagnostic)

    def test_identity_mismatch_precedes_source_read(self) -> None:
        other = self.identity.to_dict()
        other["packageVersion"] = "999.0.0"
        value = self.request()
        value.update(root="/missing/knowledge", expectedIdentity=other)
        result = self.run_cli("request", content=json.dumps(value))
        self.assertEqual(result.returncode, 4, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "identity_mismatch")
        with self.assertRaises(IdentityMismatch):
            validate(
                AuthoringRequest(Path("/missing/knowledge")),
                expected_identity=self.identity.from_dict(other),
            )

    def test_injected_code_and_schemas_from_source_are_never_loaded(self) -> None:
        marker = self.base / "executed"
        (self.root / "vet_knowledge.py").write_text(f"open({str(marker)!r},'w').write('bad')")
        (self.root / "contracts").mkdir()
        (self.root / "contracts/override.schema.json").write_text('{"type":"null"}')
        result = self.run_cli("validate", "--root", str(self.root))
        self.assertEqual(result.returncode, 1)
        self.assertFalse(marker.exists())
        self.assertEqual(json.loads(result.stdout)["identity"], self.identity.to_dict())

    def test_malformed_unknown_and_oversized_requests_are_invocation_errors(self) -> None:
        for content in (
            "{}",
            "{",
            '{"protocolVersion":1,"protocolVersion":1,"action":"describe"}',
            json.dumps({**self.request(), "registry": "/tmp/override"}),
            " " * (32 * 1024**2 + 1),
        ):
            with self.subTest(size=len(content)):
                result = self.run_cli("request", content=content)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertEqual(json.loads(result.stdout)["status"], "invocation_error")

    def test_large_selection_is_accepted_and_its_diagnostics_are_bounded(self) -> None:
        value = self.request("publication")
        value["ids"] = [f"{index:06d}" + "x" * 194 for index in range(100000)]
        process = self.run_cli("request", content=json.dumps(value, separators=(",", ":")))
        self.assertEqual(process.returncode, 1, process.stdout[:1000] + process.stderr)
        report = json.loads(process.stdout)["report"]
        self.assertTrue(report["truncated"])
        self.assertEqual(len(report["diagnostics"]), 1001)
        self.assertEqual(report["diagnostics"][-1]["code"], "limit.diagnostics")

    def test_valid_section_registry_edit_does_not_require_package_rebuild(self) -> None:
        before = self.identity.to_dict()
        path = self.base / "knowledge-taxonomies/_standards/sections.json"
        registry = json.loads(path.read_text())
        registry["sections"][0]["titles"]["pt-BR"] = "Descrição revista"
        path.write_text(json.dumps(registry))
        result = validate(AuthoringRequest(self.root))
        self.assertTrue(result.report.valid, result.to_dict())
        self.assertEqual(result.identity.to_dict(), before)

    def test_media_sink_and_both_inventory_interfaces_are_equivalent(self) -> None:
        facts: list[MediaFact] = []
        expected = validate(AuthoringRequest(self.root), media_sink=facts.append)
        self.assertTrue(expected.report.valid)
        self.assertEqual(len(facts), 4)
        self.assertTrue(all(isinstance(fact, MediaFact) for fact in facts))
        authored = self.base / "authored.jsonl"
        process = self.run_cli(
            "validate", "--root", str(self.root), "--media-inventory", str(authored)
        )
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        payload = self.request()
        payload["mediaInventory"] = "machine.jsonl"
        process = self.run_cli(
            "request", "--output-root", str(self.base), content=json.dumps(payload)
        )
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        self.assertEqual(authored.read_bytes(), (self.base / "machine.jsonl").read_bytes())
        actual = [json.loads(line) for line in authored.read_text().splitlines()]
        self.assertEqual(actual, [fact.to_dict() for fact in facts])
        with SchemaStore() as store:
            for fact in actual:
                store.validator("contracts/validation/media-fact.schema.json").validate(fact)

    def test_invalid_source_preserves_operational_inventory_and_removes_temporary(self) -> None:
        target = self.base / "inventory.jsonl"
        target.write_bytes(b"prior inventory")
        self.document().write_text("{")
        payload = self.request()
        payload["mediaInventory"] = target.name
        process = self.run_cli(
            "request", "--output-root", str(self.base), content=json.dumps(payload)
        )
        self.assertEqual(process.returncode, 1, process.stdout + process.stderr)
        self.assertEqual(target.read_bytes(), b"prior inventory")
        self.assertFalse(list(self.base.glob(".media-inventory-*")))

    def test_inventory_rejects_source_and_symlink_destinations(self) -> None:
        target = self.base / "external.jsonl"
        target.write_bytes(b"external")
        link = self.base / "link.jsonl"
        link.symlink_to(target)
        for destination in (self.root / "inventory.jsonl", link):
            process = self.run_cli(
                "validate", "--root", str(self.root), "--media-inventory", str(destination)
            )
            self.assertEqual(process.returncode, 2, process.stdout + process.stderr)
        self.assertEqual(target.read_bytes(), b"external")
        self.assertFalse(list(self.base.glob(".media-inventory-*")))

    def test_inventory_stream_limit_never_replaces_prior_result(self) -> None:
        facts: list[MediaFact] = []
        self.assertTrue(validate(AuthoringRequest(self.root), media_sink=facts.append).report.valid)
        target = self.base / "inventory.jsonl"
        target.write_bytes(b"prior inventory")
        limits: dict[str, JSONValue] = {
            "inventoryBytes": 1,
            "inventoryLineBytes": 131072,
            "inventoryRows": 500000,
        }
        with self.assertRaises(OSError):
            with MediaInventory(target, self.root, limits) as inventory:
                inventory.emit(facts[0])
                inventory.commit()
        self.assertEqual(target.read_bytes(), b"prior inventory")
        self.assertFalse(list(self.base.glob(".media-inventory-*")))

    def test_large_selection_can_use_file_and_cannot_conflict_with_single_ids(self) -> None:
        selection = self.base / "selection.json"
        selection.write_text('["example-entity"]')
        args = (
            "validate",
            "--root",
            str(self.root),
            "--mode",
            "publication",
            "--locale",
            "pt-BR",
            "--ids-file",
            str(selection),
        )
        process = self.run_cli(*args)
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)
        expected = validate(PublicationRequest(self.root, ("example-entity",), "pt-BR")).to_dict()
        self.assertEqual(json.loads(process.stdout), expected)
        process = self.run_cli(*args, "--id", "example-entity")
        self.assertEqual(process.returncode, 2, process.stdout + process.stderr)

    def test_oversized_diagnostic_is_explicit_and_schema_valid(self) -> None:
        for diagnostic in (
            Diagnostic("schema.pattern", "knowledge/file.json", "/field", "x" * 1001),
            Diagnostic("schema.pattern", "knowledge/file.json", "/" + "x" * 4096, "Invalid field"),
        ):
            report = Report("authoring", 1, 0, (diagnostic,))
            self.assertFalse(report.valid)
            self.assertTrue(report.truncated)
            self.assertEqual(
                [item.code for item in report.diagnostics],
                ["limit.diagnostic", "limit.diagnostics"],
            )
            with SchemaStore() as store:
                store.validator("contracts/validation/report.schema.json").validate(
                    report.to_dict()
                )

    def test_long_invalid_json_pointer_is_rejected_without_backtracking(self) -> None:
        process = subprocess.run(
            [
                str(PYTHON),
                "-I",
                "-B",
                "-c",
                "from vet_knowledge.model import Report; from vet_knowledge.io import Diagnostic; "
                "from vet_knowledge.schemas import SchemaStore; "
                "d=Diagnostic('schema.pattern','knowledge/file.json',"
                "'/'*4000+'~','Invalid field'); "
                "r=Report('authoring',0,0,(d,)); assert r.truncated and not r.valid; "
                "s=SchemaStore(); bad=r.to_dict(); bad['diagnostics']=[d.to_dict()]; "
                "bad['truncated']=False; "
                "assert s.errors('contracts/validation/report.schema.json', bad, '.'); "
                "s.validator('contracts/validation/report.schema.json').validate(r.to_dict())",
            ],
            cwd=self.base,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        self.assertEqual(process.returncode, 0, process.stdout + process.stderr)

    def test_invalid_unicode_in_json_keys_and_values_is_rejected(self) -> None:
        for raw in (b'{"\\ud800":"value"}', b'{"field":"\\ud800"}'):
            with self.subTest(raw=raw):
                with self.assertRaises(InputError) as raised:
                    decode_json(raw, "knowledge/file.json")
                self.assertEqual(raised.exception.diagnostic.code, "json.encoding")
        for content in (
            '{"protocolVersion":1,"action":"describe","\\ud800":null}',
            '{"protocolVersion":1,"action":"\\ud800"}',
        ):
            process = self.run_cli("request", content=content)
            self.assertEqual(process.returncode, 2, process.stdout + process.stderr)
            self.assertEqual(json.loads(process.stdout)["error"]["code"], "json.encoding")

    def test_excessive_json_depth_is_invocation_error(self) -> None:
        process = self.run_cli("request", content="[" * 18 + "null" + "]" * 18)
        self.assertEqual(process.returncode, 2, process.stdout + process.stderr)
        self.assertEqual(json.loads(process.stdout)["error"]["code"], "limit.depth")

    def test_source_files_are_read_only(self) -> None:
        before = {
            p.relative_to(self.base).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for name in ("knowledge", "knowledge-taxonomies")
            for p in (self.base / name).rglob("*")
            if p.is_file()
        }
        self.assertTrue(validate(AuthoringRequest(self.root)).report.valid)
        after = {
            p.relative_to(self.base).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for name in ("knowledge", "knowledge-taxonomies")
            for p in (self.base / name).rglob("*")
            if p.is_file()
        }
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
