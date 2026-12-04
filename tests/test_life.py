from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.model import Facts, Reference
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import INSPECTORS, validate

REPO = Path(__file__).resolve().parents[1]
BASE = "knowledge-taxonomies/biomedical/life/taxonomies/biological"
ROOT = BASE + "/root"
GENUS = ROOT + "/organizational/genus"
SPECIES = GENUS + "/species"
DOMESTIC = SPECIES + "/domestic"
CLASSIFICATION = DOMESTIC + "/breeds"
BREED = "knowledge/biomedical/life/editorial/root/organizational/genus/species/domestic/breed"
VARIETY = BREED + "/variety"
ANIMAL = "knowledge/biomedical/life/editorial/animals/domestic"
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
        self.root = Path(self.temp.name)
        shutil.copytree(REPO / "tests/fixtures/life", self.root, dirs_exist_ok=True)
        self.catalog = Catalog(
            SchemaStore(fixture_root=REPO), REPO / "tests/contracts/profiles.json"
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
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertFalse(report.valid, report.to_dict())
        errors = [error for error in report.diagnostics if error.code == code]
        self.assertTrue(errors, report.to_dict())
        if pointer is not None:
            self.assertEqual(errors[0].pointer, pointer, report.to_dict())
        self.catalog.store.validator("contracts/validation/report.schema.json").validate(
            report.to_dict()
        )

    def test_taxa_entries_and_closed_publication(self) -> None:
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        values = [
            self.value(str(p.parent.relative_to(self.root)))
            for p in self.root.rglob("_entity.json")
        ]
        counts = Counter(str(value["profile"]) for value in values)
        self.assertEqual(counts["life.taxon"], 5)
        self.assertEqual(counts["life.entry"], 3)
        self.assertEqual(counts["life.breed-classification"], 1)
        self.assertEqual(report.entities, 14)
        report = validate(
            self.root / "knowledge",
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
        self.assertTrue(
            validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
        )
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

    def test_taxonomic_parent_is_independent_of_folder(self) -> None:
        self.change(DOMESTIC, "parentNameUsageID", "taxon-genus")
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_nested_definition_does_not_infer_parent(self) -> None:
        value = self.value(GENUS)
        data = value["data"]
        assert isinstance(data, dict)
        del data["parentNameUsageID"]
        self.update(GENUS, value)
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_taxon_definition_stays_inside_taxonomies(self) -> None:
        target = self.root / "knowledge/biomedical/life/editorial/classification"
        shutil.move(self.root / ROOT, target)
        self.check_error("life.path_root")

    def test_object_nesting_does_not_create_a_relation(self) -> None:
        original = self.value(ANIMAL)
        target = self.root / BREED / "nested-animal"
        shutil.move(self.root / ANIMAL, target)
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(self.value(BREED + "/nested-animal"), original)

    def test_move_without_reclassification_preserves_consumers_and_ids(self) -> None:
        original = self.value("knowledge/catalog/products/sample")
        before = self.value(BREED)
        target = "knowledge/biomedical/life/editorial/another-group/renamed-breed"
        (self.root / target).parent.mkdir(parents=True)
        shutil.move(self.root / BREED, self.root / target)
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(self.value(target), before)
        self.assertEqual(self.value("knowledge/catalog/products/sample"), original)

    def test_renaming_and_translation_preserve_references(self) -> None:
        for folder in (DOMESTIC, BREED):
            entity = self.value(folder)
            localized = entity["localizedContent"]
            assert isinstance(localized, dict) and isinstance(localized["name"], dict)
            localized["name"]["pt-BR"] = "Nome revisado"
            self.update(folder, entity)
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_duplicate_identity(self) -> None:
        value = self.value(SYNONYM)
        value["id"] = "taxon-domestic"
        self.update(SYNONYM, value)
        self.check_error("id.duplicate", "/id")

    def test_editorial_variation_has_an_explicit_parent_and_matching_classification(self) -> None:
        folder = SPECIES + "/breeds"
        shutil.copytree(self.root / CLASSIFICATION, self.root / folder)
        classification = self.value(folder)
        classification["id"] = "species-breeds"
        classification["data"] = {"taxonId": "taxon-species"}
        self.update(folder, classification)
        self.change(
            VARIETY,
            "classification",
            {"id": "species-breeds", "profile": "life.breed-classification"},
        )
        self.check_error("life.classification_context", "/data/parentEntryId")
        value = self.value(VARIETY)
        data = value["data"]
        assert isinstance(data, dict)
        del data["parentEntryId"]
        self.update(VARIETY, value)
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_entry_requires_explicit_typed_classification(self) -> None:
        self.change(ANIMAL, "classification", {"id": "missing", "profile": "life.taxon"})
        self.check_error("reference.missing", "/data/classification/id")
        self.change(ANIMAL, "classification", {"id": "breed-example", "profile": "life.taxon"})
        self.check_error("reference.profile", "/data/classification/id")
        self.change(ANIMAL, "classification", {"id": "breed-example", "profile": "life.entry"})
        self.check_error("schema.enum", "/data/classification/profile")
        self.change(ANIMAL, "classification", {"id": "taxon-domestic"})
        self.check_error("schema.required", "/data/classification")
        value = self.value(ANIMAL)
        value["data"] = {}
        self.update(ANIMAL, value)
        self.check_error("schema.required", "/data")

    def test_entry_can_reference_different_ranks_including_taxa_with_descendants(self) -> None:
        ids = tuple(
            str(self.value(str(p.parent.relative_to(self.root)))["id"])
            for p in self.root.rglob("_entity.json")
        )
        for taxon in ("taxon-root", "taxon-genus", "taxon-species", "taxon-domestic"):
            with self.subTest(taxon=taxon):
                self.change(ANIMAL, "classification", {"id": taxon, "profile": "life.taxon"})
                report = validate(
                    self.root / "knowledge",
                    self.catalog,
                    mode="publication",
                    locale="pt-BR",
                    ids=ids,
                    inspectors=self.rules,
                )
                self.assertTrue(report.valid, report.to_dict())

    def test_non_animal_entry_publishes_with_the_same_profile(self) -> None:
        root = self.value(ROOT)
        root["data"] = {
            "scientificName": "Plantae",
            "taxonRank": "kingdom",
            "taxonomicStatus": "accepted",
            "nameAccordingToSourceId": "classification",
        }
        root["localizedContent"] = {"name": {"pt-BR": "Plantas"}}
        self.update(ROOT, root)
        entry = self.value(ANIMAL)
        entry["data"] = {"classification": {"id": "taxon-root", "profile": "life.taxon"}}
        entry["localizedContent"] = {"name": {"pt-BR": "Objeto editorial de plantas"}}
        self.update(ANIMAL, entry)
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=(str(entry["id"]), "taxon-root"),
            locale="pt-BR",
            inspectors=self.rules,
        )
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(entry["profile"], "life.entry")

    def test_entry_classified_by_science_requires_an_accepted_taxon(self) -> None:
        self.change(ANIMAL, "classification", {"id": "taxon-synonym", "profile": "life.taxon"})
        self.check_error("life.accepted", "/data/classification/id")

    def test_entries_reference_science_instead_of_redeclaring_it(self) -> None:
        self.change(ANIMAL, "taxonRank", "species")
        self.check_error("schema.additional_properties", "/data")

    def test_editorial_entry_cannot_live_in_taxonomies(self) -> None:
        shutil.move(self.root / ANIMAL, self.root / BASE / "animal")
        self.check_error("life.path_root")

    def test_editorial_parent_cycle(self) -> None:
        self.change(BREED, "parentEntryId", "breed-variety")
        self.check_error("life.cycle")

    def test_editorial_parent_requires_an_existing_entry(self) -> None:
        self.change(VARIETY, "parentEntryId", "missing")
        self.check_error("reference.missing", "/data/parentEntryId")
        self.change(VARIETY, "parentEntryId", "taxon-domestic")
        self.check_error("reference.profile", "/data/parentEntryId")

    def test_source_context_is_required_and_resolved(self) -> None:
        self.change(SPECIES, "nameAccordingToSourceId", "missing")
        self.check_error("reference.source", "/data/nameAccordingToSourceId")

    def test_partial_measurement_and_variable_origin_are_explicit(self) -> None:
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertNotIn("max", json.dumps(self.value(BREED)))
        self.assertNotIn('"varied"', json.dumps(self.value(ANIMAL)))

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
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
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
            self.root / "knowledge",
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
        self.assertTrue(
            validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
        )
        report = validate(
            self.root / "knowledge",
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
                "vet_knowledge",
                "validate",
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
        self.assertEqual(json.loads(result.stdout)["status"], "valid")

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
        self.check_error("schema.additional_properties", "/data")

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
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_classifications_resolve_concepts_scope_and_cardinality(self) -> None:
        self.change(
            BREED,
            "classifications",
            [{"vocabularyId": "life-morphology", "conceptIds": ["brachycephalic"]}],
        )
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        cases: tuple[tuple[dict[str, JSONValue], str], ...] = (
            ({"vocabularyId": "life-morphology", "conceptIds": ["missing"]}, "concept.missing"),
            ({"vocabularyId": "life-morphology", "conceptIds": ["shapes"]}, "concept.group"),
            (
                {
                    "vocabularyId": "life-morphology",
                    "conceptIds": ["brachycephalic", "mesocephalic"],
                },
                "selection.cardinality",
            ),
        )
        for selection, code in cases:
            with self.subTest(code=code):
                self.change(BREED, "classifications", [selection])
                self.check_error(code)
        self.change(
            "knowledge-taxonomies/biomedical/life/taxonomies/morphology",
            "scope",
            ["catalog.product"],
        )
        self.change(
            ANIMAL,
            "classifications",
            [{"vocabularyId": "life-morphology", "conceptIds": ["brachycephalic"]}],
        )
        self.check_error("selection.scope")

    def test_one_selection_per_axis_including_size(self) -> None:
        self.change(
            BREED,
            "classifications",
            [
                {"vocabularyId": "life-morphology", "conceptIds": ["brachycephalic"]},
                {"vocabularyId": "life-morphology", "conceptIds": ["mesocephalic"]},
            ],
        )
        self.check_error("life.classification_duplicate", "/data/classifications/1/vocabularyId")
        self.change(
            BREED, "classifications", [{"vocabularyId": "life-sizes", "conceptIds": ["medium"]}]
        )
        self.check_error("life.classification_duplicate")

    def test_publication_requires_the_selected_taxonomy(self) -> None:
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=("animal-example",),
            locale="pt-BR",
            inspectors=self.rules,
        )
        errors = [e for e in report.diagnostics if e.code == "publication.dependency"]
        self.assertEqual({e.related_id for e in errors}, {"taxon-domestic"})

    def test_taxonomy_definitions_reject_animal_measurements(self) -> None:
        self.change(SPECIES, "features", {"origin": {"status": "variable"}})
        self.check_error("schema.additional_properties", "/data")


if __name__ == "__main__":
    unittest.main()
