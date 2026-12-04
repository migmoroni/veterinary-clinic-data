from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.corpus import manifest_paths
from vet_knowledge.io import JSONValue
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]
TAXON = "biomedical/life/taxonomies/biological/canis"
ANIMAL = "biomedical/life/editorial/dog"


class CompositionTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.shared = self.base / "knowledge-taxonomies"
        self.official = self.base / "knowledge"
        self.testing = self.base / "knowledge-test"
        for root in (self.shared, self.official, self.testing):
            root.mkdir()
        self.catalog = Catalog(SchemaStore())
        self.taxon: dict[str, JSONValue] = {
            "id": "canis",
            "profile": "life.taxon",
            "schemaVersion": 1,
            "data": {},
            "localizedContent": {"name": {"en-US": "Canis"}},
        }
        self.animal: dict[str, JSONValue] = {
            "id": "dog",
            "profile": "life.entry",
            "schemaVersion": 1,
            "data": {"classification": {"id": "canis", "profile": "life.taxon"}},
            "localizedContent": {"name": {"en-US": "Dog"}},
        }
        self.write(self.shared, TAXON, self.taxon)
        self.write(self.official, ANIMAL, self.animal)

    def write(self, root: Path, folder: str, value: JSONValue) -> None:
        path = root / folder / "_entity.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))

    def codes(self, root: Path | None = None) -> set[str]:
        return {d.code for d in validate(root or self.official, self.catalog).diagnostics}

    def test_two_sources_form_one_catalog(self) -> None:
        report = validate(self.official, self.catalog)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(report.entities, 2)
        paths = manifest_paths(self.official)
        self.assertEqual(paths["canis"], "knowledge-taxonomies/" + TAXON + "/_entity.json")
        self.assertEqual(paths["dog"], "knowledge/" + ANIMAL + "/_entity.json")

    def test_test_editorial_uses_same_shared_entities(self) -> None:
        self.write(self.testing, ANIMAL, self.animal)
        report = validate(self.testing, self.catalog)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(report.entities, 2)

    def test_other_editorial_is_not_read(self) -> None:
        self.write(self.testing, ANIMAL, self.animal)
        (self.testing / ANIMAL / "_entity.json").write_text("broken")
        self.assertFalse(self.codes())
        self.assertIn("json.syntax", self.codes(self.testing))

    def test_reference_cannot_resolve_from_other_editorial(self) -> None:
        self.animal["data"] = {"classification": {"id": "only-in-test", "profile": "life.taxon"}}
        self.write(self.official, ANIMAL, self.animal)
        self.taxon["id"] = "only-in-test"
        self.write(self.testing, TAXON, self.taxon)
        self.assertIn("reference.missing", self.codes())

    def test_duplicate_id_across_sources_fails(self) -> None:
        self.animal["id"] = "canis"
        self.write(self.official, ANIMAL, self.animal)
        report = validate(self.official, self.catalog)
        collision = next(d for d in report.diagnostics if d.code == "id.duplicate")
        self.assertIn("knowledge", collision.file)
        self.assertIn("knowledge-taxonomies/", collision.message)

    def test_taxonomy_in_editorial_source_fails(self) -> None:
        self.taxon["id"] = "misplaced"
        self.write(self.official, TAXON, self.taxon)
        self.assertIn("source.role", self.codes())

    def test_object_in_taxonomy_source_fails(self) -> None:
        self.animal["id"] = "misplaced"
        self.write(self.shared, ANIMAL, self.animal)
        self.assertIn("source.role", self.codes())

    def test_missing_shared_source_fails_without_fallback(self) -> None:
        shutil.rmtree(self.shared)
        self.assertIn("path.root", self.codes())

    def test_shared_source_symlink_is_rejected(self) -> None:
        target = self.base / "outside"
        self.shared.rename(target)
        self.shared.symlink_to(target, target_is_directory=True)
        self.assertIn("path.symlink", self.codes())

    def test_selected_source_symlink_is_rejected(self) -> None:
        shutil.rmtree(self.official)
        self.official.symlink_to(self.testing, target_is_directory=True)
        self.assertIn("path.symlink", self.codes())

    def test_global_entity_budget(self) -> None:
        with patch("vet_knowledge.validation.MAX_ENTITIES", 1):
            self.assertIn("limit.entities", self.codes())

    def test_global_entry_budget(self) -> None:
        count = max(sum(1 for _ in root.rglob("*")) for root in (self.official, self.shared))
        with patch("vet_knowledge.validation.MAX_ENTRIES", count):
            self.assertIn("limit.entries", self.codes())

    def test_publication_dependency_crosses_sources(self) -> None:
        report = validate(
            self.official, self.catalog, mode="publication", ids=("dog",), locale="en-US"
        )
        self.assertIn("publication.dependency", {d.code for d in report.diagnostics})
        self.assertNotIn("reference.missing", {d.code for d in report.diagnostics})

    def test_only_shared_registry_is_accepted(self) -> None:
        folder = self.official / "_standards"
        folder.mkdir()
        (folder / "sections.json").write_text("{}")
        self.assertIn("path.reserved", self.codes())

    def test_inventory_cannot_write_to_either_editorial_or_shared(self) -> None:
        for root in (self.official, self.testing, self.shared):
            with self.subTest(root=root.name):
                output = root / "inventory.jsonl"
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "vet_knowledge",
                        "validate",
                        "--root",
                        str(self.official),
                        "--media-inventory",
                        str(output),
                    ],
                    cwd=REPO,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 2)
                self.assertIn("output.source", result.stdout)
                self.assertFalse(output.exists())

    def test_manifest_discovery_rejects_shared_symlink(self) -> None:
        path = self.shared / TAXON / "_entity.json"
        target = self.base / "external.json"
        path.rename(target)
        path.symlink_to(target)
        from vet_knowledge.io import InputError

        with self.assertRaises(InputError):
            manifest_paths(self.official)

    def test_media_inventory_keeps_source_and_owner_for_identical_local_paths(self) -> None:
        image = (
            REPO
            / "authoring/examples/editorial/knowledge"
            / "catalog/manufacturers/editorial/synthetic/_media/image.png"
        ).read_bytes()
        for root, folder, value in (
            (self.shared, TAXON, self.taxon),
            (self.official, ANIMAL, self.animal),
        ):
            value["editorial"] = {
                "resources": [
                    {
                        "id": "image",
                        "kind": "image",
                        "use": "informative",
                        "variants": [{"path": "_media/image.png", "mimeType": "image/png"}],
                        "creators": ["Synthetic author"],
                        "license": {"name": "Synthetic test permission"},
                        "localizedContent": {"alt": {"en-US": "Synthetic image"}},
                    }
                ]
            }
            self.write(root, folder, value)
            path = root / folder / "_media/image.png"
            path.parent.mkdir()
            path.write_bytes(image)
        records: list[dict[str, JSONValue]] = []
        report = validate(self.official, self.catalog, media_sink=records.append)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(len(records), 2)
        self.assertEqual({str(r["entityId"]) for r in records}, {"canis", "dog"})
        self.assertEqual(
            {str(r["path"]) for r in records},
            {
                "knowledge-taxonomies/" + TAXON + "/_media/image.png",
                "knowledge/" + ANIMAL + "/_media/image.png",
            },
        )
        for record in records:
            self.assertEqual(record["sha256"], hashlib.sha256(image).hexdigest())

    def test_shared_page_resolves_editorial_link_by_id(self) -> None:
        registry = self.shared / "_standards/sections.json"
        registry.parent.mkdir()
        shutil.copyfile(REPO / "authoring/sections.json", registry)
        self.taxon["editorial"] = {
            "documents": {
                "en-US": {
                    "id": "page",
                    "path": "_content/en-US.md",
                    "status": "draft",
                }
            }
        }
        self.write(self.shared, TAXON, self.taxon)
        page = self.shared / TAXON / "_content/en-US.md"
        page.parent.mkdir()
        page.write_text("## [Description](#description)\n\n[Dog](entity:dog)\n")
        report = validate(self.official, self.catalog)
        self.assertTrue(report.valid, report.to_dict())
        page.write_text("## [Description](#description)\n\n[Missing](entity:absent)\n")
        report = validate(self.official, self.catalog)
        self.assertTrue(
            any(
                d.related_id == "absent" and d.file.startswith("knowledge-taxonomies/")
                for d in report.diagnostics
            ),
            report.to_dict(),
        )

    def test_identical_id_and_content_still_cannot_be_copied_to_editorial(self) -> None:
        self.write(self.official, TAXON, self.taxon)
        self.assertIn("id.duplicate", self.codes())

    def test_unused_editorial_is_not_needed_for_the_composition(self) -> None:
        self.testing.rmdir()
        self.assertFalse(self.codes())
