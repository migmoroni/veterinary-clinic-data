from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.reading import Reader
from tools.reading_source import obj, snapshot
from tools.scale import media_entity
from vet_knowledge.io import InputError, JSONValue, read_json

REPO = Path(__file__).resolve().parents[1]
FIXTURE = REPO / "tests/fixtures/conditions"


class DirectReadingTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        shutil.copytree(FIXTURE, self.base, dirs_exist_ok=True)
        self.root = self.base / "knowledge"

    def test_original_files_are_typed_and_references_resolve(self) -> None:
        with Reader(self.root) as reader:
            proof = reader.prove()
        self.assertGreater(proof.entities, 0)
        self.assertGreater(proof.references, 0)
        self.assertEqual(set(proof.inputs), set(snapshot(self.root).manifests))
        self.assertTrue(all(p.endswith("/_entity.json") for p in proof.inputs))
        self.assertIn("knowledge.mesh-concept", proof.profiles)

    def test_other_editorial_and_excluded_folders_are_never_read(self) -> None:
        for name in ("knowledge-test", "backups", "nao-usar"):
            path = self.base / name
            path.mkdir()
            (path / "broken.json").write_text("INVALID")
        with Reader(self.root) as reader:
            self.assertGreater(reader.prove().entities, 0)

    def test_duplicate_identity_fails(self) -> None:
        path = next(self.root.rglob("_entity.json"))
        destination = self.root / "biomedical/conditions/editorial/duplicate"
        destination.mkdir()
        shutil.copyfile(path, destination / "_entity.json")
        with self.assertRaises(InputError):
            with Reader(self.root) as reader:
                reader.prove()

    def test_source_change_during_reading_never_reports_success(self) -> None:
        path = next(self.root.rglob("_entity.json"))
        with Reader(self.root) as reader:
            proof = reader.prove()
            path.write_text(path.read_text() + " ")
            with self.assertRaisesRegex(InputError, "mudou"):
                reader.confirm(proof)

    def test_symlink_is_rejected_before_duckdb(self) -> None:
        path = next(self.root.rglob("_entity.json"))
        original = self.base / "external.json"
        path.rename(original)
        path.symlink_to(original)
        with self.assertRaises(InputError):
            with Reader(self.root) as reader:
                reader.prove()

    def test_semantic_digest_ignores_keys_and_physical_folder(self) -> None:
        before = snapshot(self.root)
        path = next(self.root.rglob("_entity.json"))
        value = json.loads(path.read_text())
        path.write_text(json.dumps(dict(reversed(list(value.items())))))
        destination = path.parent.with_name("relocated")
        path.parent.rename(destination)
        after = snapshot(self.root)
        self.assertEqual(before.content, after.content)
        self.assertNotEqual(before.files, after.files)

    def test_document_edit_is_identified_by_owner_and_locale(self) -> None:
        before = snapshot(self.root)
        path = next((self.base / "knowledge-taxonomies").rglob("_content/*.md"))
        path.write_text(path.read_text() + "\nAdditional test paragraph.\n")
        after = snapshot(self.root)
        changes = before.changes(after)
        self.assertEqual(len(changes), 1)
        self.assertIn(":document:", changes[0])
        self.assertTrue(changes[0].endswith(path.stem))

    def test_invalid_data_fails_instead_of_being_dropped(self) -> None:
        path = next(self.root.rglob("_entity.json"))
        value = json.loads(path.read_text())
        obj(value["data"])["unknown"] = True
        path.write_text(json.dumps(value))
        with self.assertRaises(InputError):
            with Reader(self.root) as reader:
                reader.prove()

    def test_every_current_production_example_round_trips(self) -> None:
        roots = sorted((REPO / "authoring/examples").glob("**/knowledge"))
        roots.append(REPO / "tests/fixtures/reading-regulation/knowledge")
        self.assertGreaterEqual(len(roots), 6)
        for root in roots:
            with self.subTest(root=root):
                with Reader(root) as reader:
                    self.assertGreater(reader.prove().entities, 0)

    def test_entity_edit_changes_only_its_manifest_digest(self) -> None:
        before = snapshot(self.root)
        path = next(self.root.rglob("_entity.json"))
        value = json.loads(path.read_text())
        value["localizedContent"]["name"]["en-US"] = "Changed test name"
        path.write_text(json.dumps(value))
        changes = before.changes(snapshot(self.root))
        self.assertEqual(changes, [value["id"] + ":manifest"])

    def test_media_edit_changes_only_its_owned_resource_digest(self) -> None:
        value = media_entity(1, "sample.pdf", "application/pdf", "document")
        folder = self.root / "catalog/manufacturers/editorial/media"
        folder.mkdir(parents=True)
        (folder / "_entity.json").write_text(json.dumps(value))
        (folder / "_media").mkdir()
        media = folder / "_media/sample.pdf"
        original = next((REPO / "knowledge-test").rglob("_media/*.pdf"))
        shutil.copyfile(original, media)
        before = snapshot(self.root)
        media.write_bytes(media.read_bytes() + b"\n")
        self.assertEqual(
            before.changes(snapshot(self.root)),
            ["scale-media-1:resource:sample:und:_media/sample.pdf"],
        )

    def test_projection_loss_fails_even_when_duckdb_cast_returns_null(self) -> None:
        original = read_json(REPO, "tests/reading/types.json")
        assert isinstance(original, dict) and isinstance(original["profiles"], dict)
        for projection in original["profiles"].values():
            assert isinstance(projection, dict)
            projection["id"] = "BIGINT"

        def altered(root: Path, path: str) -> JSONValue:
            return original if path == "tests/reading/types.json" else read_json(root, path)

        with patch("tools.reading.read_json", side_effect=altered):
            with self.assertRaises(InputError) as caught:
                with Reader(self.root) as reader:
                    reader.prove()
        self.assertEqual(caught.exception.diagnostic.code, "reading.loss")

    def test_authoring_dx_needs_only_owned_files_and_references(self) -> None:
        folder = self.root / "biomedical/conditions/editorial/created"
        folder.mkdir()
        value: dict[str, JSONValue] = {
            "id": "reading-created-condition",
            "profile": "condition.monograph",
            "schemaVersion": 1,
            "localizedContent": {"name": {"en-US": "Synthetic authoring condition"}},
            "sources": [{"id": "evidence", "title": "Synthetic authoring source"}],
            "data": {
                "meshClassifications": [
                    {
                        "conceptId": "mesh-example",
                        "relation": "classifiedAs",
                        "sourceId": "evidence",
                    }
                ]
            },
        }
        manifest = folder / "_entity.json"
        manifest.write_text(json.dumps(value))
        with Reader(self.root) as reader:
            reader.prove()
        obj(obj(value["localizedContent"])["name"])["pt-BR"] = "Condição sintética de autoria"
        value["editorial"] = {
            "documents": {"pt-BR": {"id": "page", "path": "_content/pt-BR.md", "status": "draft"}}
        }
        (folder / "_content").mkdir()
        (folder / "_content/pt-BR.md").write_text(
            "## [Descrição](#description)\n\nTexto sintético.\n\n"
            "## [Referências](#references)\n\n[Fonte](source:evidence)\n"
        )
        manifest.write_text(json.dumps(value))
        before = snapshot(self.root)
        folder.rename(folder.with_name("moved"))
        self.assertEqual(before.content, snapshot(self.root).content)
        manifest = folder.with_name("moved") / "_entity.json"
        obj(value["data"])["unknown"] = True
        manifest.write_text(json.dumps(value))
        with self.assertRaises(InputError) as caught:
            with Reader(self.root) as reader:
                reader.prove()
        self.assertEqual(caught.exception.diagnostic.code, "schema.additional_properties")
        del obj(value["data"])["unknown"]
        manifest.write_text(json.dumps(value))
        with Reader(self.root) as reader:
            reader.prove()


class LifeEntryReadingTests(unittest.TestCase):
    def test_scientific_and_breed_classifications_and_editorial_parent_are_joinable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            shutil.copytree(REPO / "authoring/examples/life", base, dirs_exist_ok=True)
            editorial = base / "knowledge/biomedical/life/editorial"
            entry = editorial / "example-animal/_entity.json"
            value = obj(json.loads(entry.read_text()))
            obj(value["data"])["classification"] = {"id": "example-taxon", "profile": "life.taxon"}
            entry.write_text(json.dumps(value))
            breed = obj(json.loads((editorial / "example/species/breed/_entity.json").read_text()))
            variant = editorial / "independent-folder/variant/_entity.json"
            variant.parent.mkdir(parents=True)
            breed["id"] = "reading-variant"
            obj(breed["data"])["parentEntryId"] = "example-breed"
            variant.write_text(json.dumps(breed))
            with Reader(base / "knowledge") as reader:
                proof = reader.prove()
                self.assertEqual(proof.profiles["life.entry"], 3)
                self.assertGreater(proof.witnesses["breedClassificationTaxonAncestor"], 0)
                assert reader.connection is not None
                references = reader.connection.execute(
                    "SELECT owner, pointer, target FROM references_found "
                    "WHERE pointer IN ('$.data.classification.id', '$.data.parentEntryId')"
                ).fetchall()
                self.assertEqual(
                    set(references),
                    {
                        ("animal-example", "$.data.classification.id", "example-taxon"),
                        ("example-breed", "$.data.classification.id", "example-species-breeds"),
                        ("reading-variant", "$.data.classification.id", "example-species-breeds"),
                        ("reading-variant", "$.data.parentEntryId", "example-breed"),
                    },
                )
