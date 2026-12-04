from __future__ import annotations

import json
import shutil
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.model import Facts, Reference
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import INSPECTORS, validate

REPO = Path(__file__).resolve().parents[1]
BASE = "knowledge/biomedical/substance/editorial/"
CAS = "https://www.cas.org/cas-data/cas-registry"
CHEBI = "https://www.ebi.ac.uk/chebi"
ATCVET = "https://atcddd.fhi.no/atcvet"


def inspect_product(value: dict[str, JSONValue]) -> Facts:
    data = value["data"]
    assert isinstance(data, dict) and isinstance(data["substanceId"], str)
    return Facts((Reference("/data/substanceId", data["substanceId"], "substance.definition"),))


class SubstanceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(REPO / "tests/fixtures/substances", self.root, dirs_exist_ok=True)
        self.catalog = Catalog(
            SchemaStore(fixture_root=REPO), REPO / "tests/contracts/profiles.json"
        )
        self.rules = {**INSPECTORS, "test.substance-product": inspect_product}

    def value(self, name: str) -> dict[str, JSONValue]:
        value = read_json(self.root, BASE + name + "/_entity.json")
        assert isinstance(value, dict)
        return value

    def update(self, name: str, value: JSONValue) -> None:
        (self.root / BASE / name / "_entity.json").write_text(json.dumps(value, ensure_ascii=False))

    def change(self, name: str, field: str, value: JSONValue) -> None:
        entity = self.value(name)
        data = entity["data"]
        assert isinstance(data, dict)
        data[field] = value
        self.update(name, entity)

    def ids(self) -> tuple[str, ...]:
        result: list[str] = []
        for path in self.root.rglob("_entity.json"):
            value = read_json(self.root, str(path.relative_to(self.root)))
            assert isinstance(value, dict) and isinstance(value["id"], str)
            result.append(value["id"])
        return tuple(result)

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

    def set_identifier(self, name: str, system: str, code: str, **extra: str) -> None:
        entity = self.value(name)
        entity["identifiers"] = [{"system": system, "value": code, "sourceId": "coding", **extra}]
        self.update(name, entity)

    def test_fixtures_satisfy_schemas_before_semantic_rules(self) -> None:
        for name in ("base", "salt", "hydrate", "biological", "mixture"):
            self.assertEqual(
                self.catalog.store.errors(
                    "contracts/knowledge/profiles/substance.schema.json", self.value(name), name
                ),
                [],
            )

    def test_chemical_salt_biological_mixture_and_closed_publication(self) -> None:
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(report.entities, 10)
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=self.ids(),
            locale="pt-BR",
            inspectors=self.rules,
        )
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(report.selected, 10)

    def test_biological_substance_requires_no_chemical_identifier(self) -> None:
        self.assertNotIn("identifiers", self.value("biological"))
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_two_products_share_identity_without_copying_definition(self) -> None:
        for product in ("a", "b"):
            path = f"knowledge/catalog/products/{product}/_entity.json"
            value = read_json(self.root, path)
            assert isinstance(value, dict)
            self.assertEqual(value["data"], {"substanceId": "substance-base"})
        base = self.value("base")
        localized = base["localizedContent"]
        assert isinstance(localized, dict)
        localized["name"] = {"pt-BR": "Nome revisado", "en-US": "Revised name"}
        self.update("base", base)
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(self.value("base")["id"], "substance-base")

    def test_salt_is_distinct_even_with_equal_display_name(self) -> None:
        salt = self.value("salt")
        salt["localizedContent"] = self.value("base")["localizedContent"]
        self.update("salt", salt)
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertNotEqual(salt["id"], self.value("base")["id"])

    def test_definition_source_is_required_only_for_publication(self) -> None:
        value = self.value("base")
        data = value["data"]
        assert isinstance(data, dict)
        del data["definitionSourceId"]
        self.update("base", value)
        self.assertTrue(
            validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
        )
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=self.ids(),
            locale="pt-BR",
            inspectors=self.rules,
        )
        self.assertTrue(
            any(error.code == "substance.publication_source" for error in report.diagnostics),
            report.to_dict(),
        )

    def test_nomenclature_preserves_language_standard_status_and_dcb_zeros(self) -> None:
        data = self.value("base")["data"]
        assert isinstance(data, dict) and isinstance(data["names"], list)
        self.assertEqual(
            data["names"][1],
            {
                "system": "INN",
                "text": "example-alpha",
                "language": "en",
                "status": "recommended",
                "sourceId": "nomenclature",
            },
        )
        dcb = data["names"][2]
        assert isinstance(dcb, dict)
        self.assertEqual(dcb["code"], "00123")
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_inn_status_dcb_language_and_code_are_not_free_aliases(self) -> None:
        cases: tuple[JSONValue, ...] = (
            {"system": "INN", "text": "example", "language": "en", "sourceId": "nomenclature"},
            {"system": "DCB", "text": "exemplo", "language": "en", "sourceId": "nomenclature"},
            {
                "system": "DCB",
                "text": "exemplo",
                "language": "pt-BR",
                "code": "123",
                "sourceId": "nomenclature",
            },
            {
                "system": "INNM",
                "text": "example",
                "language": "en",
                "status": "recommended",
                "sourceId": "nomenclature",
            },
        )
        for name in cases:
            with self.subTest(name=name):
                self.change("base", "names", [name])
                report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
                self.assertTrue(any(e.code.startswith("schema.") for e in report.diagnostics))

    def test_local_sources_resolve_in_all_domain_fields(self) -> None:
        cases: tuple[tuple[str, JSONValue], ...] = (
            ("definitionSourceId", "missing"),
            (
                "names",
                [{"system": "IUPAC", "text": "example", "language": "en", "sourceId": "missing"}],
            ),
            (
                "classifications",
                [{"system": ATCVET, "code": "QA", "version": "2026", "sourceId": "missing"}],
            ),
            (
                "relationships",
                [{"type": "saltOf", "substanceId": "substance-salt", "sourceId": "missing"}],
            ),
            (
                "externalMatches",
                [
                    {
                        "relation": "close",
                        "identifier": {
                            "system": CHEBI,
                            "value": "CHEBI:999999994",
                            "sourceId": "missing",
                        },
                    }
                ],
            ),
        )
        original = self.value("base")
        for field, value in cases:
            with self.subTest(field=field):
                self.update("base", original)
                self.change("base", field, value)
                self.check_error("reference.source")

    def test_identifier_source_must_exist(self) -> None:
        self.set_identifier("base", CAS, "12345-67-4", sourceId="missing")
        self.check_error("reference.source", "/identifiers/0/sourceId")

    def test_cas_checksum_uses_published_example(self) -> None:
        self.set_identifier("base", CAS, "107-07-3")
        self.assertTrue(
            validate(self.root / "knowledge", self.catalog, inspectors=self.rules).valid
        )
        self.set_identifier("base", CAS, "107-07-4")
        self.check_error("substance.cas_checksum", "/identifiers/0/value")

    def test_external_identifiers_reject_malformed_values(self) -> None:
        cases = (
            (CAS, "107073"),
            (CAS, "01-00-0"),
            (CHEBI, "chebi:123"),
            (CHEBI, "CHEBI:0"),
            (CHEBI, "CHEBI:00123"),
        )
        for system, code in cases:
            with self.subTest(code=code):
                self.set_identifier("base", system, code)
                self.check_error("schema.pattern", "/identifiers/0/value")

    def test_atcvet_and_denomination_namespaces_are_not_identifiers(self) -> None:
        for system in (
            ATCVET,
            "https://www.gov.br/anvisa/pt-br/assuntos/farmacopeia/dcb",
            "https://www.who.int/teams/health-product-and-policy-standards/inn",
        ):
            with self.subTest(system=system):
                self.set_identifier("base", system, "QA02AA01")
                self.check_error("schema.not", "/identifiers/0/system")

    def test_custom_identifier_namespace_is_preserved(self) -> None:
        self.set_identifier("base", "https://example.org/registry", "0001")
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_duplicate_internal_identity(self) -> None:
        value = self.value("salt")
        value["id"] = "substance-base"
        self.update("salt", value)
        self.check_error("id.duplicate", "/id")

    def test_duplicate_external_identity_across_editions(self) -> None:
        for system, code in ((CAS, "12345-67-4"), (CHEBI, "CHEBI:999999990")):
            with self.subTest(system=system):
                self.set_identifier("salt", system, code, version="different-edition")
                self.check_error("substance.identifier_collision")

    def test_exact_and_approximate_matches_are_explicit(self) -> None:
        self.change(
            "salt",
            "externalMatches",
            [
                {
                    "relation": "close",
                    "identifier": {
                        "system": CHEBI,
                        "value": "CHEBI:999999993",
                        "sourceId": "coding",
                    },
                }
            ],
        )
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.change(
            "salt",
            "externalMatches",
            [{"identifier": {"system": CHEBI, "value": "CHEBI:999999993", "sourceId": "coding"}}],
        )
        self.check_error("schema.required", "/data/externalMatches/0")

    def test_external_match_rejects_duplicate_target_and_bad_cas(self) -> None:
        identifier: dict[str, JSONValue] = {
            "system": CHEBI,
            "value": "CHEBI:999999993",
            "sourceId": "coding",
        }
        self.change(
            "base",
            "externalMatches",
            [
                {"relation": "exact", "identifier": identifier},
                {"relation": "close", "identifier": identifier},
            ],
        )
        self.check_error("substance.match_duplicate")
        self.change(
            "base",
            "externalMatches",
            [
                {
                    "relation": "exact",
                    "identifier": {"system": CAS, "value": "107-07-4", "sourceId": "coding"},
                }
            ],
        )
        self.check_error("substance.cas_checksum", "/data/externalMatches/0/identifier/value")

    def test_same_external_classification_does_not_merge_substances(self) -> None:
        data = self.value("base")["data"]
        assert isinstance(data, dict)
        self.change("salt", "classifications", data["classifications"])
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_atcvet_supports_five_levels_with_edition_context(self) -> None:
        self.change(
            "base",
            "classifications",
            [
                {"system": ATCVET, "code": code, "version": "2026", "sourceId": "coding"}
                for code in ("QA", "QA02", "QA02A", "QA02AA", "QA02AA01")
            ],
        )
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_classification_requires_context_and_valid_code(self) -> None:
        for code in ("A02AA01", "QA0", "QA02AAA", "qa02aa01"):
            with self.subTest(code=code):
                self.change(
                    "base",
                    "classifications",
                    [{"system": ATCVET, "code": code, "version": "2026", "sourceId": "coding"}],
                )
                self.check_error("schema.one_of", "/data/classifications/0")
        self.change(
            "base", "classifications", [{"system": ATCVET, "code": "QA", "sourceId": "coding"}]
        )
        self.check_error("schema.one_of", "/data/classifications/0")

    def test_classification_requires_an_explicit_relation(self) -> None:
        self.change("base", "classifications", [{"conceptId": "chebi-class", "sourceId": "coding"}])
        self.check_error("schema.one_of", "/data/classifications/0")

    def test_duplicate_name_and_classification_are_rejected(self) -> None:
        self.change(
            "base",
            "names",
            [
                {
                    "system": "INN",
                    "text": "example-alpha",
                    "language": "en",
                    "status": "proposed",
                    "sourceId": "definition",
                },
                {
                    "system": "INN",
                    "text": "example-alpha",
                    "language": "en",
                    "status": "recommended",
                    "sourceId": "nomenclature",
                },
            ],
        )
        self.check_error("substance.name_duplicate")
        self.change(
            "base",
            "classifications",
            [
                {"system": ATCVET, "code": "QA", "version": "2026", "sourceId": "coding"},
                {"system": ATCVET, "code": "QA", "version": "2026", "sourceId": "definition"},
            ],
        )
        self.check_error("substance.classification_duplicate")

    def test_relation_targets_must_exist_and_be_substances(self) -> None:
        self.change(
            "salt",
            "relationships",
            [{"type": "saltOf", "substanceId": "missing", "sourceId": "definition"}],
        )
        self.check_error("reference.missing", "/data/relationships/0/substanceId")
        self.change(
            "salt",
            "relationships",
            [
                {
                    "type": "saltOf",
                    "substanceId": "mesh-class",
                    "sourceId": "definition",
                }
            ],
        )
        self.check_error("reference.profile", "/data/relationships/0/substanceId")

    def test_relation_type_is_closed_and_chemical_nature_checked(self) -> None:
        self.change(
            "salt",
            "relationships",
            [{"type": "equivalent", "substanceId": "substance-base", "sourceId": "definition"}],
        )
        self.check_error("schema.enum", "/data/relationships/0/type")
        self.change(
            "salt",
            "relationships",
            [{"type": "saltOf", "substanceId": "substance-biological", "sourceId": "definition"}],
        )
        self.check_error("substance.relationship_nature")

    def test_components_require_declared_mixture(self) -> None:
        self.change("mixture", "compositionKind", "single")
        self.check_error("substance.mixture")

    def test_self_and_branched_cycles_are_rejected(self) -> None:
        self.change(
            "salt",
            "relationships",
            [{"type": "saltOf", "substanceId": "substance-salt", "sourceId": "definition"}],
        )
        self.check_error("substance.self_reference")
        self.check_error("substance.cycle")
        self.change(
            "salt",
            "relationships",
            [{"type": "saltOf", "substanceId": "substance-base", "sourceId": "definition"}],
        )
        self.change(
            "base",
            "relationships",
            [{"type": "hydrateOf", "substanceId": "substance-salt", "sourceId": "definition"}],
        )
        self.check_error("substance.cycle")

    def test_duplicate_relationship_target_is_rejected(self) -> None:
        self.change(
            "salt",
            "relationships",
            [
                {"type": "saltOf", "substanceId": "substance-base", "sourceId": "definition"},
                {"type": "saltOf", "substanceId": "substance-base", "sourceId": "coding"},
            ],
        )
        self.check_error("substance.relationship_duplicate")

    def test_product_role_quantity_concentration_and_dose_are_outside_substance(self) -> None:
        original = self.value("base")
        for field in ("role", "quantity", "concentration", "dose"):
            with self.subTest(field=field):
                self.update("base", original)
                self.change("base", field, "out-of-context")
                self.check_error("schema.additional_properties", "/data")

    def test_classification_resolves_local_concepts(self) -> None:
        self.change(
            "base",
            "classifications",
            [{"conceptId": "missing", "relation": "isA", "sourceId": "coding"}],
        )
        self.check_error("reference.missing", "/data/classifications/0/conceptId")

    def test_path_moves_preserve_identity_and_relationships(self) -> None:
        before = self.value("base")
        destination = self.root / BASE / "organizational/renamed"
        destination.parent.mkdir()
        shutil.move(self.root / BASE / "base", destination)
        report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(self.value("organizational/renamed"), before)
        shutil.move(destination, self.root / "knowledge/outside")
        self.check_error("substance.path_root")

    def test_publication_requires_dependencies_and_translation(self) -> None:
        report = validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=("substance-salt",),
            locale="fr-FR",
            inspectors=self.rules,
        )
        for code in ("publication.dependency", "publication.translation"):
            self.assertTrue(any(e.code == code for e in report.diagnostics), report.to_dict())

    def test_validation_does_not_access_external_services(self) -> None:
        with patch.object(
            socket.socket, "connect", side_effect=AssertionError("network forbidden")
        ):
            report = validate(self.root / "knowledge", self.catalog, inspectors=self.rules)
        self.assertTrue(report.valid, report.to_dict())

    def test_minimal_and_enriched_authoring_models_use_production_profiles(self) -> None:
        for name in ("minimal", "enriched"):
            with self.subTest(name=name):
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "vet_knowledge",
                        "validate",
                        "--root",
                        str(REPO / "authoring/examples/substances" / name / "knowledge"),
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

    def test_long_relation_graph_is_iterative(self) -> None:
        from vet_knowledge.substances import SubstanceIndex

        index = SubstanceIndex()
        for position in range(1100):
            value: dict[str, JSONValue] = {
                "id": f"node-{position}",
                "profile": "substance.definition",
                "data": {
                    "nature": "chemical",
                    "relationships": [
                        {
                            "type": "saltOf",
                            "substanceId": f"node-{position + 1}",
                            "sourceId": "source",
                        }
                    ]
                    if position < 1099
                    else [],
                },
            }
            index.collect(value, BASE + f"node-{position}/_entity.json")
        index.collect(
            {
                "id": "node-0",
                "profile": "substance.definition",
                "data": {
                    "nature": "chemical",
                    "relationships": [
                        {"type": "saltOf", "substanceId": "node-1", "sourceId": "source"},
                        {"type": "hydrateOf", "substanceId": "node-500", "sourceId": "source"},
                    ],
                },
            },
            BASE + "node-0/_entity.json",
        )
        self.assertEqual(index.errors(mode="authoring", selected=set()), [])
        index.collect(
            {
                "id": "node-1099",
                "profile": "substance.definition",
                "data": {
                    "nature": "chemical",
                    "relationships": [
                        {"type": "saltOf", "substanceId": "node-0", "sourceId": "source"},
                    ],
                },
            },
            BASE + "node-1099/_entity.json",
        )
        self.assertTrue(
            any(
                error.code == "substance.cycle"
                for error in index.errors(mode="authoring", selected=set())
            )
        )

    def test_salt_and_hydrate_origins_must_be_chemical(self) -> None:
        for kind in ("saltOf", "hydrateOf"):
            with self.subTest(kind=kind):
                self.change(
                    "biological",
                    "relationships",
                    [{"type": kind, "substanceId": "substance-base", "sourceId": "definition"}],
                )
                self.check_error("substance.relationship_nature", "/data/relationships/0/type")


if __name__ == "__main__":
    unittest.main()
