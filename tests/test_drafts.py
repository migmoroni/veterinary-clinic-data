from __future__ import annotations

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


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


class DraftTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "knowledge").mkdir()
        (self.root / "knowledge-taxonomies").mkdir()
        self.catalog = Catalog(SchemaStore())

    def entity(self, profile: str, data: dict[str, JSONValue]) -> dict[str, JSONValue]:
        return {
            "id": "example",
            "profile": profile,
            "schemaVersion": 1,
            "data": data,
            "localizedContent": {"name": {"pt-BR": "Exemplo"}},
        }

    def write(self, path: str, value: JSONValue) -> None:
        target = self.root / path / "_entity.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value))

    def report(self, mode: str = "authoring") -> Report:
        return validate(
            self.root / "knowledge",
            self.catalog,
            mode=mode,
            ids=("example",) if mode == "publication" else (),
            locale="pt-BR" if mode == "publication" else None,
        )

    def test_unknown_taxonomy_is_omitted_in_authoring_and_required_for_publication(self) -> None:
        value = self.entity("life.taxon", {})
        self.write("knowledge-taxonomies/biomedical/life/taxonomies/biological/draft", value)
        self.assertTrue(self.report().valid, self.report().to_dict())
        result = self.report("publication")
        self.assertFalse(result.valid)
        self.assertEqual(
            {d.pointer for d in result.diagnostics if d.code == "life.publication_required"},
            {
                "/data/scientificName",
                "/data/taxonRank",
                "/data/taxonomicStatus",
                "/data/nameAccordingToSourceId",
            },
        )
        self.assertEqual(
            read_json(
                self.root,
                "knowledge-taxonomies/biomedical/life/taxonomies/biological/draft/_entity.json",
            ),
            value,
        )

    def test_unknown_substance_nature_is_authoring_only(self) -> None:
        self.write(
            "knowledge/biomedical/substance/editorial/draft",
            self.entity("substance.definition", {}),
        )
        self.assertTrue(self.report().valid, self.report().to_dict())
        result = self.report("publication")
        self.assertIn("substance.publication_nature", {d.code for d in result.diagnostics})
        self.assertIn("substance.publication_source", {d.code for d in result.diagnostics})

    def test_present_unknown_nature_is_not_an_unchecked_sentinel(self) -> None:
        self.write(
            "knowledge/biomedical/substance/editorial/draft",
            self.entity("substance.definition", {"nature": "unknown"}),
        )
        self.assertFalse(self.report().valid)

    def test_present_scientific_name_and_status_remain_validated(self) -> None:
        self.write(
            "knowledge-taxonomies/biomedical/life/taxonomies/biological/draft",
            self.entity("life.taxon", {"taxonRank": "species", "scientificName": "Cachorro"}),
        )
        self.assertIn("schema.pattern", {d.code for d in self.report().diagnostics})
        self.write(
            "knowledge-taxonomies/biomedical/life/taxonomies/biological/draft",
            self.entity("life.taxon", {"taxonomicStatus": "synonym"}),
        )
        self.assertIn("schema.required", {d.code for d in self.report().diagnostics})

    def test_present_source_and_parent_still_resolve(self) -> None:
        self.write(
            "knowledge-taxonomies/biomedical/life/taxonomies/biological/draft",
            self.entity(
                "life.taxon", {"nameAccordingToSourceId": "missing", "parentNameUsageID": "missing"}
            ),
        )
        codes = {d.code for d in self.report().diagnostics}
        self.assertIn("reference.source", codes)
        self.assertIn("reference.missing", codes)

    def test_consumers_can_author_against_taxa_under_review(self) -> None:
        shutil.rmtree(self.root)
        shutil.copytree(REPO / "tests/fixtures/protocols", self.root, dirs_exist_ok=True)
        relative = (
            "knowledge-taxonomies/biomedical/life/taxonomies/biological/genus/species/_entity.json"
        )
        value = obj(read_json(self.root, relative))
        data = obj(value["data"])
        for field in ("scientificName", "taxonRank", "taxonomicStatus", "nameAccordingToSourceId"):
            data.pop(field)
        (self.root / relative).write_text(json.dumps(value))
        report = validate(self.root / "knowledge", self.catalog)
        self.assertTrue(report.valid, report.to_dict())
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=("taxon-species",),
            locale="pt-BR",
        )
        self.assertIn("life.publication_required", {d.code for d in report.diagnostics})

    def test_market_is_a_relation_without_availability_or_authorization(self) -> None:
        value = self.entity(
            "catalog.product",
            {"kind": "general", "marketAreas": [{"placeId": "missing", "sourceId": "editorial"}]},
        )
        value["sources"] = [{"id": "editorial", "title": "Cadastro editorial"}]
        self.write("knowledge/catalog/products/editorial/draft", value)
        self.assertIn("reference.missing", {d.code for d in self.report().diagnostics})

    def test_unknown_target_purpose_is_not_inferred_from_the_product(self) -> None:
        shutil.rmtree(self.root)
        shutil.copytree(REPO / "tests/fixtures/protocols", self.root, dirs_exist_ok=True)
        relative = "knowledge/catalog/products/editorial/combo/_entity.json"
        value = obj(read_json(self.root, relative))
        targets = obj(value["data"])["targets"]
        assert isinstance(targets, list)
        obj(targets[0]).pop("purpose")
        (self.root / relative).write_text(json.dumps(value))
        self.assertTrue(validate(self.root / "knowledge", self.catalog).valid)
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=("product-combo",),
            locale="pt-BR",
        )
        self.assertIn("catalog.publication_target_purpose", {d.code for d in report.diagnostics})

    def test_checksums_remain_mandatory_in_the_test_corpus(self) -> None:
        testing = self.root / "knowledge-test"
        (self.root / "knowledge").rename(testing)
        value = self.entity("substance.definition", {})
        value["sources"] = [{"id": "synthetic", "title": "Exemplo estrutural"}]
        value["identifiers"] = [
            {
                "system": "https://www.cas.org/cas-data/cas-registry",
                "value": "1234-56-7",
                "sourceId": "synthetic",
            }
        ]
        self.write("knowledge-test/biomedical/substance/editorial/example", value)
        self.assertIn(
            "substance.cas_checksum", {d.code for d in validate(testing, self.catalog).diagnostics}
        )
        identifiers = value["identifiers"]
        assert isinstance(identifiers, list)
        obj(identifiers[0])["value"] = "1234-56-6"
        self.write("knowledge-test/biomedical/substance/editorial/example", value)
        self.assertTrue(
            validate(testing, self.catalog).valid, validate(testing, self.catalog).to_dict()
        )

    def test_product_stage_and_spectrum_are_typed_and_sourced(self) -> None:
        data: dict[str, JSONValue] = {
            "kind": "medicinal",
            "applicableLifeStages": [{"stage": "young", "sourceId": "missing"}],
        }
        value = self.entity("catalog.product", data)
        self.write("knowledge/catalog/products/editorial/example", value)
        self.assertFalse(self.report().valid)
        data["applicableLifeStages"] = [{"stage": "juvenile", "sourceId": "missing"}]
        self.write("knowledge/catalog/products/editorial/example", value)
        self.assertIn("reference.source", {d.code for d in self.report().diagnostics})
        value["sources"] = [{"id": "editorial", "title": "Cadastro editorial"}]
        data["applicableLifeStages"] = [{"stage": "juvenile", "sourceId": "editorial"}]
        data["therapeuticSpectrum"] = {"kind": "broad", "sourceId": "editorial"}
        self.write("knowledge/catalog/products/editorial/example", value)
        self.assertTrue(self.report().valid, self.report().to_dict())
        data["kind"] = "general"
        self.write("knowledge/catalog/products/editorial/example", value)
        self.assertFalse(self.report().valid)
