from __future__ import annotations

import io
import json
import shutil
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.corpus import audit_preservation, digest, main, manifest_paths
from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.schemas import LOCALES, Catalog, SchemaStore
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


class CorporaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = Catalog(SchemaStore(fixture_root=REPO))

    def test_both_corpora_follow_the_same_authoring_contract(self) -> None:
        for name in ("knowledge", "knowledge-test"):
            with self.subTest(root=name):
                report = validate(REPO / name, self.catalog)
                self.assertTrue(report.valid, report.to_dict())
                self.assertGreater(report.entities, 0)
        profiles = {
            str(obj(read_json(REPO, path))["profile"])
            for path in manifest_paths(REPO / "knowledge-test").values()
        }
        self.assertEqual(profiles, self.catalog.bindings.keys())

    def test_complete_test_corpus_is_publishable_in_every_locale(self) -> None:
        root = REPO / "knowledge-test"
        ids = tuple(manifest_paths(root))
        self.assertTrue(ids)
        for locale in LOCALES:
            with self.subTest(locale=locale):
                report = validate(root, self.catalog, mode="publication", ids=ids, locale=locale)
                self.assertTrue(report.valid, report.to_dict())
                self.assertEqual(report.selected, len(ids))

    def test_test_corpus_taxonomic_roots_are_biological_domains(self) -> None:
        roots = []
        for path in manifest_paths(REPO / "knowledge-test").values():
            value = obj(read_json(REPO, path))
            data = obj(value["data"])
            if (
                value["profile"] == "life.taxon"
                and data.get("taxonomicStatus") == "accepted"
                and "parentNameUsageID" not in data
            ):
                roots.append(value["id"])
                self.assertEqual(data.get("taxonRank"), "domain", path)
        self.assertTrue(roots)

    def test_breed_classifications_are_terminal_and_objects_reference_them(self) -> None:
        for name in ("knowledge", "knowledge-test"):
            root = REPO / name
            paths = manifest_paths(root)
            values = {
                identifier: obj(read_json(root.parent, path)) for identifier, path in paths.items()
            }
            classifications = {
                identifier: value
                for identifier, value in values.items()
                if value["profile"] == "life.breed-classification"
            }
            self.assertTrue(classifications)
            for identifier, value in classifications.items():
                folder = Path(paths[identifier]).parent
                taxon_id = str(obj(value["data"])["taxonId"])
                self.assertEqual(folder, Path(paths[taxon_id]).parent / "breeds")
                self.assertEqual(values[taxon_id]["profile"], "life.taxon")
                children = {
                    child.name for child in (root.parent / folder).iterdir() if child.is_dir()
                }
                self.assertIn("_content", children)
                self.assertLessEqual(children, {"_content", "_media"})
            for identifier, value in values.items():
                if value["profile"] != "life.entry":
                    continue
                data = obj(value["data"])
                target = obj(data["classification"])
                if target["profile"] == "life.breed-classification":
                    self.assertIn(target["id"], classifications)
                else:
                    self.assertEqual(target["profile"], "life.taxon")
                    self.assertEqual(values[str(target["id"])]["profile"], "life.taxon")
                self.assertNotIn("taxonId", data)
                self.assertIn("editorial", Path(paths[identifier]).parts)

    def test_domestic_dog_alternative_name_is_an_alias_of_the_same_taxon(self) -> None:
        for name in ("knowledge", "knowledge-test"):
            root = REPO / name
            paths = manifest_paths(root)
            value = obj(read_json(root.parent, paths["872001ce-fd37-4d7f-ad1f-3f588d9639fb"]))
            aliases = obj(obj(value["localizedContent"])["aliases"])
            for locale in LOCALES:
                names = aliases[locale]
                assert isinstance(names, list)
                self.assertIn("Canis familiaris", names)
            for path in paths.values():
                entity = obj(read_json(root.parent, path))
                if entity["profile"] == "life.taxon":
                    self.assertNotEqual(
                        obj(entity["data"]).get("scientificName"), "Canis familiaris"
                    )
                self.assertNotIn("canis-familiaris", Path(path).parts)

    def test_test_products_distinguish_patient_taxa_from_therapeutic_targets(self) -> None:
        for path in manifest_paths(REPO / "knowledge-test").values():
            value = obj(read_json(REPO, path))
            if value["profile"] != "catalog.product":
                continue
            data = obj(value["data"])
            population = data.get("applicableTaxa", [])
            targets = data.get("targets", [])
            assert isinstance(population, list) and isinstance(targets, list)
            patient_ids = {obj(item)["taxonId"] for item in population}
            for item in targets:
                target = obj(obj(item)["target"])
                if target.get("profile") == "life.taxon":
                    self.assertNotIn(target["id"], patient_ids, path)

    def test_test_protocol_products_match_the_protocol_domain(self) -> None:
        root = REPO / "knowledge-test"
        paths = manifest_paths(root)
        for path in paths.values():
            value = obj(read_json(root.parent, path))
            if value["profile"] != "clinical.protocol":
                continue
            data = obj(value["data"])
            family = {
                "vaccine": "medication.biologicalAndImmunological.vaccine",
                "antiparasitic": "medication.antiparasitic",
            }[str(data["kind"])]
            options = data.get("productOptions", [])
            assert isinstance(options, list)
            for option in options:
                product = obj(read_json(root.parent, paths[str(obj(option)["productId"])]))
                categories = obj(obj(product["data"])["categories"])["conceptIds"]
                assert isinstance(categories, list)
                self.assertTrue(
                    any(
                        str(category) == family or str(category).startswith(family + ".")
                        for category in categories
                    ),
                    path,
                )

    def test_publication_gate_includes_new_test_entities_without_an_id_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "knowledge-taxonomies").mkdir()
            for name in ("knowledge", "knowledge-test"):
                shutil.copytree(
                    REPO / "knowledge-test/geo/places/editorial/br",
                    root / name / "geo/places/editorial/br",
                )
            (root / "authoring").mkdir()
            shutil.copyfile(
                REPO / "authoring/field-labels.json", root / "authoring/field-labels.json"
            )
            selection = root / "tests/corpus/publication.json"
            selection.parent.mkdir(parents=True)
            selection.write_text(json.dumps({"knowledge": ["br"], "knowledge-test": "all"}))
            for expected in (1, 2):
                if expected == 2:
                    shutil.copytree(
                        REPO / "knowledge-test/geo/places/editorial/us",
                        root / "knowledge-test/geo/places/editorial/us",
                    )
                output = io.StringIO()
                with (
                    patch("tools.corpus.REPO", root),
                    patch("tools.corpus.SchemaStore", return_value=self.catalog.store),
                    patch("sys.argv", ["corpus", "publication"]),
                    redirect_stdout(output),
                ):
                    self.assertEqual(main(), 0)
                result = json.loads(output.getvalue())
                reports = [
                    report
                    for report in result["reports"]
                    if report["root"] == "knowledge-test" and report["mode"] == "publication"
                ]
                self.assertEqual(len(reports), len(LOCALES))
                self.assertTrue(all(report["selected"] == expected for report in reports))
            self.assertEqual(json.loads(selection.read_text())["knowledge-test"], "all")

    def test_review_accepts_current_facts_and_detects_interval_loss(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "knowledge-taxonomies").mkdir()
            target = root / "knowledge/clinical/protocol/editorial/example/_entity.json"
            target.parent.mkdir(parents=True)
            (root / "knowledge-test").mkdir()
            value: dict[str, JSONValue] = {
                "id": "example",
                "profile": "clinical.protocol",
                "schemaVersion": 1,
                "localizedContent": {"name": {"pt-BR": "Molde de teste"}},
                "data": {
                    "steps": [
                        {
                            "id": "start",
                            "localizedContent": {"name": {"pt-BR": "Etapa"}},
                            "intervalToNext": {"basis": "calendar", "value": 21, "unit": "day"},
                        }
                    ]
                },
            }
            target.write_text(json.dumps(value))
            review = root / "docs/plans/knowledge-reform/preservation-review.json"
            review.parent.mkdir(parents=True)
            review.write_text(
                json.dumps(
                    {
                        "schemaVersion": 1,
                        "baselineCommit": "0" * 40,
                        "entities": [
                            {
                                "root": "knowledge",
                                "id": "example",
                                "profile": "clinical.protocol",
                                "nameDigest": digest({"pt-BR": "Molde de teste"}),
                                "facts": [
                                    {"pointer": "/data/steps/0/intervalToNext/value", "value": 21}
                                ],
                            }
                        ],
                        "documents": [],
                        "retired": [],
                    }
                )
            )
            self.assertEqual(audit_preservation(root, self.catalog.store), [])
            steps = obj(value["data"])["steps"]
            assert isinstance(steps, list)
            obj(obj(steps[0])["intervalToNext"])["value"] = 22
            target.write_text(json.dumps(value))
            self.assertEqual(
                {d.code for d in audit_preservation(root, self.catalog.store)}, {"corpus.fact"}
            )

    def test_roots_do_not_resolve_references_from_each_other(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "knowledge-taxonomies").mkdir()
            official = root / "knowledge"
            testing = root / "knowledge-test"
            product = official / "catalog/products/editorial/example/_entity.json"
            product.parent.mkdir(parents=True)
            value: dict[str, JSONValue] = {
                "id": "example",
                "profile": "catalog.product",
                "schemaVersion": 1,
                "data": {
                    "kind": "general",
                    "marketAreas": [{"placeId": "br", "sourceId": "editorial"}],
                },
                "sources": [{"id": "editorial", "title": "Cadastro de teste"}],
                "localizedContent": {"name": {"pt-BR": "Produto"}},
            }
            product.write_text(json.dumps(value))
            shutil.copytree(
                REPO / "knowledge-test/geo/places/editorial/br", testing / "geo/places/editorial/br"
            )
            report = validate(official, self.catalog)
            self.assertIn("reference.missing", {d.code for d in report.diagnostics})

    def test_incomplete_content_fails_publication_in_either_root(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            target = (
                base
                / "knowledge-taxonomies/biomedical/life/taxonomies/biological/example/_entity.json"
            )
            target.parent.mkdir(parents=True)
            value: dict[str, JSONValue] = {
                "id": "example",
                "profile": "life.taxon",
                "schemaVersion": 1,
                "data": {},
                "localizedContent": {"name": {"pt-BR": "Em elaboração"}},
            }
            target.write_text(json.dumps(value))
            for name in ("knowledge", "knowledge-test"):
                root = base / name
                root.mkdir()
                self.assertTrue(validate(root, self.catalog).valid)
                report = validate(
                    root, self.catalog, mode="publication", ids=("example",), locale="pt-BR"
                )
                self.assertFalse(report.valid)
                self.assertEqual(report.selected, 1)
                self.assertIn("life.publication_required", {d.code for d in report.diagnostics})
