from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from tools.io import JSONValue, read_json
from tools.model import Facts, Reference
from tools.schemas import Catalog, SchemaStore
from tools.validation import INSPECTORS, validate

REPO = Path(__file__).resolve().parents[1]
BASE = "biomedical/life/editorial"
ROOT = BASE + "/root"
GENUS = ROOT + "/organizational/genus"
SPECIES = GENUS + "/species"
DOMESTIC = SPECIES + "/domestic"
BREED = DOMESTIC + "/breed"
VARIETY = BREED + "/variety"
GROUP = DOMESTIC + "/mixed"
SUBGROUP = GROUP + "/subgroup"
SYNONYM = DOMESTIC + "/synonyms/alternate"


def inspect_consumer(value: dict[str, JSONValue]) -> Facts:
    data = value["data"]
    assert isinstance(data, dict) and isinstance(data["subject"], dict)
    subject = data["subject"]
    assert isinstance(subject["id"], str) and isinstance(subject["profile"], str)
    return Facts((Reference("/data/subject/id", subject["id"], subject["profile"]),))


class LifeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "knowledge"
        shutil.copytree(REPO / "tests/fixtures/life/knowledge", self.root)
        self.catalog = Catalog(
            SchemaStore(REPO, include_tests=True), REPO / "tests/contracts/profiles.json"
        )
        self.rules = {
            **INSPECTORS,
            "test.product": inspect_consumer,
            "test.protocol": inspect_consumer,
        }

    def value(self, folder: str) -> dict[str, JSONValue]:
        value = read_json(self.root, folder + "/_entity.json")
        assert isinstance(value, dict)
        return value

    def update(self, folder: str, value: JSONValue) -> None:
        (self.root / folder / "_entity.json").write_text(json.dumps(value, ensure_ascii=False))

    def change(self, folder: str, key: str, value: JSONValue) -> None:
        entity = self.value(folder)
        data = entity["data"]
        assert isinstance(data, dict)
        data[key] = value
        self.update(folder, entity)

    def check_error(self, code: str, pointer: str | None = None) -> None:
        report = validate(self.root, self.catalog, inspectors=self.rules)
        self.assertFalse(report.valid, report.to_dict())
        errors = [error for error in report.diagnostics if error.code == code]
        self.assertTrue(errors, report.to_dict())
        if pointer is not None:
            self.assertEqual(errors[0].pointer, pointer, report.to_dict())
        self.catalog.store.validator("contracts/knowledge/report.schema.json").validate(
            report.to_dict()
        )

    def test_taxa_breeds_groups_and_closed_publication(self) -> None:
        report = validate(self.root, self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        values = [
            self.value(str(p.parent.relative_to(self.root)))
            for p in self.root.rglob("_entity.json")
        ]
        counts = Counter(str(value["profile"]) for value in values)
        self.assertEqual(counts["life.taxon"], 5)
        self.assertEqual(counts["life.breed"], 2)
        self.assertEqual(counts["life.group"], 2)
        self.assertEqual(report.entities, 13)
        report = validate(
            self.root,
            self.catalog,
            mode="publication",
            locale="pt-BR",
            ids=tuple(str(value["id"]) for value in values),
            inspectors=self.rules,
        )
        self.assertTrue(report.valid, report.to_dict())

    def test_missing_or_wrong_profile_parent(self) -> None:
        self.change(GENUS, "parentNameUsageID", "missing")
        self.check_error("reference.missing", "/data/parentNameUsageID")
        self.change(GENUS, "parentNameUsageID", "br")
        self.check_error("reference.profile", "/data/parentNameUsageID")

    def test_taxonomic_cycle(self) -> None:
        self.change(ROOT, "parentNameUsageID", "taxon-domestic")
        self.check_error("life.cycle")

    def test_rank_is_explicit_and_not_folder_depth(self) -> None:
        value = self.value(GENUS)
        data = value["data"]
        assert isinstance(data, dict)
        del data["taxonRank"]
        self.update(GENUS, value)
        self.assertTrue(validate(self.root, self.catalog, inspectors=self.rules).valid)
        data["taxonRank"] = "breed"
        self.update(GENUS, value)
        self.check_error("schema.enum", "/data/taxonRank")

    def test_parent_rank_must_be_broader(self) -> None:
        self.change(GENUS, "taxonRank", "species")
        self.change(GENUS, "scientificName", "Exemplus alius")
        self.check_error("life.rank", "/data/parentNameUsageID")

    def test_common_name_does_not_supply_scientific_name(self) -> None:
        self.change(SPECIES, "scientificName", "Cachorro")
        self.check_error("schema.pattern", "/data/scientificName")

    def test_synonym_is_not_a_taxonomic_parent(self) -> None:
        self.change(DOMESTIC, "parentNameUsageID", "taxon-synonym")
        self.check_error("life.accepted", "/data/parentNameUsageID")

    def test_synonym_requires_accepted_target_and_no_parent(self) -> None:
        self.change(SYNONYM, "parentNameUsageID", "taxon-species")
        self.check_error("schema.not", "/data")

    def test_synonym_chain_and_self_are_rejected(self) -> None:
        self.change(SYNONYM, "acceptedNameUsageID", "taxon-synonym")
        self.check_error("life.accepted", "/data/acceptedNameUsageID")
        self.check_error("life.cycle")

    def test_folder_mismatch_shows_expected_declared_and_paths(self) -> None:
        self.change(DOMESTIC, "parentNameUsageID", "taxon-genus")
        report = validate(self.root, self.catalog, inspectors=self.rules)
        errors = [e for e in report.diagnostics if e.code == "life.path_parent"]
        self.assertEqual(len(errors), 1, report.to_dict())
        self.assertEqual(errors[0].related_id, "taxon-species")
        for detail in ("taxon-genus", "taxon-species", GENUS, SPECIES):
            self.assertIn(detail, errors[0].message)

    def test_root_cannot_be_nested_under_another_entity(self) -> None:
        value = self.value(GENUS)
        data = value["data"]
        assert isinstance(data, dict)
        del data["parentNameUsageID"]
        self.update(GENUS, value)
        self.check_error("life.path_parent")

    def test_life_nodes_stay_inside_editorial_root(self) -> None:
        shutil.move(self.root / ROOT, self.root / "outside")
        self.check_error("life.path_root")

    def test_foreign_manifest_is_not_skipped_as_organizational(self) -> None:
        shutil.copyfile(
            self.root / "clinical/protocol/sample/_entity.json",
            self.root / ROOT / "organizational/_entity.json",
        )
        shutil.rmtree(self.root / "clinical/protocol/sample")
        self.check_error("life.path_parent")

    def test_move_and_reclassify_preserves_consumers_and_ids(self) -> None:
        original = self.value("catalog/products/sample")
        before = self.value(BREED)["id"]
        self.change(BREED, "taxonId", "taxon-species")
        self.change(VARIETY, "taxonId", "taxon-species")
        shutil.move(self.root / BREED, self.root / SPECIES / "new-name")
        report = validate(self.root, self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(self.value(SPECIES + "/new-name")["id"], before)
        self.assertEqual(self.value("catalog/products/sample"), original)

    def test_renaming_and_translation_preserve_references(self) -> None:
        for folder in (DOMESTIC, BREED):
            entity = self.value(folder)
            localized = entity["localizedContent"]
            assert isinstance(localized, dict) and isinstance(localized["name"], dict)
            localized["name"]["pt-BR"] = "Nome revisado"
            self.update(folder, entity)
        report = validate(self.root, self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_duplicate_identity(self) -> None:
        value = self.value(SYNONYM)
        value["id"] = "taxon-domestic"
        self.update(SYNONYM, value)
        self.check_error("id.duplicate", "/id")

    def test_variety_requires_parent_and_matching_taxon(self) -> None:
        self.change(VARIETY, "taxonId", "taxon-species")
        self.check_error("life.taxon_context", "/data/parentBreedId")
        value = self.value(VARIETY)
        data = value["data"]
        assert isinstance(data, dict)
        del data["parentBreedId"]
        self.update(VARIETY, value)
        self.check_error("schema.required", "/data")

    def test_group_parent_must_share_taxon_and_profile(self) -> None:
        self.change(SUBGROUP, "taxonId", "taxon-species")
        self.check_error("life.taxon_context", "/data/parentGroupId")
        self.change(SUBGROUP, "parentGroupId", "breed-example")
        self.check_error("reference.profile", "/data/parentGroupId")

    def test_breed_and_group_need_accepted_species_or_subspecies(self) -> None:
        self.change(BREED, "taxonId", "taxon-genus")
        self.check_error("life.taxon_rank", "/data/taxonId")
        self.change(BREED, "taxonId", "taxon-synonym")
        self.check_error("life.accepted", "/data/taxonId")

    def test_groups_have_no_scientific_rank(self) -> None:
        self.change(GROUP, "taxonRank", "species")
        self.check_error("schema.additional_properties", "/data")

    def test_group_cycle(self) -> None:
        self.change(GROUP, "parentGroupId", "group-subgroup")
        self.check_error("life.cycle")

    def test_breed_cycle(self) -> None:
        self.change(BREED, "kind", "variety")
        self.change(BREED, "parentBreedId", "breed-variety")
        self.check_error("life.cycle")

    def test_source_context_is_required_and_resolved(self) -> None:
        self.change(SPECIES, "nameAccordingToSourceId", "missing")
        self.check_error("reference.source", "/data/nameAccordingToSourceId")

    def test_partial_measurement_and_variable_origin_are_explicit(self) -> None:
        report = validate(self.root, self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertNotIn("max", json.dumps(self.value(BREED)))
        self.assertNotIn('"varied"', json.dumps(self.value(GROUP)))

    def test_measurement_interval_bounds_and_units(self) -> None:
        cases: tuple[tuple[JSONValue, str], ...] = (
            ({"min": 20, "max": 10, "unit": "kg"}, "value.interval"),
            ({"min": 0, "unit": "kg"}, "schema.exclusive_minimum"),
            ({"min": 10, "unit": "cm"}, "schema.enum"),
            ({"min": 10}, "schema.required"),
        )
        for range_value, expected in cases:
            with self.subTest(range_value=range_value):
                self.change(
                    BREED,
                    "features",
                    {
                        "measurements": [
                            {"kind": "bodyMass", "range": range_value, "sourceId": "measurements"}
                        ]
                    },
                )
                self.check_error(expected)

    def test_measurement_source_and_age_interval(self) -> None:
        self.change(
            BREED,
            "features",
            {
                "measurements": [
                    {
                        "kind": "bodyLength",
                        "range": {"max": 50, "unit": "cm"},
                        "context": {"age": {"basis": "elapsed", "min": 10, "max": 1, "unit": "d"}},
                        "sourceId": "missing",
                    }
                ]
            },
        )
        self.check_error("reference.source")
        self.check_error("value.interval")

    def test_size_axis_scope_and_cardinality(self) -> None:
        self.change(
            BREED, "features", {"size": {"vocabularyId": "other", "conceptIds": ["medium"]}}
        )
        self.check_error("schema.const")
        self.change(
            BREED, "features", {"size": {"vocabularyId": "life-sizes", "conceptIds": ["missing"]}}
        )
        self.check_error("concept.missing")

    def test_external_match_has_evidence_without_identity_fusion(self) -> None:
        self.change(
            SPECIES,
            "externalMatches",
            [
                {
                    "relation": "close",
                    "identifier": {
                        "system": "https://example.org/taxa",
                        "value": "123",
                        "sourceId": "classification",
                    },
                }
            ],
        )
        report = validate(self.root, self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(self.value(SPECIES)["id"], "taxon-species")
        self.change(
            SPECIES,
            "externalMatches",
            [
                {
                    "relation": "exact",
                    "identifier": {
                        "system": "https://example.org/taxa",
                        "value": "123",
                        "sourceId": "missing",
                    },
                }
            ],
        )
        self.check_error("reference.source", "/data/externalMatches/0/identifier/sourceId")

    def test_external_identifier_requires_context_source(self) -> None:
        value = self.value(SPECIES)
        value["identifiers"] = [{"system": "https://example.org/taxa", "value": "123"}]
        self.update(SPECIES, value)
        self.check_error("schema.required", "/identifiers/0")

    def test_publication_does_not_infer_translation_or_selection(self) -> None:
        report = validate(
            self.root,
            self.catalog,
            mode="publication",
            ids=("breed-example",),
            locale="fr-FR",
            inspectors=self.rules,
        )
        self.assertTrue(any(e.code == "publication.dependency" for e in report.diagnostics))
        self.assertTrue(any(e.code == "publication.translation" for e in report.diagnostics))

    def test_scientific_name_is_not_translation_fallback(self) -> None:
        value = self.value(ROOT)
        value["localizedContent"] = {"name": {}}
        self.update(ROOT, value)
        self.assertTrue(validate(self.root, self.catalog, inspectors=self.rules).valid)
        report = validate(
            self.root,
            self.catalog,
            mode="publication",
            ids=("taxon-root",),
            locale="pt-BR",
            inspectors=self.rules,
        )
        self.assertTrue(any(e.code == "publication.translation" for e in report.diagnostics))

    def test_production_authoring_example_works_without_test_profiles(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "tools.cli",
                "--root",
                str(REPO / "authoring/examples/life/knowledge"),
                "--mode",
                "authoring",
            ],
            cwd=REPO,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)["valid"])

    def test_external_match_cannot_repeat_with_another_relation(self) -> None:
        identifier: dict[str, JSONValue] = {
            "system": "https://example.org/taxa",
            "value": "123",
            "sourceId": "classification",
        }
        self.change(
            SPECIES,
            "externalMatches",
            [
                {"relation": "exact", "identifier": identifier},
                {"relation": "close", "identifier": identifier},
            ],
        )
        self.check_error("life.match_duplicate", "/data/externalMatches/1/identifier")

    def test_synonym_requires_accepted_id_and_rejects_features(self) -> None:
        value = self.value(SYNONYM)
        data = value["data"]
        assert isinstance(data, dict)
        del data["acceptedNameUsageID"]
        self.update(SYNONYM, value)
        self.check_error("schema.required", "/data")
        data["acceptedNameUsageID"] = "taxon-domestic"
        data["features"] = {"origin": {"status": "unknown"}}
        self.update(SYNONYM, value)
        self.check_error("schema.not", "/data")

    def test_positive_length_and_zero_age_with_partial_context(self) -> None:
        self.change(
            BREED,
            "features",
            {
                "measurements": [
                    {
                        "kind": "heightAtWithers",
                        "range": {"max": 20, "unit": "cm"},
                        "context": {
                            "sex": "female",
                            "age": {"basis": "elapsed", "min": 0, "unit": "d"},
                        },
                        "sourceId": "measurements",
                    },
                    {
                        "kind": "bodyLength",
                        "range": {"min": 15, "max": 30, "unit": "cm"},
                        "sourceId": "measurements",
                    },
                ]
            },
        )
        report = validate(self.root, self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())


if __name__ == "__main__":
    unittest.main()
