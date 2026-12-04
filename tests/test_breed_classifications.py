from __future__ import annotations

import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.model import Report
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]
BIOLOGICAL = Path("knowledge-taxonomies/biomedical/life/taxonomies/biological")
SPECIES = BIOLOGICAL / "example/species"
CLASSIFICATION = SPECIES / "breeds"
BREED = Path("knowledge/biomedical/life/editorial/example/species/breed")
IDS = ("example-taxon", "example-species", "example-species-breeds", "example-breed")


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


class BreedClassificationTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        shutil.copytree(REPO / "authoring/examples/life", self.root, dirs_exist_ok=True)
        self.catalog = Catalog(SchemaStore())

    def read(self, folder: Path) -> dict[str, JSONValue]:
        return obj(read_json(self.root, (folder / "_entity.json").as_posix()))

    def write(self, folder: Path, value: JSONValue) -> None:
        (self.root / folder).mkdir(parents=True, exist_ok=True)
        (self.root / folder / "_entity.json").write_text(json.dumps(value, ensure_ascii=False))

    def change(self, folder: Path, field: str, value: JSONValue) -> None:
        entity = self.read(folder)
        obj(entity["data"])[field] = value
        self.write(folder, entity)

    def publish(self, ids: tuple[str, ...] = IDS, locale: str = "pt-BR") -> Report:
        return validate(
            self.root / "knowledge", self.catalog, mode="publication", ids=ids, locale=locale
        )

    def assert_error(self, code: str, pointer: str | None = None) -> None:
        report = validate(self.root / "knowledge", self.catalog)
        errors = [d for d in report.diagnostics if d.code == code]
        self.assertTrue(errors, report.to_dict())
        if pointer is not None:
            self.assertEqual(errors[0].pointer, pointer, report.to_dict())

    def test_editorial_breed_reaches_science_through_its_terminal_classification(self) -> None:
        breed, classification, species = (
            self.read(BREED),
            self.read(CLASSIFICATION),
            self.read(SPECIES),
        )
        self.assertEqual(
            obj(breed["data"])["classification"],
            {"id": classification["id"], "profile": "life.breed-classification"},
        )
        self.assertEqual(obj(classification["data"]), {"taxonId": species["id"]})
        self.assertNotIn("taxonId", obj(breed["data"]))
        for locale in ("pt-BR", "en-US"):
            report = self.publish(locale=locale)
            self.assertTrue(report.valid, report.to_dict())

    def test_classification_can_publish_without_individual_breed_objects(self) -> None:
        shutil.rmtree(self.root / "knowledge/biomedical/life/editorial")
        report = self.publish(ids=IDS[:-1])
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(report.selected, 3)

    def test_parent_scientific_taxon_cannot_be_missing_or_wrong_profile(self) -> None:
        self.change(CLASSIFICATION, "taxonId", "missing")
        self.assert_error("reference.missing", "/data/taxonId")
        self.change(CLASSIFICATION, "taxonId", "example-breed")
        self.assert_error("reference.profile", "/data/taxonId")

    def test_parent_scientific_rank_must_be_species_or_subspecies(self) -> None:
        self.change(CLASSIFICATION, "taxonId", "example-taxon")
        self.assert_error("life.taxon_rank", "/data/taxonId")

    def test_parent_scientific_taxon_must_be_accepted(self) -> None:
        self.change(SPECIES, "taxonomicStatus", "synonym")
        value = self.read(SPECIES)
        obj(value["data"]).pop("parentNameUsageID")
        obj(value["data"])["acceptedNameUsageID"] = "example-taxon"
        self.write(SPECIES, value)
        self.assert_error("life.accepted", "/data/taxonId")

    def test_partial_parent_is_allowed_in_authoring_but_not_publication(self) -> None:
        value = self.read(SPECIES)
        value["data"] = {"parentNameUsageID": "example-taxon"}
        self.write(SPECIES, value)
        report = validate(self.root / "knowledge", self.catalog)
        self.assertTrue(report.valid, report.to_dict())
        self.assertIn("life.publication_required", {d.code for d in self.publish().diagnostics})

    def test_one_breed_classification_per_scientific_taxon(self) -> None:
        target = BIOLOGICAL / "duplicate"
        shutil.copytree(self.root / CLASSIFICATION, self.root / target)
        value = self.read(target)
        value["id"] = "duplicate-classification"
        self.write(target, value)
        self.assert_error("life.classification_duplicate_taxon", "/data/taxonId")

    def test_terminal_classification_cannot_parent_another_classification(self) -> None:
        self.change(CLASSIFICATION, "taxonId", "example-species-breeds")
        self.assert_error("reference.profile", "/data/taxonId")

    def test_terminal_classification_cannot_parent_scientific_taxa(self) -> None:
        self.change(SPECIES, "parentNameUsageID", "example-species-breeds")
        self.assert_error("reference.profile", "/data/parentNameUsageID")

    def test_breed_entry_needs_an_explicit_typed_classification(self) -> None:
        self.change(
            BREED, "classification", {"id": "missing", "profile": "life.breed-classification"}
        )
        self.assert_error("reference.missing", "/data/classification/id")
        self.change(
            BREED,
            "classification",
            {"id": "example-species", "profile": "life.breed-classification"},
        )
        self.assert_error("reference.profile", "/data/classification/id")
        value = self.read(BREED)
        obj(value["data"]).pop("classification")
        self.write(BREED, value)
        self.assert_error("schema.required", "/data")

    def test_breed_classification_has_no_scientific_rank_or_name(self) -> None:
        original = self.read(CLASSIFICATION)
        for field, text in (("scientificName", "Breeds"), ("taxonRank", "breed")):
            with self.subTest(field=field):
                value = copy.deepcopy(original)
                obj(value["data"])[field] = text
                self.write(CLASSIFICATION, value)
                self.assert_error("schema.additional_properties", "/data")

    def test_breed_object_cannot_be_stored_in_the_taxonomy(self) -> None:
        shutil.move(self.root / BREED, self.root / CLASSIFICATION / "individual-breed")
        self.assert_error("life.path_root", "/profile")

    def test_classification_cannot_be_stored_as_an_editorial_object(self) -> None:
        shutil.move(self.root / CLASSIFICATION, self.root / BREED / "classification")
        self.assert_error("life.path_root", "/profile")

    def test_classification_reference_declares_its_actual_profile(self) -> None:
        self.change(
            Path("knowledge/biomedical/life/editorial/example-animal"),
            "classification",
            {"id": IDS[2], "profile": "life.taxon"},
        )
        self.assert_error("reference.profile", "/data/classification/id")

    def test_breed_publication_requires_both_classification_and_scientific_ancestors(self) -> None:
        for missing in IDS[:-1]:
            with self.subTest(missing=missing):
                report = self.publish(
                    ids=tuple(identifier for identifier in IDS if identifier != missing)
                )
                errors = [d for d in report.diagnostics if d.code == "publication.dependency"]
                self.assertTrue(any(d.related_id == missing for d in errors), report.to_dict())

    def test_classification_page_is_required_for_publication(self) -> None:
        value = self.read(CLASSIFICATION)
        value.pop("editorial")
        self.write(CLASSIFICATION, value)
        shutil.rmtree(self.root / CLASSIFICATION / "_content")
        self.assertTrue(validate(self.root / "knowledge", self.catalog).valid)
        self.assertIn("life.publication_editorial", {d.code for d in self.publish().diagnostics})

    def test_missing_translation_does_not_use_the_parent_page(self) -> None:
        value = self.read(CLASSIFICATION)
        obj(obj(value["editorial"])["documents"]).pop("en-US")
        self.write(CLASSIFICATION, value)
        (self.root / CLASSIFICATION / "_content/en-US.md").unlink()
        self.assertTrue(self.publish().valid)
        report = self.publish(locale="en-US")
        self.assertIn("life.publication_editorial", {d.code for d in report.diagnostics})

    def test_registry_cannot_remove_description_requirement(self) -> None:
        registry = obj(read_json(self.root, "knowledge-taxonomies/_standards/sections.json"))
        profiles = registry["profiles"]
        assert isinstance(profiles, list)
        for profile in profiles:
            if obj(profile)["profile"] == "life.breed-classification":
                obj(profile)["requiredSections"] = []
        (self.root / "knowledge-taxonomies/_standards/sections.json").write_text(
            json.dumps(registry)
        )
        self.assert_error("editorial.registry_minimum")

    def test_definition_requires_its_own_reviewed_nonempty_description(self) -> None:
        value = self.read(CLASSIFICATION)
        obj(obj(obj(value["editorial"])["documents"])["pt-BR"])["status"] = "draft"
        self.write(CLASSIFICATION, value)
        self.assertIn("editorial.review", {d.code for d in self.publish().diagnostics})
        obj(obj(obj(value["editorial"])["documents"])["pt-BR"])["status"] = "reviewed"
        self.write(CLASSIFICATION, value)
        (self.root / CLASSIFICATION / "_content/pt-BR.md").write_text("## [Sobre](#description)\n")
        self.assertIn("editorial.section_empty", {d.code for d in self.publish().diagnostics})

    def test_moving_classification_keeps_breed_references_and_publication_valid(self) -> None:
        before = self.read(BREED)
        shutil.move(self.root / CLASSIFICATION, self.root / BIOLOGICAL / "another-folder")
        self.assertEqual(self.read(BREED), before)
        report = self.publish()
        self.assertTrue(report.valid, report.to_dict())
