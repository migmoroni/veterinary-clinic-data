from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.model import Facts, Reference, Selection
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.shared import INSPECTORS, origin_references, selection_facts
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]


def inspect_consumer(value: dict[str, JSONValue]) -> Facts:
    data = value["data"]
    assert isinstance(data, dict)
    references: list[Reference] = []
    selections: list[Selection] = []
    for field in ("administrationRoutes", "pharmaceuticalForm"):
        if field in data:
            facts = selection_facts(data[field], "/data/" + field)
            references.extend(facts.references)
            selections.extend(facts.selections)
    if "origin" in data:
        references.extend(origin_references(data["origin"], "/data/origin"))
    for field in ("coveragePlaceIds", "jurisdictionPlaceIds"):
        values = data.get(field, [])
        assert isinstance(values, list)
        for index, item in enumerate(values):
            assert isinstance(item, str)
            references.append(Reference(f"/data/{field}/{index}", item, "geo.place"))
    return Facts(tuple(references), selections=tuple(selections))


class SharedTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(REPO / "tests/fixtures/shared", self.root, dirs_exist_ok=True)
        self.catalog = Catalog(
            SchemaStore(fixture_root=REPO), REPO / "tests/contracts/profiles.json"
        )
        self.rules = {**INSPECTORS, "test.consumer": inspect_consumer}

    def path(self, folder: str) -> Path:
        if folder in ("routes", "forms", "renamed-forms", "vocabulary"):
            return self.root / "knowledge-taxonomies/catalog/products/taxonomies" / folder
        if folder == "consumer":
            return self.root / "knowledge" / folder
        return self.root / "knowledge/geo/places/editorial" / folder

    def value(self, folder: str) -> dict[str, JSONValue]:
        value = read_json(
            self.root, self.path(folder).relative_to(self.root).as_posix() + "/_entity.json"
        )
        assert isinstance(value, dict)
        return value

    def update(self, folder: str, value: JSONValue) -> None:
        (self.path(folder) / "_entity.json").write_text(json.dumps(value, ensure_ascii=False))

    def data(self, folder: str) -> dict[str, JSONValue]:
        value = self.value(folder)["data"]
        assert isinstance(value, dict)
        return value

    def change_data(self, folder: str, field: str, value: JSONValue) -> None:
        entity = self.value(folder)
        data = entity["data"]
        assert isinstance(data, dict)
        data[field] = value
        self.update(folder, entity)

    def check_error(self, code: str, pointer: str | None = None) -> None:
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertFalse(report.valid, report.to_dict())
        matches = [e for e in report.diagnostics if e.code == code]
        self.assertTrue(matches, report.to_dict())
        if pointer is not None:
            self.assertEqual(matches[0].pointer, pointer)
        self.assertTrue(matches[0].file.endswith("/_entity.json"))
        self.catalog.store.validator("contracts/validation/report.schema.json").validate(
            report.to_dict()
        )

    def test_valid_reference_fixture_and_closed_publication(self) -> None:
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(report.entities, 7)
        ids = tuple(
            self.value(folder)["id"]
            for folder in ("routes", "forms", "br", "us", "sao-paulo", "region", "consumer")
        )
        assert all(isinstance(x, str) for x in ids)
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=tuple(str(x) for x in ids),
            locale="pt-BR",
            inspectors=self.rules,
        )
        self.assertTrue(report.valid, report.to_dict())

    def test_vocabulary_duplicate_and_cycle(self) -> None:
        value = self.value("forms")
        data = value["data"]
        assert isinstance(data, dict)
        nodes = data["concepts"]
        assert isinstance(nodes, list)
        nodes.append(copy.deepcopy(nodes[0]))
        self.update("forms", value)
        self.check_error("concept.duplicate", "/data/concepts/2/id")
        value = self.value("routes")
        data = value["data"]
        assert isinstance(data, dict)
        nodes = data["concepts"]
        assert isinstance(nodes, list) and isinstance(nodes[0], dict)
        nodes[0]["children"] = [
            {"id": "routes", "role": "concept", "localizedContent": {"name": {"pt-BR": "Ciclo"}}}
        ]
        self.update("routes", value)
        self.check_error("concept.cycle", "/data/concepts/0/children/0/id")

    def test_list_forbids_children(self) -> None:
        self.change_data("routes", "structure", "list")
        self.check_error("vocabulary.structure", "/data/concepts/0/children")

    def test_group_cannot_be_selected(self) -> None:
        self.change_data(
            "consumer",
            "administrationRoutes",
            {"vocabularyId": "administration-routes", "conceptIds": ["routes"]},
        )
        self.check_error("concept.group", "/data/administrationRoutes/conceptIds/0")

    def test_concept_scope_and_missing_target(self) -> None:
        self.change_data("routes", "scope", ["geo.place"])
        self.check_error("selection.scope", "/data/administrationRoutes/vocabularyId")
        self.change_data(
            "consumer",
            "pharmaceuticalForm",
            {"vocabularyId": "pharmaceutical-forms", "conceptIds": ["missing"]},
        )
        self.check_error("concept.missing", "/data/pharmaceuticalForm/conceptIds/0")

    def test_unknown_scope_is_not_accepted(self) -> None:
        self.change_data("routes", "scope", ["not.registered"])
        self.check_error("vocabulary.scope", "/data/scope/0")

    def test_axis_cannot_be_swapped_and_homonyms_are_scoped(self) -> None:
        self.change_data(
            "consumer",
            "pharmaceuticalForm",
            {"vocabularyId": "pharmaceutical-forms", "conceptIds": ["oral"]},
        )
        self.assertTrue(
            validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
        )
        self.change_data(
            "consumer",
            "administrationRoutes",
            {"vocabularyId": "administration-routes", "conceptIds": ["tablet"]},
        )
        self.check_error("concept.missing", "/data/administrationRoutes/conceptIds/0")

    def test_selection_cardinality(self) -> None:
        self.change_data(
            "consumer",
            "pharmaceuticalForm",
            {"vocabularyId": "pharmaceutical-forms", "conceptIds": ["tablet", "oral"]},
        )
        self.check_error("selection.cardinality", "/data/pharmaceuticalForm/conceptIds")
        self.change_data("routes", "selection", {"min": 2, "max": 1})
        self.check_error("vocabulary.cardinality", "/data/selection")

    def test_required_axis_cardinality(self) -> None:
        self.change_data("routes", "selection", {"min": 1})
        self.change_data(
            "consumer",
            "administrationRoutes",
            {"vocabularyId": "administration-routes", "conceptIds": []},
        )
        self.check_error("selection.cardinality", "/data/administrationRoutes/conceptIds")

    def test_concept_names_translation_order_and_identity(self) -> None:
        value = self.value("forms")
        data = value["data"]
        assert isinstance(data, dict)
        nodes = data["concepts"]
        assert isinstance(nodes, list) and isinstance(nodes[0], dict)
        nodes[0]["localizedContent"] = {"name": {"en-US": "Renamed", "pt-BR": "Renomeado"}}
        nodes.reverse()
        self.update("forms", value)
        self.path("forms").rename(self.path("renamed-forms"))
        self.assertTrue(
            validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
        )

    def test_pref_label_is_distinct_from_aliases(self) -> None:
        value = self.value("forms")
        data = value["data"]
        assert isinstance(data, dict)
        nodes = data["concepts"]
        assert isinstance(nodes, list) and isinstance(nodes[0], dict)
        nodes[0]["localizedContent"] = {
            "name": {"pt-BR": "Tablet"},
            "aliases": {"pt-BR": ["Tablet"]},
        }
        self.update("forms", value)
        self.check_error("concept.label", "/data/concepts/0/localizedContent/aliases/pt-BR")

    def test_mapping_between_vocabularies(self) -> None:
        value = self.value("forms")
        data = value["data"]
        assert isinstance(data, dict)
        nodes = data["concepts"]
        assert isinstance(nodes, list) and isinstance(nodes[1], dict)
        nodes[1]["matches"] = [
            {
                "relation": "relatedMatch",
                "target": {"vocabularyId": "administration-routes", "conceptId": "oral"},
            }
        ]
        self.update("forms", value)
        self.assertTrue(
            validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
        )
        nodes[1]["matches"] = [
            {
                "relation": "relatedMatch",
                "target": {"vocabularyId": "administration-routes", "conceptId": "missing"},
            }
        ]
        self.update("forms", value)
        self.check_error("concept.missing", "/data/concepts/1/matches/0/target/conceptId")

    def test_publication_checks_nested_labels_and_dependencies(self) -> None:
        value = self.value("forms")
        data = value["data"]
        assert isinstance(data, dict)
        nodes = data["concepts"]
        assert isinstance(nodes, list) and isinstance(nodes[0], dict)
        nodes[0]["localizedContent"] = {"name": {"pt-BR": "Nome"}}
        self.update("forms", value)
        self.assertTrue(
            validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
        )
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=("pharmaceutical-forms",),
            locale="en-US",
            inspectors=self.rules,
        )
        self.assertTrue(
            any(e.code == "publication.concept_translation" for e in report.diagnostics)
        )
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=("sample-consumer",),
            locale="pt-BR",
            inspectors=self.rules,
        )
        self.assertTrue(any(e.code == "publication.dependency" for e in report.diagnostics))

    def test_iso_codes_are_assigned_and_uppercase(self) -> None:
        for code in ("br", "ZZ", "BRA", "XX"):
            value = self.value("br")
            value["identifiers"] = [{"system": "urn:iso:std:iso:3166", "value": code}]
            self.update("br", value)
            self.check_error("schema.enum", "/identifiers/0/value")

    def test_subdivision_parent_country_and_code_are_consistent(self) -> None:
        self.change_data("sao-paulo", "parentId", "us")
        self.check_error("place.country", "/data/parentId")
        self.change_data("sao-paulo", "parentId", "sample-region")
        self.check_error("place.parent_kind", "/data/parentId")

    def test_geo_cycles_and_duplicate_iso_identity(self) -> None:
        self.change_data("region", "parentId", "sample-region")
        self.check_error("place.cycle", "/data/parentId")
        value = self.value("br")
        value["id"] = "another-br"
        self.path("duplicate").mkdir()
        self.update("duplicate", value)
        self.check_error("place.code_duplicate")

    def test_coordinate_bounds_and_zero(self) -> None:
        points: tuple[dict[str, JSONValue], ...] = (
            {"latitude": 91, "longitude": 0},
            {"latitude": 0, "longitude": -181},
            {"latitude": 0},
        )
        for point in points:
            self.change_data("br", "centroid", point)
            self.assertFalse(
                validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
            )
        self.change_data("br", "centroid", {"latitude": 0, "longitude": 0})
        self.assertTrue(
            validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
        )

    def test_origin_status_and_distinct_place_relations(self) -> None:
        origins: tuple[dict[str, JSONValue], ...] = (
            {"status": "variable"},
            {"status": "unknown"},
            {"status": "known", "placeIds": ["br"]},
        )
        for origin in origins:
            self.change_data("consumer", "origin", origin)
            self.assertTrue(
                validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
            )
        self.change_data("consumer", "origin", {"status": "variable", "placeIds": ["br"]})
        self.assertFalse(
            validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
        )
        self.change_data("consumer", "origin", {"status": "known", "placeIds": ["varied"]})
        self.check_error("reference.missing", "/data/origin/placeIds/0")
        self.change_data("consumer", "jurisdictionPlaceIds", ["missing"])
        self.check_error("reference.missing", "/data/jurisdictionPlaceIds/0")

    def test_variable_origin_is_not_a_place(self) -> None:
        self.change_data("region", "kind", "variable_origin")
        self.check_error("schema.enum", "/data/kind")

    def test_production_cli_validates_authoring_models(self) -> None:
        shutil.rmtree(self.root)
        (self.root / "knowledge").mkdir(parents=True)
        (self.root / "knowledge-taxonomies").mkdir()
        for name in ("vocabulary", "place"):
            shutil.copytree(REPO / "authoring/examples" / name, self.path(name))
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "vet_knowledge",
                "validate",
                "--root",
                str(self.root / "knowledge"),
            ],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "valid")

    def test_field_binding_rejects_other_axis(self) -> None:
        self.change_data(
            "consumer",
            "administrationRoutes",
            {"vocabularyId": "pharmaceutical-forms", "conceptIds": ["oral"]},
        )
        self.check_error("schema.const", "/data/administrationRoutes/vocabularyId")

    def test_group_cannot_be_mapping_target_or_child_of_concept(self) -> None:
        value = self.value("forms")
        data = value["data"]
        assert isinstance(data, dict)
        nodes = data["concepts"]
        assert isinstance(nodes, list) and isinstance(nodes[0], dict)
        nodes[0]["matches"] = [
            {
                "relation": "exactMatch",
                "target": {"vocabularyId": "administration-routes", "conceptId": "routes"},
            }
        ]
        self.update("forms", value)
        self.check_error("concept.group", "/data/concepts/0/matches/0/target/conceptId")
        value = self.value("routes")
        data = value["data"]
        assert isinstance(data, dict)
        nodes = data["concepts"]
        assert isinstance(nodes, list) and isinstance(nodes[0], dict)
        nodes[0]["role"] = "concept"
        nodes[0]["children"] = [
            {"id": "child-group", "role": "group", "localizedContent": {"name": {"pt-BR": "Grupo"}}}
        ]
        self.update("routes", value)
        self.check_error("concept.group_parent", "/data/concepts/0/children/0/role")

    def test_country_requires_code_and_identifier_matches_kind(self) -> None:
        value = self.value("br")
        value.pop("identifiers")
        self.update("br", value)
        self.check_error("schema.required", "")
        value = self.value("region")
        value["identifiers"] = [{"system": "urn:iso:std:iso:3166", "value": "BR"}]
        self.update("region", value)
        self.check_error("place.identifier_kind", "/identifiers/0/system")

    def test_publication_requires_a_selectable_concept(self) -> None:
        self.change_data(
            "forms",
            "concepts",
            [
                {
                    "id": "only-group",
                    "role": "group",
                    "localizedContent": {"name": {"pt-BR": "Grupo"}},
                }
            ],
        )
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=("pharmaceutical-forms",),
            locale="pt-BR",
            inspectors=self.rules,
        )
        self.assertTrue(any(e.code == "publication.concepts" for e in report.diagnostics))

    def test_long_geographic_chain_is_iterative(self) -> None:
        previous = "br"
        for index in range(1050):
            folder = f"region-{index}"
            value: dict[str, JSONValue] = {
                "id": folder,
                "profile": "geo.place",
                "schemaVersion": 1,
                "data": {"kind": "region", "parentId": previous},
                "localizedContent": {"name": {"pt-BR": "Região sintética"}},
            }
            self.path(folder).mkdir()
            self.update(folder, value)
            previous = folder
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_region_can_be_located_within_subdivision(self) -> None:
        self.change_data("region", "parentId", "sao-paulo")
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
