from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path
from typing import ClassVar

from vet_knowledge.io import JSONValue
from vet_knowledge.schemas import SchemaStore

REPO = Path(__file__).resolve().parents[1]
CONTRACTS = "contracts/validation/"


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def identity() -> dict[str, JSONValue]:
    return {
        "distribution": "vet-knowledge",
        "packageVersion": "0.1.0",
        "protocolVersion": 1,
        "validationContractDigest": "a" * 64,
        "sourceTreeDigest": "b" * 64,
        "sourceState": "clean",
        "sourceCommit": "c" * 40,
    }


def request(mode: str = "authoring") -> dict[str, JSONValue]:
    result: dict[str, JSONValue] = {
        "protocolVersion": 1,
        "action": "validate",
        "root": "/srv/source/knowledge-test",
        "mode": mode,
        "expectedIdentity": identity(),
    }
    if mode == "publication":
        result.update(ids=["canis-lupus-familiaris"], locale="pt-BR")
    return result


def diagnostic(code: str = "reference.missing") -> dict[str, JSONValue]:
    return {
        "code": code,
        "file": "knowledge/biomedical/life/editorial/canis/_entity.json",
        "pointer": "/data/classification/id",
        "message": "Referência ausente",
        "relatedId": "canis",
    }


def response(valid: bool = True) -> dict[str, JSONValue]:
    return {
        "protocolVersion": 1,
        "status": "valid" if valid else "invalid",
        "identity": identity(),
        "report": {
            "mode": "authoring",
            "entities": 2,
            "selected": 0,
            "diagnostics": [] if valid else [diagnostic()],
            "truncated": False,
        },
    }


def artifact(path: str) -> dict[str, JSONValue]:
    return {"path": path, "sha256": "d" * 64, "bytes": 1024}


def delivery() -> dict[str, JSONValue]:
    return {
        "schemaVersion": 1,
        "identity": identity(),
        "sourceDateEpoch": 1796342400,
        "environment": {
            "implementation": "cpython",
            "python": "3.14.10",
            "platform": "linux_x86_64",
            "backend": "flit_core==4.2.0",
            "pip": "26.3",
        },
        "wheel": artifact("vet_knowledge-0.1.0-py3-none-any.whl"),
        "wheelFiles": [artifact("vet_knowledge/contracts/knowledge/profiles.json")],
        "dependencies": [
            {
                "distribution": "jsonschema",
                "version": "4.26.0",
                "wheel": artifact("jsonschema-4.26.0-py3-none-any.whl"),
            }
        ],
        "runtimeLock": artifact("runtime.txt"),
        "conformance": artifact("conformance.zip"),
    }


class ValidatorContractTests(unittest.TestCase):
    store: ClassVar[SchemaStore]
    protocol: ClassVar[dict[str, JSONValue]]

    @classmethod
    def setUpClass(cls) -> None:
        cls.store = SchemaStore(fixture_root=REPO)
        cls.protocol = obj(cls.store.read(CONTRACTS + "protocol.json"))

    def accepts(self, schema: str, value: JSONValue) -> None:
        errors = self.store.errors(CONTRACTS + schema + ".schema.json", value, ".")
        self.assertEqual(errors, [], errors)

    def rejects(self, schema: str, value: JSONValue) -> None:
        self.assertTrue(self.store.errors(CONTRACTS + schema + ".schema.json", value, "."))

    def test_protocol_manifest_has_explicit_limits_and_exit_codes(self) -> None:
        self.accepts("protocol", self.protocol)
        self.assertEqual(
            self.protocol["exitCodes"],
            {
                "valid": 0,
                "described": 0,
                "invalid": 1,
                "invocation_error": 2,
                "internal_error": 3,
                "identity_mismatch": 4,
            },
        )
        changed = copy.deepcopy(self.protocol)
        obj(changed["limits"])["stdinBytes"] = 16384
        self.rejects("protocol", changed)

    def test_authoring_and_publication_requests(self) -> None:
        for mode in ("authoring", "publication"):
            self.accepts("request", request(mode))

    def test_describe_has_no_source_or_identity_requirement(self) -> None:
        value: dict[str, JSONValue] = {"protocolVersion": 1, "action": "describe"}
        self.accepts("request", value)
        for field in ("root", "mode", "ids", "locale", "expectedIdentity"):
            self.rejects("request", {**value, field: request().get(field)})

    def test_operational_validation_requires_identity_before_source(self) -> None:
        for field in ("protocolVersion", "action", "root", "mode", "expectedIdentity"):
            value = request()
            del value[field]
            self.rejects("request", value)

    def test_authoring_rejects_publication_options_even_empty(self) -> None:
        cases: tuple[tuple[str, JSONValue], ...] = (
            ("ids", []),
            ("ids", ["canis"]),
            ("locale", None),
        )
        for field, value in cases:
            self.rejects("request", {**request(), field: value})

    def test_publication_requires_nonempty_unique_selection_and_supported_locale(self) -> None:
        cases: tuple[tuple[str, JSONValue], ...] = (
            ("ids", []),
            ("ids", ["canis", "canis"]),
            ("ids", [""]),
            ("ids", ["bad id"]),
            ("ids", ["x" * 201]),
            ("ids", ["canis\n"]),
            ("locale", "de-DE"),
            ("locale", None),
        )
        for field, invalid in cases:
            with self.subTest(field=field, value=invalid):
                self.rejects("request", {**request("publication"), field: invalid})
        for field in ("ids", "locale"):
            value = request("publication")
            del value[field]
            self.rejects("request", value)

    def test_every_supported_locale(self) -> None:
        for locale in ("pt-BR", "pt-PT", "gn-PY", "en-US", "es-ES", "fr-FR"):
            self.accepts("request", {**request("publication"), "locale": locale})

    def test_composition_selects_one_editorial_and_implicit_shared_root(self) -> None:
        for root in ("/knowledge", "/srv/data/knowledge", "/srv/data/knowledge-test"):
            self.accepts("request", {**request(), "root": root})
        for root in (
            "knowledge",
            "/srv/data",
            "/srv/knowledge-taxonomies",
            "/knowledge/",
            "/srv/../knowledge",
            "/srv/./knowledge",
            "/srv//knowledge",
            "/srv/knowledge\n",
            "/srv\\folder/knowledge",
            "\x00/knowledge",
        ):
            with self.subTest(root=root):
                self.rejects("request", {**request(), "root": root})
        self.rejects("request", {**request(), "sharedRoot": "/alternate/knowledge-taxonomies"})
        self.rejects("request", {**request(), "roots": ["knowledge", "knowledge-test"]})

    def test_unknown_fields_and_injected_rules_are_rejected(self) -> None:
        for field in ("schema", "registry", "plugin", "inspectors", "pythonPath", "sourceDigest"):
            self.rejects("request", {**request(), field: "/source/override.py"})
        for value in (request(), identity(), response(), delivery()):
            schema = (
                "request"
                if "action" in value
                else "identity"
                if "distribution" in value
                else "response"
                if "status" in value
                else "delivery"
            )
            self.rejects(schema, {**value, "unexpected": True})

    def test_protocol_and_mode_are_closed(self) -> None:
        for field, value in (("protocolVersion", 2), ("mode", "repair"), ("action", "build")):
            self.rejects("request", {**request(), field: value})

    def test_hundred_thousand_full_length_ids_fit_the_transport(self) -> None:
        ids: list[JSONValue] = [f"{index:06d}" + "x" * 194 for index in range(100000)]
        value = {**request("publication"), "ids": ids}
        self.accepts("request", value)
        content = json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode()
        limits = obj(self.protocol["limits"])
        self.assertLess(len(content), int(str(limits["stdinBytes"])))
        self.assertGreater(len(content), 20_000_000)
        self.assertEqual(limits["selectedIds"], 100000)
        self.assertEqual(limits["idCharacters"], 200)
        ids.append("another")
        self.rejects("request", value)

    def test_inventory_request_contains_a_filename_beneath_trusted_output_root(self) -> None:
        self.accepts("request", {**request(), "mediaInventory": "media-1.jsonl"})
        for path in (
            "/tmp/media.jsonl",
            "../media.jsonl",
            "nested/media.jsonl",
            "media.json",
            ".jsonl",
        ):
            self.rejects("request", {**request(), "mediaInventory": path})
        self.rejects("request", {**request(), "outputRoot": "/tmp"})

    def test_clean_identity_has_commit_and_modified_identity_does_not_claim_one(self) -> None:
        self.accepts("identity", identity())
        self.accepts("identity", {**identity(), "sourceState": "modified", "sourceCommit": None})
        self.rejects("identity", {**identity(), "sourceCommit": None})
        self.rejects("identity", {**identity(), "sourceState": "modified"})

    def test_identity_fields_have_distinct_meanings(self) -> None:
        changed = {**identity(), "packageVersion": "0.1.1", "sourceTreeDigest": "e" * 64}
        self.accepts("identity", changed)
        self.assertEqual(
            changed["validationContractDigest"], identity()["validationContractDigest"]
        )
        for field in ("sourceDigest", "wheelSha256", "schemaVersion", "readingContractDigest"):
            self.rejects("identity", {**identity(), field: "f" * 64})
        for field in ("validationContractDigest", "sourceTreeDigest"):
            self.rejects("identity", {**identity(), field: "g" * 64})

    def test_identity_rejects_unknown_distribution_protocol_and_versions(self) -> None:
        for field, value in (
            ("distribution", "other"),
            ("protocolVersion", 2),
            ("packageVersion", "latest"),
            ("packageVersion", "0.1.0\n"),
            ("sourceCommit", "main"),
        ):
            self.rejects("identity", {**identity(), field: value})

    def test_result_and_description_responses(self) -> None:
        self.accepts("response", response())
        self.accepts("response", response(False))
        value: dict[str, JSONValue] = {
            "protocolVersion": 1,
            "status": "described",
            "identity": identity(),
            "profiles": [{"profile": "life.entry", "schemaVersion": 1}],
        }
        self.accepts("response", value)
        self.rejects("response", {**value, "profiles": []})
        self.rejects("response", {**value, "report": response()["report"]})

    def test_valid_response_cannot_hide_diagnostics_or_truncation(self) -> None:
        cases: tuple[tuple[str, JSONValue], ...] = (
            ("diagnostics", [diagnostic()]),
            ("truncated", True),
        )
        for field, value in cases:
            result = response()
            obj(result["report"])[field] = value
            self.rejects("response", result)
        self.rejects("response", {**response(), "status": "invalid"})

    def test_diagnostics_preserve_locations_and_rfc6901_pointer(self) -> None:
        value = response(False)
        entry = diagnostic()
        entry.update(pointer="/data/a~1b/~0name", line=3, column=7)
        obj(value["report"])["diagnostics"] = [entry]
        self.accepts("response", value)
        for field, invalid in (
            ("pointer", "/a~2b"),
            ("line", 0),
            ("column", 0),
            ("file", "/absolute/file"),
            ("file", "../escape"),
            ("message", " "),
            ("relatedId", "bad id"),
        ):
            obj(value["report"])["diagnostics"] = [{**entry, field: invalid}]
            self.rejects("response", value)
        del entry["line"]
        obj(value["report"])["diagnostics"] = [entry]
        self.rejects("response", value)

    def test_global_diagnostics_use_dot_and_empty_pointer(self) -> None:
        value = response(False)
        obj(value["report"])["diagnostics"] = [{**diagnostic(), "file": ".", "pointer": ""}]
        self.accepts("response", value)

    def test_diagnostic_truncation_is_explicit_and_never_success(self) -> None:
        result = response(False)
        report = obj(result["report"])
        report["diagnostics"] = [diagnostic()] * 1000
        self.accepts("response", result)
        report["diagnostics"] = [diagnostic()] * 1001
        self.rejects("response", result)
        report["truncated"] = True
        self.rejects("response", result)
        entries: list[JSONValue] = [diagnostic()] * 1000
        entries.append(diagnostic("limit.diagnostics"))
        report["diagnostics"] = entries
        self.accepts("response", result)
        self.rejects("response", {**result, "status": "valid"})
        report["diagnostics"] = [diagnostic("limit.diagnostics")] * 2
        self.rejects("response", result)
        report["diagnostics"] = [diagnostic("limit.diagnostics")]
        report["truncated"] = False
        self.rejects("response", result)

    def test_maximum_escaped_diagnostics_fit_stdout_budget(self) -> None:
        entry = diagnostic()
        entry.update(
            file="\uffff" * 4096,
            pointer="/" + "\uffff" * 4095,
            message="\uffff" * 1000,
            relatedId="x" * 200,
        )
        result = response(False)
        obj(result["report"])["diagnostics"] = [entry]
        self.accepts("response", result)
        bytes_per_entry = len(json.dumps(entry, ensure_ascii=True, separators=(",", ":")).encode())
        limits = obj(self.protocol["limits"])
        self.assertLess(bytes_per_entry * 1001 + 65536, int(str(limits["stdoutBytes"])))

    def test_report_counts_are_bounded_and_authoring_has_no_selection(self) -> None:
        for field, value in (("entities", -1), ("entities", 100001), ("selected", 1)):
            result = response()
            obj(result["report"])[field] = value
            self.rejects("response", result)

    def test_process_failures_are_distinct_from_source_invalidity(self) -> None:
        for status in ("invocation_error", "internal_error", "identity_mismatch"):
            value: dict[str, JSONValue] = {
                "protocolVersion": 1,
                "status": status,
                "identity": identity(),
                "error": diagnostic(
                    "identity.mismatch" if status == "identity_mismatch" else "invocation.invalid"
                ),
            }
            self.accepts("response", value)
            self.rejects("response", {**value, "report": response()["report"]})
            if status == "identity_mismatch":
                self.rejects("response", {**value, "identity": None})
            else:
                self.accepts("response", {**value, "identity": None})

    def test_media_facts_are_bounded_stream_records(self) -> None:
        value: dict[str, JSONValue] = {
            "entityId": "canis",
            "resourceId": "portrait",
            "locale": None,
            "path": "knowledge/biomedical/life/editorial/canis/_media/portrait.jpg",
            "mimeType": "image/jpeg",
            "bytes": 8589934592,
            "sha256": "a" * 64,
        }
        self.accepts("media-fact", value)
        for field, invalid in (
            ("bytes", 8589934593),
            ("bytes", 0),
            ("path", "../outside.jpg"),
            ("mimeType", "application/x-python"),
        ):
            self.rejects("media-fact", {**value, field: invalid})
        self.rejects("media-fact", {**value, "content": "base64"})

    def test_delivery_has_separate_artifact_hash_runtime_lock_and_conformance(self) -> None:
        value = delivery()
        self.accepts("delivery", value)
        obj(value["wheel"])["sha256"] = "e" * 64
        self.accepts("delivery", value)
        self.assertEqual(value["identity"], identity())
        for field in (
            "runtimeLock",
            "conformance",
            "wheelFiles",
            "sourceDateEpoch",
            "dependencies",
        ):
            changed = copy.deepcopy(value)
            del changed[field]
            self.rejects("delivery", changed)

    def test_delivery_rejects_artifact_path_escape_and_unpinned_dependencies(self) -> None:
        for path in ("/tmp/package.whl", "../package.whl", "nested/../../package.whl", "x\\y.whl"):
            value = delivery()
            obj(value["wheel"])["path"] = path
            self.rejects("delivery", value)
        value = delivery()
        deps = value["dependencies"]
        assert isinstance(deps, list)
        obj(deps[0])["version"] = ">=4.26.0"
        self.rejects("delivery", value)

    def test_wheel_inventory_can_include_empty_py_typed(self) -> None:
        value = delivery()
        value["wheelFiles"] = [{"path": "vet_knowledge/py.typed", "sha256": "e" * 64, "bytes": 0}]
        self.accepts("delivery", value)

    def test_new_schemas_resolve_only_local_registered_references(self) -> None:
        documents = [name for name in self.store.paths.values() if name.startswith(CONTRACTS)]
        self.assertEqual(len(documents), 8)
        self.assertEqual(len(self.store.documents), 64)


if __name__ == "__main__":
    unittest.main()
