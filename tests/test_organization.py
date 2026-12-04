from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from vet_knowledge.io import read_json
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]


class OrganizationTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        shutil.copytree(REPO / "tests/fixtures/protocols", self.root, dirs_exist_ok=True)
        self.catalog = Catalog(SchemaStore())

    def test_reorganize_objects_and_taxonomies_without_changing_relationships(self) -> None:
        before = {}
        paths = sorted(self.root.rglob("_entity.json"))
        profiles = set()
        for path in paths:
            value = read_json(self.root, path.relative_to(self.root).as_posix())
            assert isinstance(value, dict) and isinstance(value["id"], str)
            before[value["id"]] = value
            profiles.add(value["profile"])
            parts = path.relative_to(self.root).parts
            section = "taxonomies" if "taxonomies" in parts else "editorial"
            prefix = Path(*parts[: parts.index(section) + 1])
            if value["profile"] in ("life.taxon", "life.breed-classification"):
                prefix /= "biological"
            destination = self.root / prefix / "reorganized" / value["id"]
            destination.mkdir(parents=True)
            for child in tuple(path.parent.iterdir()):
                if child.name in ("_entity.json", "_content", "_media"):
                    shutil.move(child, destination / child.name)
        report = validate(self.root / "knowledge", self.catalog)
        self.assertTrue(report.valid, report.to_dict())
        after = {}
        for path in self.root.rglob("_entity.json"):
            value = json.loads(path.read_text())
            after[value["id"]] = value
        self.assertEqual(after, before)
        self.assertTrue(
            {
                "clinical.protocol",
                "geo.place",
                "catalog.product",
                "catalog.organization",
                "substance.definition",
                "condition.monograph",
                "life.taxon",
                "knowledge.vocabulary",
            }
            <= profiles
        )

    def test_vocabulary_cannot_be_an_editorial_object(self) -> None:
        source = self.root / "knowledge-taxonomies/catalog/products/taxonomies/product-types"
        shutil.move(source, self.root / "knowledge/catalog/products/editorial/product-types")
        report = validate(self.root / "knowledge", self.catalog)
        self.assertIn("vocabulary.path_root", {e.code for e in report.diagnostics})

    def test_product_cannot_be_a_taxonomy_definition(self) -> None:
        source = self.root / "knowledge/catalog/products/editorial/combo"
        shutil.move(source, self.root / "knowledge-taxonomies/catalog/products/taxonomies/product")
        report = validate(self.root / "knowledge", self.catalog)
        self.assertIn("catalog.path_root", {e.code for e in report.diagnostics})
