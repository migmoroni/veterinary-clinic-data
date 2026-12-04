from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.model import Report
from vet_knowledge.schemas import LOCALES, Catalog, SchemaStore
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]
BIOLOGICAL = Path("knowledge-taxonomies/biomedical/life/taxonomies/biological")
GENUS = BIOLOGICAL / "example"
SPECIES = GENUS / "species"


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


class DescriptiveTaxonomyTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        shutil.copytree(REPO / "authoring/examples/life", self.root, dirs_exist_ok=True)
        self.catalog = Catalog(SchemaStore())

    def read(self, folder: Path) -> dict[str, JSONValue]:
        return obj(read_json(self.root, (folder / "_entity.json").as_posix()))

    def write(self, folder: Path, value: JSONValue) -> None:
        (self.root / folder / "_entity.json").write_text(json.dumps(value, ensure_ascii=False))

    def publish(self, locale: str = "pt-BR", *, objects: bool = False) -> Report:
        ids: tuple[str, ...] = ("example-taxon", "example-species")
        if objects:
            ids += (
                "animal-example",
                "example-breed",
                "example-species-breeds",
                "reading-life-classes",
            )
        return validate(
            self.root / "knowledge", self.catalog, mode="publication", ids=ids, locale=locale
        )

    def test_taxonomy_pages_publish_without_editorial_objects(self) -> None:
        shutil.rmtree(self.root / "knowledge/biomedical/life/editorial")
        for locale in ("pt-BR", "en-US"):
            report = self.publish(locale)
            self.assertTrue(report.valid, report.to_dict())
            self.assertEqual(report.entities, 4)
            self.assertEqual(report.selected, 2)

    def test_objects_reference_the_descriptive_taxon_without_copying_it(self) -> None:
        report = self.publish(objects=True)
        self.assertTrue(report.valid, report.to_dict())
        species = self.read(SPECIES)
        self.assertIn("summary", obj(species["localizedContent"]))
        for path in (self.root / "knowledge/biomedical/life/editorial").rglob("_entity.json"):
            value = obj(read_json(self.root, path.relative_to(self.root).as_posix()))
            target = obj(obj(value["data"])["classification"])
            if target["profile"] == "life.breed-classification":
                classification = self.read(SPECIES / "breeds")
                self.assertEqual(target["id"], classification["id"])
                self.assertEqual(obj(classification["data"])["taxonId"], species["id"])
            else:
                self.assertEqual(target, {"id": species["id"], "profile": "life.taxon"})
            self.assertNotEqual(value["id"], species["id"])
            self.assertNotIn("scientificName", obj(value["data"]))

    def test_missing_page_is_incomplete_authoring_and_blocks_publication(self) -> None:
        value = self.read(SPECIES)
        value.pop("editorial", None)
        self.write(SPECIES, value)
        shutil.rmtree(self.root / SPECIES / "_content", ignore_errors=True)
        self.assertTrue(validate(self.root / "knowledge", self.catalog).valid)
        report = self.publish()
        self.assertIn("life.publication_editorial", {d.code for d in report.diagnostics})

    def test_page_translation_has_no_fallback(self) -> None:
        value = self.read(SPECIES)
        del obj(obj(value["editorial"])["documents"])["en-US"]
        self.write(SPECIES, value)
        (self.root / SPECIES / "_content/en-US.md").unlink()
        self.assertTrue(self.publish().valid)
        report = self.publish("en-US")
        self.assertIn("life.publication_editorial", {d.code for d in report.diagnostics})

    def test_parent_text_cannot_fill_a_child_page(self) -> None:
        (self.root / SPECIES / "_content/pt-BR.md").write_text("## [Sobre](#description)\n")
        self.assertTrue(validate(self.root / "knowledge", self.catalog).valid)
        report = self.publish()
        errors = [d for d in report.diagnostics if d.code == "editorial.section_empty"]
        self.assertEqual(len(errors), 1, report.to_dict())
        self.assertEqual(errors[0].file, (SPECIES / "_content/pt-BR.md").as_posix())

    def test_draft_taxon_page_is_not_publishable(self) -> None:
        value = self.read(SPECIES)
        obj(obj(obj(value["editorial"])["documents"])["pt-BR"])["status"] = "draft"
        self.write(SPECIES, value)
        self.assertTrue(validate(self.root / "knowledge", self.catalog).valid)
        self.assertIn("editorial.review", {d.code for d in self.publish().diagnostics})

    def test_registry_cannot_remove_the_taxon_description(self) -> None:
        (self.root / "knowledge-taxonomies/_standards").mkdir(exist_ok=True)
        registry = obj(read_json(REPO, "authoring/sections.json"))
        rules = registry["profiles"]
        assert isinstance(rules, list)
        for rule in rules:
            if obj(rule)["profile"] == "life.taxon":
                obj(rule)["requiredSections"] = []
        (self.root / "knowledge-taxonomies/_standards/sections.json").write_text(
            json.dumps(registry)
        )
        report = validate(self.root / "knowledge", self.catalog)
        self.assertIn("editorial.registry_minimum", {d.code for d in report.diagnostics})

    def test_moving_a_taxon_and_its_page_keeps_relationships(self) -> None:
        before = self.read(SPECIES)
        target = BIOLOGICAL / "renamed-species"
        shutil.move(self.root / SPECIES, self.root / target)
        self.assertEqual(self.read(target), before)
        report = self.publish(objects=True)
        self.assertTrue(report.valid, report.to_dict())

    def test_taxon_page_entity_links_require_the_target_in_publication(self) -> None:
        path = self.root / SPECIES / "_content/pt-BR.md"
        text = path.read_text().replace(
            "## [Referências](#references)",
            "[Animal](entity:animal-example)\n\n## [Referências](#references)",
        )
        path.write_text(text)
        report = self.publish()
        self.assertIn("publication.dependency", {d.code for d in report.diagnostics})
        self.assertTrue(self.publish(objects=True).valid)

    def test_parent_page_does_not_require_children_or_editorial_objects(self) -> None:
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=("example-taxon",),
            locale="pt-BR",
        )
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(report.selected, 1)

    def test_summary_is_optional_and_does_not_supply_page_text(self) -> None:
        value = self.read(SPECIES)
        obj(value["localizedContent"]).pop("summary")
        self.write(SPECIES, value)
        self.assertTrue(self.publish().valid)
        self.assertNotIn("summary", obj(self.read(SPECIES)["localizedContent"]))
        obj(value["localizedContent"])["summary"] = {"pt-BR": "Resumo disponível"}
        self.write(SPECIES, value)
        (self.root / SPECIES / "_content/pt-BR.md").write_text("## [Sobre](#description)\n")
        self.assertIn("editorial.section_empty", {d.code for d in self.publish().diagnostics})

    def test_taxon_media_belongs_only_to_its_immediate_owner(self) -> None:
        value = self.read(GENUS)
        obj(value["editorial"])["resources"] = [
            {
                "id": "outline",
                "kind": "document",
                "use": "informative",
                "variants": [{"path": "_media/outline.pdf", "mimeType": "application/pdf"}],
                "creators": ["Synthetic author"],
                "license": {"name": "Synthetic test permission"},
                "localizedContent": {"caption": {"pt-BR": "Documento ilustrativo do táxon"}},
            }
        ]
        self.write(GENUS, value)
        media = self.root / GENUS / "_media"
        media.mkdir()
        (media / "outline.pdf").write_bytes(b"%PDF-1.7\n1 0 obj\n<<>>\nendobj\n%%EOF\n")
        for folder in (GENUS, SPECIES):
            document = self.root / folder / "_content/pt-BR.md"
            document.write_text(
                document.read_text().replace(
                    "## [Referências](#references)",
                    "[Outline](../_media/outline.pdf)\n\n## [Referências](#references)",
                )
            )
            report = self.publish()
            if folder == GENUS:
                self.assertTrue(report.valid, report.to_dict())
            else:
                errors = [d for d in report.diagnostics if d.code == "editorial.media_missing"]
                self.assertEqual(len(errors), 1, report.to_dict())
                self.assertEqual(errors[0].file, (SPECIES / "_content/pt-BR.md").as_posix())

    def test_every_corpus_taxonomic_level_has_its_own_manifest_and_page(self) -> None:
        root = REPO
        biological = root / BIOLOGICAL
        self.assertTrue((biological / "eukaryota/_entity.json").is_file())
        for folder in sorted(p for p in biological.rglob("*") if p.is_dir()):
            if any(part.startswith("_") for part in folder.relative_to(biological).parts):
                continue
            with self.subTest(folder=folder.relative_to(root)):
                value = obj(read_json(root, (folder / "_entity.json").relative_to(root).as_posix()))
                expected = "life.breed-classification" if folder.name == "breeds" else "life.taxon"
                self.assertEqual(value["profile"], expected)
                documents = obj(obj(value["editorial"])["documents"])
                self.assertTrue(documents)
                for document in documents.values():
                    self.assertTrue((folder / str(obj(document)["path"])).is_file())
                self.assertEqual(set(documents), set(LOCALES))
                self.assertEqual(set(obj(obj(value["localizedContent"])["summary"])), set(LOCALES))
