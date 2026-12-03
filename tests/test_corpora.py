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
from tools.io import JSONValue, read_json
from tools.schemas import LOCALES, Catalog, SchemaStore
from tools.validation import validate

REPO = Path(__file__).resolve().parents[1]


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


class CorporaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = Catalog(SchemaStore(REPO, include_tests=True))

    def test_both_corpora_follow_the_same_authoring_contract(self) -> None:
        for name in ("knowledge", "knowledge-test"):
            with self.subTest(root=name):
                report = validate(REPO / name, self.catalog)
                self.assertTrue(report.valid, report.to_dict())
                self.assertGreater(report.entities, 0)
        profiles = {
            str(obj(read_json(REPO / "knowledge-test", path))["profile"])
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
            value = obj(read_json(REPO / "knowledge-test", path))
            data = obj(value["data"])
            if (
                value["profile"] == "life.taxon"
                and data.get("taxonomicStatus") == "accepted"
                and "parentNameUsageID" not in data
            ):
                roots.append(value["id"])
                self.assertEqual(data.get("taxonRank"), "domain", path)
        self.assertTrue(roots)

    def test_test_products_distinguish_patient_taxa_from_therapeutic_targets(self) -> None:
        for path in manifest_paths(REPO / "knowledge-test").values():
            value = obj(read_json(REPO / "knowledge-test", path))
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
            value = obj(read_json(root, path))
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
                product = obj(read_json(root, paths[str(obj(option)["productId"])]))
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
            for name in ("knowledge", "knowledge-test"):
                root = Path(temporary) / name
                target = root / "biomedical/life/taxonomies/biological/example/_entity.json"
                target.parent.mkdir(parents=True)
                value: dict[str, JSONValue] = {
                    "id": "example",
                    "profile": "life.taxon",
                    "schemaVersion": 1,
                    "data": {},
                    "localizedContent": {"name": {"pt-BR": "Em elaboração"}},
                }
                target.write_text(json.dumps(value))
                self.assertTrue(validate(root, self.catalog).valid)
                report = validate(
                    root, self.catalog, mode="publication", ids=("example",), locale="pt-BR"
                )
                self.assertFalse(report.valid)
                self.assertEqual(report.selected, 1)
                self.assertIn("life.publication_required", {d.code for d in report.diagnostics})
