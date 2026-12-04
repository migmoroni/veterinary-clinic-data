from __future__ import annotations

import copy
import json
import shutil
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vet_knowledge.io import JSONValue
from vet_knowledge.model import Report
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]
MESH = "knowledge.mesh-concept"
SYSTEM = "http://id.nlm.nih.gov/mesh"


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


class ConditionTaxonomyTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "knowledge").mkdir()
        self.catalog = Catalog(SchemaStore())
        self.values: dict[str, dict[str, JSONValue]] = {}
        self.paths: dict[str, Path] = {}
        for identifier, code, domain in (
            ("mesh-root", "D000001", "conditions"),
            ("mesh-other", "D000002", "substance"),
            ("mesh-child", "D000003", "conditions"),
        ):
            self.values[identifier] = {
                "id": identifier,
                "profile": MESH,
                "schemaVersion": 1,
                "localizedContent": {"name": {"en-US": identifier}},
                "sources": [{"id": "source", "title": "Synthetic test source"}],
                "data": {"code": code, "version": "2026", "sourceId": "source"},
            }
            self.paths[identifier] = (
                self.root
                / "knowledge-taxonomies/biomedical"
                / domain
                / "taxonomies/mesh"
                / identifier
                / "_entity.json"
            )
        self.data("mesh-child")["broaderIds"] = ["mesh-root", "mesh-other"]
        self.values["condition"] = {
            "id": "condition",
            "profile": "condition.monograph",
            "schemaVersion": 1,
            "localizedContent": {"name": {"en-US": "Synthetic condition"}},
            "sources": [
                {"id": "evidence", "title": "Synthetic attribution"},
                {"id": "second", "title": "Another synthetic source"},
            ],
            "data": {
                "definitionSourceId": "evidence",
                "meshClassifications": [
                    {"conceptId": "mesh-child", "relation": "classifiedAs", "sourceId": "evidence"}
                ],
            },
        }
        self.paths["condition"] = (
            self.root / "knowledge/biomedical/conditions/editorial/example/_entity.json"
        )
        for identifier in self.values:
            self.save(identifier)
        registry: dict[str, JSONValue] = {
            "schemaVersion": 1,
            "sections": [{"key": k, "titles": {"en-US": k}} for k in ("description", "references")],
            "profiles": [
                {
                    "profile": p,
                    "allowedSections": ["description", "references"],
                    "requiredSections": ["description", "references"],
                }
                for p in (MESH, "condition.monograph")
            ],
        }
        directory = self.root / "knowledge-taxonomies/_standards"
        directory.mkdir()
        (directory / "sections.json").write_text(json.dumps(registry))

    def data(self, identifier: str) -> dict[str, JSONValue]:
        return obj(self.values[identifier]["data"])

    def save(self, identifier: str) -> None:
        path = self.paths[identifier]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.values[identifier]))

    def report(self, ids: tuple[str, ...] = ()) -> Report:
        return validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication" if ids else "authoring",
            ids=ids,
            locale="en-US" if ids else None,
        )

    def codes(self, ids: tuple[str, ...] = ()) -> set[str]:
        return {d.code for d in self.report(ids).diagnostics}

    def document(self, identifier: str, *, source: bool = True, status: str = "reviewed") -> None:
        source_id = "evidence" if identifier == "condition" else "source"
        document: dict[str, JSONValue] = {
            "id": "doc",
            "path": "_content/en-US.md",
            "status": status,
        }
        if source:
            document["sectionSources"] = {"description": [source_id]}
        self.values[identifier]["editorial"] = {"documents": {"en-US": document}}
        self.save(identifier)
        folder = self.paths[identifier].parent / "_content"
        folder.mkdir(exist_ok=True)
        (folder / "en-US.md").write_text(
            "## [Description](#description)\n\nSynthetic description.\n\n"
            "## [References](#references)\n\n[Source](source:" + source_id + ")\n"
        )

    def test_shared_mesh_and_multiple_parents_work_offline(self) -> None:
        with patch.object(socket, "socket", side_effect=AssertionError("offline")):
            self.assertTrue(self.report().valid, self.report().to_dict())
            self.assertEqual(self.report().entities, 4)

    def test_incomplete_monograph_and_unwritten_taxonomy_are_valid_authoring(self) -> None:
        self.values["condition"]["data"] = {}
        self.save("condition")
        self.assertEqual(self.codes(), set())

    def test_several_classifications_are_not_exclusive_types(self) -> None:
        self.data("condition")["meshClassifications"] = [
            {"conceptId": target, "relation": "classifiedAs", "sourceId": "evidence"}
            for target in ("mesh-child", "mesh-other")
        ]
        self.save("condition")
        self.assertEqual(self.codes(), set())

    def test_classification_requires_existing_typed_target(self) -> None:
        for target, expected in (
            ("absent", "reference.missing"),
            ("condition", "reference.profile"),
        ):
            with self.subTest(target=target):
                self.data("condition")["meshClassifications"] = [
                    {"conceptId": target, "relation": "classifiedAs", "sourceId": "evidence"}
                ]
                self.save("condition")
                self.assertIn(expected, self.codes())

    def test_classification_requires_local_attribution(self) -> None:
        self.data("condition")["meshClassifications"] = [
            {"conceptId": "mesh-child", "relation": "classifiedAs", "sourceId": "missing"}
        ]
        self.save("condition")
        self.assertIn("reference.source", self.codes())

    def test_same_classification_cannot_hide_behind_different_sources(self) -> None:
        self.data("condition")["meshClassifications"] = [
            {"conceptId": "mesh-child", "relation": "classifiedAs", "sourceId": source}
            for source in ("evidence", "second")
        ]
        self.save("condition")
        self.assertIn("condition.relationship_duplicate", self.codes())

    def test_classification_does_not_accept_equivalence_relation(self) -> None:
        self.data("condition")["meshClassifications"] = [
            {"conceptId": "mesh-child", "relation": "exact", "sourceId": "evidence"}
        ]
        self.save("condition")
        self.assertIn("schema.const", self.codes())

    def test_external_correspondence_keeps_explicit_relation_without_classification(self) -> None:
        self.data("condition").pop("meshClassifications")
        for relation in ("exact", "close", "broader", "narrower", "related"):
            self.data("condition")["externalMatches"] = [
                {
                    "relation": relation,
                    "identifier": {
                        "system": SYSTEM,
                        "value": "D000003",
                        "version": "2026",
                        "sourceId": "evidence",
                    },
                }
            ]
            self.save("condition")
            self.assertEqual(self.codes(), set())
            self.assertNotIn("meshClassifications", self.data("condition"))

    def test_mesh_correspondence_rejects_invalid_code_or_unpinned_edition(self) -> None:
        for code, version in (("C23.888", "2026"), ("D000003", "latest"), ("D000003\n", "2026")):
            self.data("condition")["externalMatches"] = [
                {
                    "relation": "close",
                    "identifier": {
                        "system": SYSTEM,
                        "value": code,
                        "version": version,
                        "sourceId": "evidence",
                    },
                }
            ]
            self.save("condition")
            self.assertTrue(any(code.startswith("schema.") for code in self.codes()))

    def test_mesh_identity_cannot_bypass_correspondence_relation(self) -> None:
        self.values["condition"]["identifiers"] = [
            {"system": SYSTEM, "value": "D000003", "version": "2026", "sourceId": "evidence"}
        ]
        self.save("condition")
        self.assertIn("schema.not", self.codes())

    def test_duplicate_code_is_rejected_across_domains(self) -> None:
        self.data("mesh-other")["code"] = "D000001"
        self.save("mesh-other")
        self.assertIn("taxonomy.code_collision", self.codes())

    def test_mesh_edition_is_shared_across_domains(self) -> None:
        self.data("mesh-other")["version"] = "2025"
        self.save("mesh-other")
        self.assertIn("taxonomy.version", self.codes())

    def test_hierarchy_rejects_cycle_across_domains(self) -> None:
        self.data("mesh-other")["broaderIds"] = ["mesh-child"]
        self.save("mesh-other")
        self.assertIn("taxonomy.cycle", self.codes())

    def test_missing_or_non_mesh_parent_is_rejected(self) -> None:
        for target, expected in (
            ("absent", "reference.missing"),
            ("condition", "reference.profile"),
        ):
            self.data("mesh-child")["broaderIds"] = [target]
            self.save("mesh-child")
            self.assertIn(expected, self.codes())

    def test_concept_source_must_resolve_locally(self) -> None:
        self.data("mesh-child")["sourceId"] = "missing"
        self.save("mesh-child")
        self.assertIn("reference.source", self.codes())

    def test_folder_is_independent_of_hierarchy(self) -> None:
        destination = (
            self.root / "knowledge-taxonomies/biomedical/substance/taxonomies/mesh/free/nested"
        )
        destination.parent.mkdir()
        shutil.move(self.paths["mesh-child"].parent, destination)
        self.assertEqual(self.codes(), set())

    def test_concepts_must_be_in_taxonomy_and_not_container(self) -> None:
        destination = (
            self.root / "knowledge-taxonomies/biomedical/conditions/taxonomies/mesh/_entity.json"
        )
        shutil.move(self.paths["mesh-child"], destination)
        self.assertIn("taxonomy.path", self.codes())

    def test_publication_requires_referenced_concepts_and_all_parents(self) -> None:
        for identifier in self.values:
            self.document(identifier)
        self.assertIn("publication.dependency", self.codes(("condition", "mesh-child")))
        self.assertEqual(self.codes(tuple(self.values)), set())

    def test_missing_taxonomy_page_is_allowed_only_in_authoring(self) -> None:
        self.assertEqual(self.codes(), set())
        self.assertIn("taxonomy.publication_editorial", self.codes(("mesh-root",)))

    def test_description_requires_source_even_if_bibliography_exists(self) -> None:
        self.document("mesh-root", source=False)
        self.assertEqual(self.codes(), set())
        self.assertIn("editorial.section_source", self.codes(("mesh-root",)))

    def test_draft_page_cannot_publish(self) -> None:
        self.document("mesh-root", status="draft")
        self.assertEqual(self.codes(), set())
        self.assertIn("editorial.review", self.codes(("mesh-root",)))

    def test_optional_lists_cannot_be_present_but_empty(self) -> None:
        self.data("condition")["meshClassifications"] = []
        self.save("condition")
        self.assertIn("schema.min_items", self.codes())

    def test_schema_rejects_missing_source_and_duplicate_parent(self) -> None:
        original = copy.deepcopy(self.data("mesh-child"))
        cases: tuple[dict[str, JSONValue], ...] = (
            {k: v for k, v in original.items() if k != "sourceId"},
            {**original, "broaderIds": ["mesh-root", "mesh-root"]},
        )
        for data in cases:
            self.values["mesh-child"]["data"] = data
            self.save("mesh-child")
            self.assertTrue(any(code.startswith("schema.") for code in self.codes()))


class ConditionTaxonomyCorpusTests(unittest.TestCase):
    def test_official_witnesses_preserve_cross_domain_and_multiple_parent_relationships(
        self,
    ) -> None:
        values: dict[str, dict[str, JSONValue]] = {}
        files: dict[str, Path] = {}
        for domain in ("conditions", "substance"):
            root = REPO / "knowledge-taxonomies/biomedical" / domain / "taxonomies/mesh"
            for path in root.rglob("_entity.json"):
                value = obj(json.loads(path.read_text()))
                data = obj(value["data"])
                code = str(data["code"])
                self.assertNotIn(code, values)
                values[code] = value
                files[code] = path
        witnesses = {
            "D065606": ["mesh-d020228", "mesh-d064420"],
            "D017192": ["mesh-d001424", "mesh-d012874"],
            "D014120": ["mesh-d006374", "mesh-d017191"],
            "D011270": ["mesh-d011247"],
            "D050723": ["mesh-d014947"],
            "D013239": ["mesh-d001519"],
        }
        for code, parents in witnesses.items():
            self.assertEqual(obj(values[code]["data"])["broaderIds"], parents)
            self.assertEqual(values[code]["profile"], MESH)
        self.assertIn("substance", files["D065606"].parts)
        self.assertEqual(
            obj(values["D065606"]["data"])["treeNumbers"], ["C25.100.812", "D27.505.389"]
        )

    def test_corpus_covers_non_disease_objects_without_forcing_external_equivalence(self) -> None:
        root = REPO / "knowledge-test/biomedical/conditions/editorial"
        for folder, code in (
            ("fever", "D012816"),
            ("pregnancy", "D011247"),
            ("bone-fracture", "D050723"),
            ("vestibular-syndrome", "D013577"),
            ("stereotyped-behavior", "D013239"),
        ):
            value = obj(json.loads((root / folder / "_entity.json").read_text()))
            data = obj(value["data"])
            self.assertEqual(
                data["meshClassifications"],
                [
                    {
                        "conceptId": "mesh-" + code.lower(),
                        "relation": "classifiedAs",
                        "sourceId": "test-editorial",
                    }
                ],
            )
        value = obj(json.loads((root / "vestibular-syndrome/_entity.json").read_text()))
        self.assertNotIn("externalMatches", obj(value["data"]))
