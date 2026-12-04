from __future__ import annotations

import json
import shutil
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.model import Report
from vet_knowledge.schemas import LOCALES, Catalog, SchemaStore
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]
ROOT = "knowledge-taxonomies/catalog/products/taxonomies/regulatory"
PRODUCT = "knowledge/catalog/products/editorial/combo"
PROFILE = "catalog.regulatory-concept"


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def array(value: JSONValue) -> list[JSONValue]:
    assert isinstance(value, list)
    return value


class ProductRegulatoryTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        shutil.copytree(REPO / "tests/fixtures/catalog", self.root, dirs_exist_ok=True)
        shutil.copytree(
            REPO / "tests/fixtures/protocols/knowledge/biomedical/conditions/editorial/example",
            self.root / "knowledge/biomedical/conditions/editorial/example",
            dirs_exist_ok=True,
        )
        self.catalog = Catalog(SchemaStore())
        registry = obj(read_json(self.root, "knowledge-taxonomies/_standards/sections.json"))
        array(registry["profiles"]).append(
            {
                "profile": PROFILE,
                "allowedSections": ["description", "references"],
                "requiredSections": ["description", "references"],
            }
        )
        (self.root / "knowledge-taxonomies/_standards/sections.json").write_text(
            json.dumps(registry)
        )
        for code in ("rx", "otc"):
            self.save(
                ROOT + "/supply/" + code,
                {
                    "id": code,
                    "profile": PROFILE,
                    "schemaVersion": 1,
                    "localizedContent": {"name": {locale: code for locale in LOCALES}},
                    "sources": [{"id": "definition", "title": "Fonte sintética da definição"}],
                    "data": {
                        "system": "urn:example:supply",
                        "code": code,
                        "codeOrigin": "local",
                        "version": "2026",
                        "kind": "supplyStatus",
                        "assignmentMode": "direct",
                        "authorityId": "org-authority-br",
                        "jurisdictionIds": ["br"],
                        "sourceId": "definition",
                    },
                    "editorial": {
                        "documents": {
                            locale: {
                                "id": "doc-" + locale,
                                "path": "_content/" + locale + ".md",
                                "status": "reviewed",
                                "sectionSources": {"description": ["definition"]},
                            }
                            for locale in LOCALES
                        }
                    },
                },
            )
            for locale in LOCALES:
                path = self.root / ROOT / "supply" / code / "_content" / (locale + ".md")
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(
                    "## [Sobre](#description)\n\nConceito regulatório de teste.\n\n"
                    "## [Referências](#references)\n\n[Fonte](source:definition)\n"
                )
        self.assign([self.claim()])

    def read(self, path: str) -> dict[str, JSONValue]:
        return obj(read_json(self.root, path + "/_entity.json"))

    def save(self, path: str, value: JSONValue) -> None:
        target = self.root / path / "_entity.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")

    def concept(self, code: str = "rx") -> dict[str, JSONValue]:
        return self.read(ROOT + "/supply/" + code)

    def update_concept(self, field: str, value: JSONValue, code: str = "rx") -> None:
        entity = self.concept(code)
        obj(entity["data"])[field] = value
        self.save(ROOT + "/supply/" + code, entity)

    def claim(
        self, concept: str = "rx", presentations: list[str] | None = None
    ) -> dict[str, JSONValue]:
        return {
            "conceptId": concept,
            "jurisdictionId": "br",
            "authorityId": "org-authority-br",
            "asOf": "2026-12-03",
            "sourceId": "evidence",
            "scope": {"level": "product"}
            if presentations is None
            else {"level": "presentations", "presentationIds": list(presentations)},
        }

    def assign(self, claims: list[JSONValue]) -> None:
        value = self.read(PRODUCT)
        obj(value["data"])["regulatory"] = claims
        self.save(PRODUCT, value)

    def report(self, publish: bool = False, exclude: str | None = None) -> Report:
        ids = tuple(
            str(obj(read_json(self.root, p.relative_to(self.root).as_posix()))["id"])
            for p in self.root.rglob("_entity.json")
        )
        return validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication" if publish else "authoring",
            ids=tuple(i for i in ids if i != exclude) if publish else (),
            locale="pt-BR" if publish else None,
        )

    def valid(self, publish: bool = False) -> None:
        report = self.report(publish)
        self.assertTrue(report.valid, report.to_dict())

    def invalid(self, code: str, publish: bool = False) -> None:
        report = self.report(publish)
        self.assertIn(code, [d.code for d in report.diagnostics], report.to_dict())

    def test_contracts_are_closed_and_all_fixture_entities_match(self) -> None:
        for path in self.root.rglob("_entity.json"):
            value = obj(read_json(self.root, path.relative_to(self.root).as_posix()))
            binding = self.catalog.bindings[str(value["profile"])]
            self.assertEqual(self.catalog.store.errors(binding.schema, value, str(path)), [])

    def test_complete_authoring_and_publication_work_offline(self) -> None:
        with patch.object(socket, "socket", side_effect=AssertionError("network")):
            self.valid()
            self.valid(True)

    def test_missing_regulatory_information_remains_valid(self) -> None:
        product = self.read(PRODUCT)
        obj(product["data"]).pop("regulatory")
        self.save(PRODUCT, product)
        self.valid(True)

    def test_concept_without_translation_or_document_is_valid_authoring(self) -> None:
        concept = self.concept()
        concept.pop("editorial")
        concept["localizedContent"] = {"name": {}}
        shutil.rmtree(self.root / ROOT / "supply/rx/_content")
        self.save(ROOT + "/supply/rx", concept)
        self.valid()
        self.invalid("regulatory.publication_editorial", True)

    def test_local_sources_are_required_for_concept_and_assignment(self) -> None:
        self.update_concept("sourceId", "missing")
        self.invalid("reference.source")
        self.update_concept("sourceId", "definition")
        claim = self.claim()
        claim["sourceId"] = "definition"
        self.assign([claim])
        self.invalid("reference.source")

    def test_reference_profiles_and_missing_targets_are_checked(self) -> None:
        for field, target, code in (
            ("conceptId", "missing", "reference.missing"),
            ("conceptId", "br", "reference.profile"),
            ("jurisdictionId", "rx", "reference.profile"),
            ("authorityId", "rx", "reference.profile"),
        ):
            with self.subTest(field=field):
                claim = self.claim()
                claim[field] = target
                self.assign([claim])
                self.invalid(code)

    def test_jurisdiction_must_be_covered_by_the_concept(self) -> None:
        claim = self.claim()
        claim["jurisdictionId"] = "us"
        self.assign([claim])
        self.invalid("regulatory.jurisdiction")

    def test_product_scope_must_be_explicit(self) -> None:
        claim = self.claim()
        claim.pop("scope")
        self.assign([claim])
        self.invalid("schema.required")

    def test_presentations_resolve_inside_the_owning_product(self) -> None:
        self.assign([self.claim(presentations=["missing"])])
        self.invalid("catalog.presentation_missing")

    def test_disjoint_presentations_can_have_different_supply_statuses(self) -> None:
        self.assign([self.claim("rx", ["bottle-20"]), self.claim("otc", ["bottle-50"])])
        self.valid(True)

    def test_whole_product_and_presentation_conflict_is_rejected(self) -> None:
        self.assign([self.claim(), self.claim("otc", ["bottle-50"])])
        self.invalid("regulatory.conflict")

    def test_overlapping_presentation_sets_conflict(self) -> None:
        self.assign(
            [self.claim("rx", ["bottle-20", "bottle-50"]), self.claim("otc", ["bottle-50"])]
        )
        self.invalid("regulatory.conflict")

    def test_notes_or_another_source_do_not_hide_conflicts(self) -> None:
        second = self.claim("otc")
        second["sourceId"] = "other"
        second["notes"] = {"pt-BR": "Outra observação"}
        second["asOf"] = "2026-12-01"
        self.assign([self.claim(), second])
        self.invalid("regulatory.conflict")

    def test_duplicate_assignment_is_not_a_second_source_of_truth(self) -> None:
        second = self.claim()
        second["sourceId"] = "other"
        self.assign([self.claim(), second])
        self.invalid("regulatory.duplicate")

    def test_non_overlapping_effective_periods_are_valid(self) -> None:
        first, second = self.claim(), self.claim("otc")
        first["validUntil"] = "2026-12-02"
        second["validFrom"] = "2026-12-03"
        self.assign([first, second])
        self.valid()

    def test_periods_are_inclusive_at_both_ends(self) -> None:
        first, second = self.claim(), self.claim("otc")
        first["validUntil"] = "2026-12-03"
        second["validFrom"] = "2026-12-03"
        self.assign([first, second])
        self.invalid("regulatory.conflict")

    def test_period_order_and_calendar_dates_are_validated(self) -> None:
        claim = self.claim()
        claim.update({"validFrom": "2026-12-03", "validUntil": "2026-12-01"})
        self.assign([claim])
        self.invalid("regulatory.period")
        claim = self.claim()
        claim["asOf"] = "2026-02-30"
        self.assign([claim])
        self.invalid("schema.format")

    def test_authorization_reference_resolves_locally(self) -> None:
        claim = self.claim()
        claim["authorizationId"] = "missing"
        self.assign([claim])
        self.invalid("regulatory.authorization_missing")

    def test_authorization_scope_and_context_match(self) -> None:
        claim = self.claim(presentations=["bottle-20"])
        claim["authorizationId"] = "authorization-1"
        self.assign([claim])
        self.valid(True)
        claim["authorizationId"] = "authorization-2"
        self.assign([claim])
        self.invalid("regulatory.authorization_context")

    def test_whole_product_cannot_claim_a_partial_authorization(self) -> None:
        claim = self.claim()
        claim["authorizationId"] = "authorization-1"
        self.assign([claim])
        self.invalid("regulatory.authorization_scope")

    def test_authorization_ids_are_unique_per_product(self) -> None:
        value = self.read(PRODUCT)
        authorizations = array(obj(value["data"])["authorizations"])
        obj(authorizations[1])["id"] = obj(authorizations[0])["id"]
        self.save(PRODUCT, value)
        self.invalid("catalog.authorization_id_duplicate")

    def test_science_is_not_a_regulatory_consumer(self) -> None:
        path = "knowledge/biomedical/substance/editorial/a"
        value = self.read(path)
        obj(value["data"])["regulatory"] = [self.claim()]
        self.save(path, value)
        self.invalid("schema.additional_properties")

    def test_shared_ingredients_do_not_inherit_product_rules(self) -> None:
        strong = self.read("knowledge/catalog/products/editorial/strong")
        self.assertNotIn("regulatory", obj(strong["data"]))
        self.valid(True)
        self.assertNotIn(
            "regulatory", obj(self.read("knowledge/biomedical/substance/editorial/a")["data"])
        )

    def test_regulatory_medicinal_concepts_are_not_applied_to_general_products(self) -> None:
        value = self.read("knowledge/catalog/products/editorial/general")
        obj(value["data"])["regulatory"] = [self.claim()]
        self.save("knowledge/catalog/products/editorial/general", value)
        self.invalid("schema.not")

    def test_code_identity_and_edition_are_checked(self) -> None:
        self.update_concept("code", "rx", "otc")
        self.invalid("regulatory.code_collision")
        self.update_concept("code", "otc", "otc")
        self.update_concept("version", "2027", "otc")
        self.invalid("regulatory.scheme")

    def test_scheme_authority_and_coverage_are_consistent(self) -> None:
        self.update_concept("authorityId", "org-authority-us", "otc")
        self.invalid("regulatory.scheme")
        self.update_concept("authorityId", "org-authority-br", "otc")
        self.update_concept("jurisdictionIds", ["us"], "otc")
        self.invalid("regulatory.scheme")

    def test_hierarchy_requires_same_scheme_and_has_no_cycles(self) -> None:
        self.update_concept("broaderIds", ["otc"])
        self.update_concept("broaderIds", ["rx"], "otc")
        self.invalid("regulatory.cycle")
        self.update_concept("system", "urn:example:other", "otc")
        self.invalid("regulatory.parent_scheme")

    def test_folder_layout_does_not_determine_relations(self) -> None:
        destination = self.root / ROOT / "another/order/rx"
        destination.parent.mkdir(parents=True)
        shutil.move(self.root / ROOT / "supply/rx", destination)
        self.valid(True)

    def test_concepts_must_live_under_product_taxonomies(self) -> None:
        shutil.move(
            self.root / ROOT / "supply/rx",
            self.root / "knowledge/biomedical/substance/editorial/rx",
        )
        self.invalid("regulatory.path")

    def test_publication_requires_closed_references_and_reviewed_content(self) -> None:
        report = self.report(True, "rx")
        self.assertIn("publication.dependency", [d.code for d in report.diagnostics])
        value = self.concept()
        obj(obj(obj(value["editorial"])["documents"])["pt-BR"])["status"] = "draft"
        self.save(ROOT + "/supply/rx", value)
        self.invalid("editorial.review", True)

    def summary(self) -> None:
        value = self.concept()
        value["id"] = "summary"
        obj(value["data"])["code"] = "summary"
        obj(value["data"])["assignmentMode"] = "presentationSummary"
        value.pop("editorial")
        self.save(ROOT + "/supply/summary", value)

    def test_summary_and_presentation_statuses_are_distinct(self) -> None:
        self.summary()
        self.assign(
            [
                self.claim("summary"),
                self.claim("rx", ["bottle-20"]),
                self.claim("otc", ["bottle-50"]),
            ]
        )
        self.valid()

    def test_summary_cannot_be_used_as_a_presentation_status(self) -> None:
        self.summary()
        self.assign([self.claim("summary", ["bottle-20"])])
        self.invalid("regulatory.summary_scope")

    def test_summary_conflicts_with_a_single_status_for_the_whole_product(self) -> None:
        self.summary()
        self.assign([self.claim("summary"), self.claim("rx")])
        self.invalid("regulatory.conflict")

    def test_partial_summary_preserves_unknown_presentation_statuses(self) -> None:
        self.summary()
        self.assign([self.claim("summary")])
        self.valid()

    def test_codes_and_versions_reject_line_breaks(self) -> None:
        for field in ("code", "version"):
            self.update_concept(field, "2026" + chr(10))
            self.invalid("schema.not")
            self.update_concept(field, "2026" if field == "version" else "rx")

    def test_whole_official_and_test_corpora_use_product_regulation_only(self) -> None:
        self.assertFalse(
            (REPO / "knowledge-taxonomies/biomedical/substance/taxonomies/classifications").exists()
        )
        concepts = [
            obj(read_json(REPO, p.relative_to(REPO).as_posix()))
            for p in (REPO / ROOT).rglob("_entity.json")
        ]
        self.assertGreaterEqual(len(concepts), 15)
        self.assertTrue(all(c["profile"] == PROFILE for c in concepts))
        by_id = {str(c["id"]): obj(c["data"]) for c in concepts}
        self.assertEqual(by_id["reg-us-fda-vfd"]["code"], "VFD")
        self.assertEqual(by_id["reg-eu-ema-prescription"]["code"], "200000017698")
        for path in (REPO / "knowledge/catalog/products/editorial").rglob("_entity.json"):
            value = obj(read_json(REPO, path.relative_to(REPO).as_posix()))
            self.assertNotIn(
                "test-regulatory", [obj(source)["id"] for source in array(value.get("sources", []))]
            )

    def test_multiple_document_requirements_can_coexist(self) -> None:
        self.update_concept("kind", "prescriptionRequirement")
        self.update_concept("kind", "prescriptionRequirement", "otc")
        self.assign([self.claim(), self.claim("otc")])
        self.valid(True)

    def test_independent_regulatory_systems_can_coexist(self) -> None:
        self.update_concept("system", "urn:example:controlled-schedules", "otc")
        self.update_concept("kind", "controlSchedule", "otc")
        self.assign([self.claim(), self.claim("otc")])
        self.valid(True)

    def test_regulatory_notes_must_be_available_in_the_published_language(self) -> None:
        claim = self.claim()
        claim["notes"] = {"en-US": "Limited to the stated context"}
        self.assign([claim])
        self.valid()
        self.invalid("regulatory.publication_notes", True)


if __name__ == "__main__":
    unittest.main()
