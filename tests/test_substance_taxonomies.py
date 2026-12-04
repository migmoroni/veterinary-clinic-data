from __future__ import annotations

import copy
import json
import shutil
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.schemas import LOCALES, Catalog, SchemaStore
from vet_knowledge.taxonomies import TaxonomyIndex
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]
BASE = "knowledge-taxonomies/biomedical/substance/"
EDITORIAL = "knowledge/biomedical/substance/editorial/"


class SubstanceTaxonomyTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "knowledge").mkdir()
        (self.root / "knowledge-taxonomies").mkdir()
        self.catalog = Catalog(SchemaStore())
        self.values: dict[str, dict[str, JSONValue]] = {}
        self.paths: dict[str, Path] = {}
        registry: dict[str, JSONValue] = {
            "schemaVersion": 1,
            "sections": [
                {"key": key, "titles": {locale: key for locale in LOCALES}}
                for key in ("description", "references")
            ],
            "profiles": [
                {
                    "profile": "knowledge.mesh-concept"
                    if namespace == "mesh"
                    else "substance.chebi-class",
                    "allowedSections": ["description", "references"],
                    "requiredSections": ["description"],
                }
                for namespace in ("mesh", "chebi")
            ],
        }
        folder = self.root / "knowledge-taxonomies/_standards"
        folder.mkdir()
        (folder / "sections.json").write_text(json.dumps(registry))
        self.node("mesh-root", "mesh", {"code": "D020228", "version": "2026"})
        self.node(
            "mesh-parent",
            "mesh",
            {"code": "D000900", "version": "2026", "broaderIds": ["mesh-root"]},
        )
        self.node(
            "mesh-child",
            "mesh",
            {"code": "D000977", "version": "2026", "broaderIds": ["mesh-root", "mesh-parent"]},
        )
        self.node(
            "chebi-chemical",
            "chebi",
            {"code": "CHEBI:24431", "version": "257", "kind": "chemicalClass"},
        )
        self.node("chebi-role", "chebi", {"code": "CHEBI:50906", "version": "257", "kind": "role"})
        self.node(
            "chebi-child",
            "chebi",
            {
                "code": "CHEBI:33232",
                "version": "257",
                "kind": "chemicalClass",
                "parentIds": ["chebi-chemical"],
                "roleIds": ["chebi-role"],
            },
        )
        value: dict[str, JSONValue] = {
            "id": "substance",
            "profile": "substance.definition",
            "schemaVersion": 1,
            "localizedContent": {"name": {locale: "Substância de teste" for locale in LOCALES}},
            "sources": [
                {"id": "source", "title": "Fonte de teste", "url": "https://example.org/source"}
            ],
            "data": {
                "nature": "chemical",
                "definitionSourceId": "source",
                "classifications": [
                    {"conceptId": "mesh-child", "relation": "classifiedAs", "sourceId": "source"},
                    {"conceptId": "chebi-child", "relation": "isA", "sourceId": "source"},
                    {"conceptId": "chebi-role", "relation": "hasRole", "sourceId": "source"},
                ],
            },
        }
        self.values["substance"] = value
        self.paths["substance"] = self.root / EDITORIAL / "substance/_entity.json"
        self.save("substance")

    def node(self, identifier: str, namespace: str, data: dict[str, JSONValue]) -> None:
        data["sourceId"] = "source"
        self.values[identifier] = {
            "id": identifier,
            "profile": "knowledge.mesh-concept" if namespace == "mesh" else "substance.chebi-class",
            "schemaVersion": 1,
            "data": data,
            "localizedContent": {"name": {locale: identifier for locale in LOCALES}},
            "sources": [
                {
                    "id": "source",
                    "title": "Referência de teste",
                    "url": "https://example.org/source",
                }
            ],
            "editorial": {
                "documents": {
                    locale: {
                        "id": "page-" + locale.lower(),
                        "path": "_content/" + locale + ".md",
                        "status": "reviewed",
                        "sectionSources": {"description": ["source"]},
                    }
                    for locale in LOCALES
                }
            },
        }
        path = self.root / BASE / "taxonomies" / namespace / identifier / "_entity.json"
        self.paths[identifier] = path
        self.save(identifier)
        (path.parent / "_content").mkdir()
        for locale in LOCALES:
            (path.parent / "_content" / (locale + ".md")).write_text(
                "## [Descrição](#description)\n\nDescrição estrutural de teste.\n\n"
                "## [Referências](#references)\n\n[Referência](source:source)\n"
            )

    def data(self, identifier: str) -> dict[str, JSONValue]:
        value = self.values[identifier]["data"]
        assert isinstance(value, dict)
        return value

    def save(self, identifier: str) -> None:
        path = self.paths[identifier]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(self.values[identifier], ensure_ascii=False))

    def errors(
        self,
        *,
        publication: bool = False,
        ids: tuple[str, ...] | None = None,
        locale: str = "pt-BR",
    ) -> set[str]:
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication" if publication else "authoring",
            locale=locale if publication else None,
            ids=(tuple(self.values) if ids is None else ids) if publication else (),
        )
        return {error.code for error in report.diagnostics}

    def test_multiple_parents_and_two_taxonomies_publish_offline_in_every_locale(self) -> None:
        with patch.object(socket, "socket", side_effect=AssertionError("offline")):
            for locale in LOCALES:
                self.assertEqual(self.errors(publication=True, locale=locale), set())

    def test_authoring_accepts_unclassified_substance_and_unwritten_pages(self) -> None:
        self.data("substance").pop("classifications")
        self.save("substance")
        for identifier in ("mesh-child", "chebi-child"):
            self.values[identifier].pop("editorial")
            shutil.rmtree(self.paths[identifier].parent / "_content")
            self.save(identifier)
        self.assertEqual(self.errors(), set())
        self.assertIn("taxonomy.publication_editorial", self.errors(publication=True))

    def test_classification_target_must_exist(self) -> None:
        self.data("substance")["classifications"] = [
            {"conceptId": "absent", "relation": "isA", "sourceId": "source"}
        ]
        self.save("substance")
        self.assertIn("reference.missing", self.errors())

    def test_namespace_and_relation_must_agree(self) -> None:
        self.data("substance")["classifications"] = [
            {"conceptId": "mesh-child", "relation": "isA", "sourceId": "source"}
        ]
        self.save("substance")
        self.assertIn("reference.profile", self.errors())

    def test_chemical_class_and_role_cannot_be_interchanged(self) -> None:
        for target, relation in (("chebi-role", "isA"), ("chebi-child", "hasRole")):
            self.data("substance")["classifications"] = [
                {"conceptId": target, "relation": relation, "sourceId": "source"}
            ]
            self.save("substance")
            self.assertIn("substance.classification_kind", self.errors())

    def test_chebi_parent_kind_must_match(self) -> None:
        self.data("chebi-child")["parentIds"] = ["chebi-role"]
        self.save("chebi-child")
        self.assertIn("taxonomy.relation_kind", self.errors())

    def test_role_link_requires_chemical_owner_and_role_target(self) -> None:
        self.data("chebi-role")["roleIds"] = ["chebi-child"]
        self.save("chebi-role")
        self.assertIn("taxonomy.relation_kind", self.errors())

    def test_parent_cannot_cross_taxonomy(self) -> None:
        self.data("mesh-child")["broaderIds"] = ["chebi-child"]
        self.save("mesh-child")
        self.assertIn("reference.profile", self.errors())

    def test_cycles_and_self_references_are_rejected(self) -> None:
        for parents in (["mesh-root"], ["mesh-child"]):
            parent_values: list[JSONValue] = list(parents)
            self.data("mesh-root")["broaderIds"] = parent_values
            self.save("mesh-root")
            self.assertIn("taxonomy.cycle", self.errors())

    def test_chebi_cycles_are_rejected(self) -> None:
        self.data("chebi-chemical")["parentIds"] = ["chebi-child"]
        self.save("chebi-chemical")
        self.assertIn("taxonomy.cycle", self.errors())

    def test_same_official_code_cannot_have_two_entities(self) -> None:
        self.data("mesh-child")["code"] = "D020228"
        self.save("mesh-child")
        self.assertIn("taxonomy.code_collision", self.errors())

    def test_one_edition_per_taxonomy(self) -> None:
        self.data("mesh-child")["version"] = "2025"
        self.save("mesh-child")
        self.assertIn("taxonomy.version", self.errors())

    def test_class_source_must_resolve(self) -> None:
        self.data("chebi-child")["sourceId"] = "missing"
        self.save("chebi-child")
        self.assertIn("reference.source", self.errors())

    def test_assignment_source_must_resolve(self) -> None:
        self.data("substance")["classifications"] = [
            {"conceptId": "mesh-child", "relation": "classifiedAs", "sourceId": "missing"}
        ]
        self.save("substance")
        self.assertIn("reference.source", self.errors())

    def test_same_classification_twice_is_rejected_independently_of_source(self) -> None:
        self.data("substance")["classifications"] = [
            {"conceptId": "mesh-child", "relation": "classifiedAs", "sourceId": "source"},
            {"conceptId": "mesh-child", "relation": "classifiedAs", "sourceId": "another"},
        ]
        self.save("substance")
        self.assertIn("substance.classification_duplicate", self.errors())

    def test_classification_is_not_substance_identity(self) -> None:
        self.values["another"] = copy.deepcopy(self.values["substance"])
        self.values["another"]["id"] = "another"
        self.paths["another"] = self.root / EDITORIAL / "another/_entity.json"
        self.save("another")
        self.assertEqual(self.errors(publication=True), set())

    def test_physical_reorganization_does_not_change_relationships(self) -> None:
        destination = self.root / BASE / "taxonomies/mesh/navigation/group/child"
        destination.parent.mkdir(parents=True)
        shutil.move(self.paths["mesh-child"].parent, destination)
        self.assertEqual(self.errors(publication=True), set())

    def test_class_must_stay_in_its_namespace(self) -> None:
        destination = self.root / BASE / "taxonomies/chebi/misplaced"
        shutil.move(self.paths["mesh-child"].parent, destination)
        self.assertIn("taxonomy.path", self.errors())

    def test_class_cannot_occupy_container_or_editorial(self) -> None:
        destination = self.root / EDITORIAL / "misplaced"
        shutil.move(self.paths["mesh-child"].parent, destination)
        self.assertIn("taxonomy.path", self.errors())

    def test_publication_requires_all_referenced_classes_and_parents(self) -> None:
        self.assertIn("publication.dependency", self.errors(publication=True, ids=("substance",)))
        self.assertIn(
            "publication.dependency",
            self.errors(publication=True, ids=("mesh-child", "mesh-parent")),
        )
        self.assertEqual(self.errors(publication=True, ids=("mesh-root",)), set())

    def test_publication_requires_reviewed_translated_page(self) -> None:
        editorial = self.values["mesh-child"]["editorial"]
        assert isinstance(editorial, dict)
        documents = editorial["documents"]
        assert isinstance(documents, dict)
        document = documents["pt-BR"]
        assert isinstance(document, dict)
        document["status"] = "draft"
        self.save("mesh-child")
        self.assertEqual(self.errors(), set())
        self.assertIn("editorial.review", self.errors(publication=True))

    def test_schema_rejects_missing_identity_invalid_codes_and_untyped_edges(self) -> None:
        original = copy.deepcopy(self.data("mesh-child"))
        cases: tuple[dict[str, JSONValue], ...] = (
            {"code": "D27.505"},
            {"code": "CHEBI:123"},
            {"version": "latest"},
            {"broaderIds": ["mesh-root", "mesh-root"]},
        )
        for changes in cases:
            self.values["mesh-child"]["data"] = {**original, **changes}
            self.save("mesh-child")
            self.assertTrue(any(code.startswith("schema.") for code in self.errors()))
        self.values["mesh-child"]["data"] = {
            key: value for key, value in original.items() if key != "sourceId"
        }
        self.save("mesh-child")
        self.assertIn("schema.required", self.errors())

    def test_classes_do_not_supply_object_identity(self) -> None:
        self.values["substance"]["identifiers"] = [
            {
                "system": "https://www.ebi.ac.uk/chebi",
                "value": "CHEBI:24431",
                "sourceId": "source",
            }
        ]
        self.save("substance")
        self.assertIn("substance.classification_identity", self.errors())

    def test_empty_description_and_registry_bypass_are_rejected(self) -> None:
        page = self.paths["mesh-child"].parent / "_content/pt-BR.md"
        page.write_text("## [Descrição](#description)\n\n## [Referências](#references)\n")
        self.assertIn("editorial.section_empty", self.errors(publication=True))
        path = self.root / "knowledge-taxonomies/_standards/sections.json"
        value = read_json(self.root, "knowledge-taxonomies/_standards/sections.json")
        assert isinstance(value, dict) and isinstance(value["profiles"], list)
        rule = value["profiles"][0]
        assert isinstance(rule, dict)
        rule["requiredSections"] = []
        path.write_text(json.dumps(value))
        self.assertIn("editorial.registry_minimum", self.errors())

    def test_publication_has_no_name_or_page_language_fallback(self) -> None:
        localized = self.values["mesh-child"]["localizedContent"]
        assert isinstance(localized, dict) and isinstance(localized["name"], dict)
        localized["name"].pop("pt-BR")
        self.save("mesh-child")
        self.assertEqual(self.errors(), set())
        self.assertIn("publication.translation", self.errors(publication=True))
        editorial = self.values["mesh-child"]["editorial"]
        assert isinstance(editorial, dict) and isinstance(editorial["documents"], dict)
        editorial["documents"].pop("pt-BR")
        self.save("mesh-child")
        (self.paths["mesh-child"].parent / "_content/pt-BR.md").unlink()
        self.assertEqual(self.errors(), set())
        self.assertIn("taxonomy.publication_editorial", self.errors(publication=True))

    def test_graph_validation_is_iterative_beyond_python_recursion_limit(self) -> None:
        index = TaxonomyIndex()
        for number in range(2200):
            data: dict[str, JSONValue] = {"code": f"D{number:09}", "version": "2026"}
            if number:
                data["broaderIds"] = [f"node-{number - 1}"]
            index.collect(
                {"id": f"node-{number}", "profile": "knowledge.mesh-concept", "data": data},
                f"{BASE}taxonomies/mesh/node-{number}/_entity.json",
            )
        self.assertEqual(index.errors(), [])
        index.collect(
            {
                "id": "node-0",
                "profile": "knowledge.mesh-concept",
                "data": {"code": "D000000000", "version": "2026", "broaderIds": ["node-2199"]},
            },
            f"{BASE}taxonomies/mesh/node-0/_entity.json",
        )
        self.assertIn("taxonomy.cycle", {error.code for error in index.errors()})

    def test_reference_witnesses_keep_real_multiple_parents_and_class_role_distinction(
        self,
    ) -> None:
        witnesses: dict[str, tuple[str, list[JSONValue]]] = {
            "mesh-d039563": ("broaderIds", ["mesh-d006634"]),
            "mesh-d065093": ("broaderIds", ["mesh-d000900", "mesh-d004791"]),
            "chebi-24651": ("parentIds", ["chebi-25806", "chebi-33608", "chebi-37577"]),
            "chebi-35443": ("parentIds", ["chebi-35442"]),
        }
        values: dict[str, dict[str, JSONValue]] = {}
        for path in (REPO / BASE / "taxonomies").rglob("_entity.json"):
            value = read_json(REPO, path.relative_to(REPO).as_posix())
            assert isinstance(value, dict) and isinstance(value["id"], str)
            values[value["id"]] = value
        for identifier, (field, targets) in witnesses.items():
            data = values[identifier]["data"]
            assert isinstance(data, dict)
            self.assertEqual(data[field], targets)
        chemical = values["chebi-24651"]["data"]
        role = values["chebi-35443"]["data"]
        assert isinstance(chemical, dict) and isinstance(role, dict)
        self.assertEqual(chemical["kind"], "chemicalClass")
        self.assertEqual(role["kind"], "role")
        self.assertGreater(
            sum(v["profile"] == "knowledge.mesh-concept" for v in values.values()), 500
        )
        self.assertGreater(
            sum(v["profile"] == "substance.chebi-class" for v in values.values()), 200
        )

    def test_official_codes_and_editions_are_single_line_pinned_values(self) -> None:
        cases: tuple[tuple[str, str, JSONValue], ...] = (
            ("mesh-child", "code", "D000977\n"),
            ("mesh-child", "version", "2026\n"),
            ("mesh-child", "treeNumbers", ["D27.505\n"]),
            ("chebi-child", "code", "CHEBI:33232\n"),
            ("chebi-child", "version", "latest"),
            ("chebi-child", "version", "257\n"),
        )
        for identifier, field, value in cases:
            entity = copy.deepcopy(self.values[identifier])
            data = entity["data"]
            assert isinstance(data, dict)
            data[field] = value
            namespace = "mesh" if identifier.startswith("mesh") else "chebi"
            name = "mesh-concept" if namespace == "mesh" else "substance-chebi-class"
            schema = f"contracts/knowledge/profiles/{name}.schema.json"
            self.assertTrue(self.catalog.store.errors(schema, entity, identifier))


if __name__ == "__main__":
    unittest.main()
