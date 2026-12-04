from __future__ import annotations

import copy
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
from vet_knowledge.model import Facts, Report
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import INSPECTORS, validate

REPO = Path(__file__).resolve().parents[1]
PRODUCT = "knowledge/catalog/products/editorial/"
ORG = "knowledge/catalog/manufacturers/editorial/"


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def array(value: JSONValue) -> list[JSONValue]:
    assert isinstance(value, list)
    return value


def at(value: JSONValue, path: tuple[str | int, ...]) -> JSONValue:
    for part in path:
        if isinstance(part, int):
            value = array(value)[part]
        else:
            value = obj(value)[part]
    return value


def inspect_use(value: dict[str, JSONValue]) -> Facts:
    from vet_knowledge.catalog import product_item_facts

    return product_item_facts(obj(value["data"])["item"], "/data/item")


class CatalogTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(REPO / "tests/fixtures/catalog", self.root, dirs_exist_ok=True)
        self.catalog = Catalog(
            SchemaStore(fixture_root=REPO), REPO / "tests/contracts/profiles.json"
        )
        self.rules = {**INSPECTORS, "test.catalog-use": inspect_use}

    def read(self, path: str) -> dict[str, JSONValue]:
        return obj(read_json(self.root, path + "/_entity.json"))

    def write(self, path: str, value: JSONValue) -> None:
        target = self.root / path / "_entity.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value, ensure_ascii=False))

    def product(self, name: str = "combo") -> dict[str, JSONValue]:
        return self.read(PRODUCT + name)

    def change(self, path: str, fields: tuple[str | int, ...], value: JSONValue) -> None:
        entity = self.read(path)
        parent = at(entity, fields[:-1])
        key = fields[-1]
        if isinstance(key, int):
            array(parent)[key] = value
        else:
            obj(parent)[key] = value
        self.write(path, entity)

    def drop(self, path: str, fields: tuple[str, ...]) -> None:
        value = self.read(path)
        del obj(at(value, fields[:-1]))[fields[-1]]
        self.write(path, value)

    def report(self) -> Report:
        return validate(self.root / "knowledge", self.catalog, inspectors=self.rules)

    def ids(self) -> tuple[str, ...]:
        return tuple(
            str(obj(read_json(self.root, p.relative_to(self.root).as_posix()))["id"])
            for p in sorted(self.root.rglob("_entity.json"))
        )

    def publish(self, ids: tuple[str, ...] | None = None, locale: str = "pt-BR") -> Report:
        selected = self.ids() if ids is None else ids
        return validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=selected,
            locale=locale,
            inspectors=self.rules,
        )

    def assert_valid(self, report: Report | None = None) -> None:
        actual = self.report() if report is None else report
        self.assertTrue(actual.valid, actual.to_dict())

    def assert_error(self, report: Report, code: str, pointer: str | None = None) -> None:
        self.assertFalse(report.valid, report.to_dict())
        errors = [error for error in report.diagnostics if error.code == code]
        self.assertTrue(errors, report.to_dict())
        if pointer is not None:
            self.assertEqual(errors[0].pointer, pointer, report.to_dict())
        self.catalog.store.validator("contracts/validation/report.schema.json").validate(
            report.to_dict()
        )

    def consumer(self, item: JSONValue) -> None:
        self.write(
            "knowledge/clinical/example",
            {
                "id": "consumer",
                "profile": "test.catalog-use",
                "schemaVersion": 1,
                "data": {"item": item},
                "localizedContent": {"name": {"pt-BR": "Uso sintético"}},
            },
        )

    def test_fixtures_validate_against_their_schemas(self) -> None:
        for path in self.root.rglob("_entity.json"):
            value = obj(read_json(self.root, path.relative_to(self.root).as_posix()))
            schema = self.catalog.bindings[str(value["profile"])].schema
            self.assertEqual(self.catalog.store.errors(schema, value, str(path)), [])

    def test_all_concrete_examples_are_valid_authoring(self) -> None:
        report = self.report()
        self.assert_valid(report)
        self.assertEqual(report.entities, 22)

    def test_minimal_product_and_organization_do_not_require_invented_enrichment(self) -> None:
        value = self.product("general")
        value["data"] = {"kind": "general"}
        value["localizedContent"] = {"name": {}}
        value.pop("sources")
        self.write(PRODUCT + "general", value)
        organization = self.read(ORG + "beta")
        organization["data"] = {}
        organization["localizedContent"] = {"name": {}}
        organization.pop("sources")
        self.write(ORG + "beta", organization)
        self.assert_valid()

    def test_common_product_has_no_formulation_or_gtin(self) -> None:
        data = obj(self.product("general")["data"])
        self.assertNotIn("formulation", data)
        self.assertNotIn("gtin", obj(array(data["presentations"])[0]))
        self.assert_valid()

    def test_one_organization_is_shared_by_products_and_roles(self) -> None:
        for slug in ("general", "combo", "strong"):
            roles = array(obj(self.product(slug)["data"])["organizations"])
            self.assertEqual(obj(roles[0])["organizationId"], "org-alpha")
            self.assertEqual(obj(roles[1])["organizationId"], "org-alpha")
            self.assertEqual(obj(roles[2])["organizationId"], "org-beta")
        self.assert_valid()

    def test_medicinal_combination_and_distinct_strength_have_distinct_product_ids(self) -> None:
        normal, strong = self.product(), self.product("strong")
        self.assertEqual(normal["localizedContent"], strong["localizedContent"])
        self.assertNotEqual(normal["id"], strong["id"])
        self.assertEqual(len(array(at(normal, ("data", "formulation", "components")))), 2)
        self.assertNotEqual(
            at(normal, ("data", "formulation", "components", 0, "strength")),
            at(strong, ("data", "formulation", "components", 0, "strength")),
        )
        self.assert_valid()

    def test_all_sources_in_catalog_claims_resolve_locally(self) -> None:
        cases: tuple[tuple[str, tuple[str | int, ...]], ...] = (
            (ORG + "alpha", ("data", "definitionSourceId")),
            (ORG + "alpha", ("data", "contacts", 0, "sourceId")),
            (ORG + "alpha", ("data", "locations", 0, "sourceId")),
            (ORG + "alpha", ("data", "serviceAreas", 0, "sourceId")),
            (ORG + "alpha", ("data", "classifications", 0, "sourceId")),
            (PRODUCT + "combo", ("data", "definitionSourceId")),
            (PRODUCT + "combo", ("data", "organizations", 0, "sourceId")),
            (PRODUCT + "combo", ("data", "applicableTaxa", 0, "sourceId")),
            (PRODUCT + "combo", ("data", "targets", 0, "sourceId")),
            (PRODUCT + "combo", ("data", "classifications", 0, "sourceId")),
            (PRODUCT + "combo", ("data", "formulation", "components", 0, "sourceId")),
            (PRODUCT + "combo", ("data", "presentations", 0, "sourceId")),
            (PRODUCT + "combo", ("data", "presentations", 0, "availability", 0, "sourceId")),
            (PRODUCT + "combo", ("data", "authorizations", 0, "sourceId")),
        )
        for path, fields in cases:
            with self.subTest(path=path, fields=fields):
                original = self.read(path)
                self.change(path, fields, "missing")
                self.assert_error(self.report(), "reference.source")
                self.write(path, original)

    def test_organization_contacts_and_websites_are_structured(self) -> None:
        original = self.read(ORG + "alpha")
        for fields, value in (
            (("data", "website"), "urn:example:not-a-website"),
            (("data", "contacts", 0, "email"), "invalid"),
            (("data", "contacts", 0, "email"), "x@example.org\n"),
        ):
            with self.subTest(fields=fields):
                self.write(ORG + "alpha", original)
                self.change(ORG + "alpha", fields, value)
                self.assertFalse(self.report().valid)
        self.write(ORG + "alpha", original)
        contact = obj(array(obj(original["data"])["contacts"])[0])
        contact.pop("telephone")
        contact.pop("email")
        self.write(ORG + "alpha", original)
        self.assert_error(self.report(), "schema.any_of")

    def test_organization_locations_and_service_areas_are_typed(self) -> None:
        original = self.read(ORG + "alpha")
        for field in ("locations", "serviceAreas"):
            with self.subTest(field=field):
                self.write(ORG + "alpha", original)
                self.change(ORG + "alpha", ("data", field, 0, "placeId"), "substance-a")
                self.assert_error(self.report(), "reference.profile")

    def test_organization_links_require_allowed_roles_and_organization_targets(self) -> None:
        original = self.product()
        self.change(PRODUCT + "combo", ("data", "organizations", 0, "role"), "regulatoryAuthority")
        self.assert_error(self.report(), "schema.enum")
        self.write(PRODUCT + "combo", original)
        self.change(
            PRODUCT + "combo", ("data", "organizations", 0, "organizationId"), "substance-a"
        )
        self.assert_error(self.report(), "reference.profile")

    def test_duplicate_role_claims_do_not_hide_behind_sources(self) -> None:
        entries = array(at(self.product(), ("data", "organizations")))
        repeated = copy.deepcopy(obj(entries[0]))
        repeated["sourceId"] = "other"
        self.change(PRODUCT + "combo", ("data", "organizations"), entries + [repeated])
        self.assert_error(self.report(), "catalog.role_duplicate")

    def test_product_without_gtin_can_publish_structured_catalog(self) -> None:
        selected = tuple(
            id for id in self.ids() if id not in ("product-combo", "condition-example")
        )
        self.assert_valid(self.publish(selected))

    def test_general_product_cannot_carry_medicinal_formulation(self) -> None:
        self.change(
            PRODUCT + "general", ("data", "formulation"), obj(self.product()["data"])["formulation"]
        )
        self.assert_error(self.report(), "schema.not")

    def test_unknown_formulation_is_valid_draft_but_cannot_publish(self) -> None:
        self.drop(PRODUCT + "strong", ("data", "formulation"))
        self.assert_valid()
        self.assert_error(self.publish(), "catalog.publication_formulation")

    def test_known_medicinal_form_routes_and_active_component_are_required_to_publish(self) -> None:
        original = self.product("strong")
        for field in ("form", "routes", "components"):
            with self.subTest(field=field):
                self.write(PRODUCT + "strong", original)
                self.drop(PRODUCT + "strong", ("data", "formulation", field))
                self.assert_valid()
                self.assert_error(self.publish(), "catalog.publication_formulation")
        self.write(PRODUCT + "strong", original)
        components = array(at(original, ("data", "formulation", "components")))
        for component in components:
            obj(component)["role"] = "excipient"
        self.write(PRODUCT + "strong", original)
        self.assert_error(self.publish(), "catalog.publication_active")

    def test_known_component_can_omit_unknown_strength(self) -> None:
        components = array(at(self.product("strong"), ("data", "formulation", "components")))
        for component in components:
            obj(component).pop("strength")
        self.change(PRODUCT + "strong", ("data", "formulation", "components"), components)
        selected = tuple(
            id for id in self.ids() if id not in ("product-combo", "condition-example")
        )
        self.assert_valid(self.publish(selected))

    def test_component_requires_role_substance_id_local_id_and_source(self) -> None:
        original = self.product()
        for field in ("id", "substanceId", "role", "sourceId"):
            with self.subTest(field=field):
                value = copy.deepcopy(original)
                obj(at(value, ("data", "formulation", "components", 0))).pop(field)
                self.write(PRODUCT + "combo", value)
                self.assert_error(self.report(), "schema.required")

    def test_component_target_must_be_an_existing_substance(self) -> None:
        for target, code in (
            ("missing", "reference.missing"),
            ("taxon-species", "reference.profile"),
        ):
            with self.subTest(target=target):
                self.change(
                    PRODUCT + "combo",
                    ("data", "formulation", "components", 0, "substanceId"),
                    target,
                )
                self.assert_error(self.report(), code)

    def test_component_ids_are_unique_within_product(self) -> None:
        self.change(
            PRODUCT + "combo", ("data", "formulation", "components", 1, "id"), "component-a"
        )
        self.assert_error(self.report(), "catalog.component_duplicate")

    def test_same_substance_cannot_have_ambiguous_duplicate_roles_or_strengths(self) -> None:
        self.change(
            PRODUCT + "combo",
            ("data", "formulation", "components", 1, "substanceId"),
            "substance-a",
        )
        self.change(
            PRODUCT + "combo", ("data", "formulation", "components", 1, "role"), "excipient"
        )
        self.assert_error(self.report(), "catalog.substance_duplicate")

    def test_strength_requires_both_positive_quantities_and_explicit_units(self) -> None:
        original = self.product()
        for fields, value in (
            (("numerator", "value"), 0),
            (("denominator", "value"), 0),
            (("numerator", "unit"), "%"),
            (("denominator", "unit"), "d"),
        ):
            with self.subTest(fields=fields, value=value):
                self.write(PRODUCT + "combo", original)
                self.change(
                    PRODUCT + "combo",
                    ("data", "formulation", "components", 0, "strength", *fields),
                    value,
                )
                self.assertFalse(self.report().valid)
        self.write(PRODUCT + "combo", original)
        strength = obj(at(original, ("data", "formulation", "components", 0, "strength")))
        strength.pop("denominator")
        self.write(PRODUCT + "combo", original)
        self.assert_error(self.report(), "schema.required")

    def test_strength_denominator_and_pack_content_match_product_dimension(self) -> None:
        original = self.product()
        for fields in (
            ("data", "formulation", "components", 0, "strength", "denominator", "unit"),
            ("data", "presentations", 0, "content", "unit"),
        ):
            with self.subTest(fields=fields):
                self.write(PRODUCT + "combo", original)
                self.change(PRODUCT + "combo", fields, "g")
                self.assert_error(self.report(), "catalog.unit_dimension")

    def test_units_of_same_dimension_are_accepted_without_rewriting_source(self) -> None:
        self.change(
            PRODUCT + "combo", ("data", "presentations", 1, "content"), {"value": 0.05, "unit": "L"}
        )
        self.change(
            PRODUCT + "combo",
            ("data", "formulation", "components", 0, "strength", "numerator"),
            {"value": 0.01, "unit": "g"},
        )
        self.assert_valid()
        self.assertEqual(at(self.product(), ("data", "presentations", 1, "content", "unit")), "L")

    def test_mass_and_count_preparations_have_coherent_ratios_and_packs(self) -> None:
        original = self.product("strong")
        for unit in ("g", "1"):
            with self.subTest(unit=unit):
                value = copy.deepcopy(original)
                data = obj(value["data"])
                data["contentUnit"] = unit
                obj(at(data, ("presentations", 0, "content")))["unit"] = unit
                for component in array(at(data, ("formulation", "components"))):
                    obj(obj(obj(component)["strength"])["denominator"])["unit"] = unit
                self.write(PRODUCT + "strong", value)
                self.assert_valid()

    def test_presentation_or_strength_requires_declared_content_unit(self) -> None:
        self.drop(PRODUCT + "combo", ("data", "contentUnit"))
        self.assert_error(self.report(), "schema.dependent_required")
        self.drop(PRODUCT + "combo", ("data", "presentations"))
        self.assert_error(self.report(), "catalog.content_unit")

    def test_count_content_is_integral_and_pack_count_is_positive_integer(self) -> None:
        original = self.product("general")
        self.change(PRODUCT + "general", ("data", "presentations", 0, "content", "value"), 0.5)
        self.assert_error(self.report(), "catalog.content_count")
        self.write(PRODUCT + "general", original)
        for count in (0, -1, 1.5):
            with self.subTest(count=count):
                self.change(
                    PRODUCT + "general", ("data", "presentations", 0, "packageCount"), count
                )
                self.assertFalse(self.report().valid)

    def test_packaging_quantity_is_not_strength_or_clinical_dose(self) -> None:
        self.change(PRODUCT + "combo", ("data", "presentations", 0, "packageCount"), 10)
        self.change(PRODUCT + "combo", ("data", "presentations", 0, "content", "value"), 2)
        self.assert_valid()
        self.assertEqual(
            at(
                self.product(),
                ("data", "formulation", "components", 0, "strength", "numerator", "value"),
            ),
            10,
        )
        original = self.product()
        for field in ("dose", "stock", "lot", "price", "prescription"):
            with self.subTest(field=field):
                self.write(PRODUCT + "combo", original)
                self.change(PRODUCT + "combo", ("data", field), "outside-contract")
                self.assert_error(self.report(), "schema.additional_properties")

    def test_presentation_cannot_override_formulation_or_refer_to_another_product(self) -> None:
        original = self.product()
        for field in ("formulation", "components", "strength", "formulationId", "productId"):
            with self.subTest(field=field):
                self.write(PRODUCT + "combo", original)
                self.change(PRODUCT + "combo", ("data", "presentations", 0, field), "contradiction")
                self.assert_error(self.report(), "schema.additional_properties")

    def test_presentation_ids_are_unique_per_product(self) -> None:
        self.change(PRODUCT + "combo", ("data", "presentations", 1, "id"), "bottle-20")
        self.assert_error(self.report(), "catalog.presentation_duplicate")

    def test_scoped_presentation_reference_survives_reordering_and_translation(self) -> None:
        self.consumer({"productId": "product-combo", "presentationId": "bottle-20"})
        self.assert_valid()
        entries = array(at(self.product(), ("data", "presentations")))
        entries.reverse()
        obj(obj(entries[1])["localizedContent"])["name"] = {
            "pt-BR": "Nome corrigido",
            "en-US": "Revised name",
        }
        self.change(PRODUCT + "combo", ("data", "presentations"), entries)
        self.assert_valid()
        self.assertEqual(
            obj(self.read("knowledge/clinical/example")["data"])["item"],
            {"productId": "product-combo", "presentationId": "bottle-20"},
        )

    def test_scoped_component_reference_survives_reordering(self) -> None:
        self.consumer({"productId": "product-combo", "componentId": "component-b"})
        components = array(at(self.product(), ("data", "formulation", "components")))
        components.reverse()
        self.change(PRODUCT + "combo", ("data", "formulation", "components"), components)
        self.assert_valid()

    def test_scoped_consumer_can_publish_with_its_selected_owner_and_dependencies(self) -> None:
        for field, local_id in (("presentationId", "bottle-20"), ("componentId", "component-b")):
            with self.subTest(field=field):
                self.consumer({"productId": "product-strong", field: local_id})
                selected = tuple(
                    id for id in self.ids() if id not in ("product-combo", "condition-example")
                )
                self.assert_valid(self.publish(selected))

    def test_scoped_reference_cannot_find_local_id_in_another_product_or_namespace(self) -> None:
        cases: tuple[tuple[JSONValue, str], ...] = (
            (
                {"productId": "product-strong", "presentationId": "bottle-50"},
                "catalog.presentation_missing",
            ),
            (
                {"productId": "product-combo", "componentId": "bottle-20"},
                "catalog.component_missing",
            ),
            (
                {"productId": "product-combo", "presentationId": "component-a"},
                "catalog.presentation_missing",
            ),
        )
        for item, code in cases:
            with self.subTest(item=item):
                self.consumer(item)
                self.assert_error(self.report(), code)

    def test_scoped_reference_checks_owner_profile_and_existence(self) -> None:
        for owner, code in (("missing", "reference.missing"), ("org-alpha", "reference.profile")):
            with self.subTest(owner=owner):
                self.consumer({"productId": owner, "presentationId": "bottle-20"})
                self.assert_error(self.report(), code)

    def test_item_reference_identifies_exactly_one_subitem(self) -> None:
        cases: tuple[JSONValue, ...] = (
            {"presentationId": "bottle-20"},
            {
                "productId": "product-combo",
                "presentationId": "bottle-20",
                "componentId": "component-a",
            },
        )
        for item in cases:
            with self.subTest(item=item):
                self.consumer(item)
                self.assert_error(self.report(), "schema.one_of")

    def test_gtin_is_text_with_preserved_leading_zeroes_and_checksum(self) -> None:
        self.assert_valid()
        self.assertEqual(at(self.product(), ("data", "presentations", 0, "gtin")), "012345000058")
        self.change(PRODUCT + "combo", ("data", "presentations", 0, "gtin"), "012345000059")
        self.assert_error(self.report(), "catalog.gtin_checksum")

    def test_all_four_gtin_lengths_are_valid_without_changing_the_authored_text(self) -> None:
        value = self.product("strong")
        obj(at(value, ("data", "presentations", 0))).pop("gtin")
        self.write(PRODUCT + "strong", value)
        for gtin in ("95200002", "012345000058", "0012345000058", "00012345000058"):
            with self.subTest(gtin=gtin):
                self.change(PRODUCT + "combo", ("data", "presentations", 0, "gtin"), gtin)
                self.assert_valid()
                self.assertEqual(at(self.product(), ("data", "presentations", 0, "gtin")), gtin)

    def test_gtin_rejects_numbers_wrong_lengths_zero_placeholders_and_whitespace(self) -> None:
        cases: tuple[JSONValue, ...] = (
            12345000058,
            "1234567",
            "123456789",
            "00000000000000",
            "012345000058\n",
            " 012345000058",
        )
        for gtin in cases:
            with self.subTest(gtin=gtin):
                self.change(PRODUCT + "combo", ("data", "presentations", 0, "gtin"), gtin)
                self.assertFalse(self.report().valid)

    def test_gtin_collision_uses_normalized_fourteen_digits_across_products(self) -> None:
        self.change(PRODUCT + "strong", ("data", "presentations", 0, "gtin"), "00012345000058")
        self.assert_error(self.report(), "catalog.gtin_collision")

    def test_gtin_cannot_be_reused_by_two_presentations_of_same_product(self) -> None:
        self.change(PRODUCT + "combo", ("data", "presentations", 1, "gtin"), "012345000058")
        self.assert_error(self.report(), "catalog.gtin_collision")

    def test_gtin_and_party_gln_cannot_be_misplaced_in_product_envelope(self) -> None:
        original = self.product()
        for system in ("https://ref.gs1.org/ai/01", "https://ref.gs1.org/ai/417"):
            with self.subTest(system=system):
                self.write(PRODUCT + "combo", original)
                self.change(
                    PRODUCT + "combo",
                    ("identifiers",),
                    [{"system": system, "value": "9521101530001", "sourceId": "evidence"}],
                )
                self.assert_error(self.report(), "schema.not")

    def test_party_gln_is_optional_and_checksum_validated_for_organizations(self) -> None:
        self.change(
            ORG + "alpha",
            ("identifiers",),
            [
                {
                    "system": "https://ref.gs1.org/ai/417",
                    "value": "9521101530001",
                    "sourceId": "evidence",
                }
            ],
        )
        self.assert_valid()
        self.change(ORG + "alpha", ("identifiers", 0, "value"), "9521101530002")
        self.assert_error(self.report(), "catalog.gln_checksum")

    def test_party_gln_cannot_belong_to_two_organizations(self) -> None:
        for name in ("alpha", "beta"):
            self.change(
                ORG + name,
                ("identifiers",),
                [
                    {
                        "system": "https://ref.gs1.org/ai/417",
                        "value": "9521101530001",
                        "sourceId": "evidence",
                    }
                ],
            )
        self.assert_error(self.report(), "catalog.gln_collision")

    def test_authorizations_cover_two_jurisdictions_without_country_specific_fields(self) -> None:
        authorizations = array(at(self.product(), ("data", "authorizations")))
        self.assertEqual({obj(entry)["jurisdictionId"] for entry in authorizations}, {"br", "us"})
        self.assertEqual(obj(obj(authorizations[0])["identifier"])["value"], "00017")
        self.assert_valid()

    def test_regulatory_authority_holder_jurisdiction_and_scope_are_resolved(self) -> None:
        original = self.product()
        cases: tuple[tuple[str, JSONValue, str], ...] = (
            ("authorityId", "substance-a", "reference.profile"),
            ("holderId", "missing", "reference.missing"),
            ("jurisdictionId", "org-alpha", "reference.profile"),
            ("presentationIds", ["missing"], "catalog.presentation_missing"),
        )
        for field, bad, code in cases:
            with self.subTest(field=field):
                self.write(PRODUCT + "combo", original)
                self.change(PRODUCT + "combo", ("data", "authorizations", 0, field), bad)
                self.assert_error(self.report(), code)

    def test_authorization_requires_system_authority_holder_jurisdiction_and_source(self) -> None:
        original = self.product()
        for field in ("authorityId", "holderId", "jurisdictionId", "sourceId"):
            with self.subTest(field=field):
                value = copy.deepcopy(original)
                obj(at(value, ("data", "authorizations", 0))).pop(field)
                self.write(PRODUCT + "combo", value)
                self.assert_error(self.report(), "schema.required")
        value = copy.deepcopy(original)
        obj(at(value, ("data", "authorizations", 0, "identifier"))).pop("system")
        self.write(PRODUCT + "combo", value)
        self.assert_error(self.report(), "schema.required")

    def test_authorization_does_not_duplicate_nested_provenance_or_split_scope(self) -> None:
        original = self.product()
        self.change(
            PRODUCT + "combo", ("data", "authorizations", 0, "identifier", "sourceId"), "evidence"
        )
        self.assert_error(self.report(), "schema.not")
        self.write(PRODUCT + "combo", original)
        entries = array(at(original, ("data", "authorizations")))
        extra = copy.deepcopy(obj(entries[0]))
        extra["presentationIds"] = ["bottle-20"]
        extra["sourceId"] = "other"
        self.change(PRODUCT + "combo", ("data", "authorizations"), entries + [extra])
        self.assert_error(self.report(), "catalog.authorization_duplicate")

    def test_availability_needs_place_date_status_and_source_without_regulatory_inference(
        self,
    ) -> None:
        original = self.product()
        for field in ("placeId", "asOf", "status", "sourceId"):
            with self.subTest(field=field):
                value = copy.deepcopy(original)
                obj(at(value, ("data", "presentations", 0, "availability", 0))).pop(field)
                self.write(PRODUCT + "combo", value)
                self.assert_error(self.report(), "schema.required")
        self.write(PRODUCT + "combo", original)
        self.change(
            PRODUCT + "combo",
            ("data", "presentations", 0, "availability", 0, "placeId"),
            "org-alpha",
        )
        self.assert_error(self.report(), "reference.profile")

    def test_availability_cannot_conflict_at_same_place_and_date(self) -> None:
        entries = array(at(self.product(), ("data", "presentations", 0, "availability")))
        extra = copy.deepcopy(obj(entries[0]))
        extra["status"] = "discontinued"
        self.change(
            PRODUCT + "combo", ("data", "presentations", 0, "availability"), entries + [extra]
        )
        self.assert_error(self.report(), "catalog.availability_duplicate")

    def test_catalog_axes_are_not_interchangeable(self) -> None:
        cases: tuple[tuple[str, tuple[str | int, ...]], ...] = (
            (PRODUCT + "combo", ("data", "categories")),
            (PRODUCT + "combo", ("data", "classifications", 0, "selection")),
            (PRODUCT + "combo", ("data", "formulation", "form")),
            (PRODUCT + "combo", ("data", "formulation", "routes")),
            (ORG + "alpha", ("data", "categories")),
            (ORG + "alpha", ("data", "classifications", 0, "selection")),
        )
        for path, fields in cases:
            with self.subTest(path=path, fields=fields):
                original = self.read(path)
                self.change(
                    path,
                    fields,
                    {"vocabularyId": "product-targets", "conceptIds": ["target-example"]},
                )
                self.assert_error(self.report(), "schema.const")
                self.write(path, original)

    def test_classifications_need_source_context_and_valid_jurisdiction(self) -> None:
        path = PRODUCT + "combo"
        claim = obj(at(self.product(), ("data", "classifications", 0)))
        claim["context"] = {"scope": "jurisdiction", "placeIds": ["br"], "asOf": "2026-12-02"}
        self.change(path, ("data", "classifications"), [claim])
        self.assert_valid()
        obj(claim["context"])["placeIds"] = ["org-alpha"]
        self.change(path, ("data", "classifications"), [claim])
        self.assert_error(self.report(), "reference.profile")
        obj(claim["context"]).pop("asOf")
        self.change(path, ("data", "classifications"), [claim])
        self.assert_error(self.report(), "schema.one_of")

    def test_duplicate_classification_claim_is_not_another_source(self) -> None:
        entries = array(at(self.product(), ("data", "classifications")))
        repeated = copy.deepcopy(obj(entries[0]))
        repeated["sourceId"] = "other"
        self.change(PRODUCT + "combo", ("data", "classifications"), entries + [repeated])
        self.assert_error(self.report(), "catalog.classification_duplicate")

    def test_taxon_applicability_and_targets_require_accepted_taxa(self) -> None:
        original = self.product()
        for fields in (
            ("data", "applicableTaxa", 0, "taxonId"),
            ("data", "targets", 1, "target", "id"),
        ):
            with self.subTest(fields=fields):
                self.write(PRODUCT + "combo", original)
                self.change(PRODUCT + "combo", fields, "taxon-synonym")
                self.assert_error(self.report(), "catalog.accepted_taxon")

    def test_taxon_condition_and_concept_targets_preserve_their_identity_domains(self) -> None:
        self.assert_valid()
        self.change(PRODUCT + "combo", ("data", "targets", 0, "target", "id"), "taxon-species")
        self.assert_error(self.report(), "reference.profile")
        self.change(
            PRODUCT + "combo",
            ("data", "targets", 0, "target"),
            {"profile": "life.entry", "id": "taxon-species"},
        )
        self.assert_error(self.report(), "schema.one_of")

    def test_target_concept_axis_and_missing_concepts_are_rejected(self) -> None:
        self.change(PRODUCT + "combo", ("data", "targets", 2, "target", "conceptIds"), ["missing"])
        self.assert_error(self.report(), "concept.missing")
        self.change(
            PRODUCT + "combo",
            ("data", "targets", 2, "target"),
            {"vocabularyId": "product-types", "conceptIds": ["general-example"]},
        )
        self.assert_error(self.report(), "schema.one_of")

    def test_duplicate_applicability_and_typed_targets_are_rejected(self) -> None:
        original = self.product()
        for field in ("applicableTaxa", "targets"):
            with self.subTest(field=field):
                self.write(PRODUCT + "combo", original)
                entries = array(obj(original["data"])[field])
                extra = copy.deepcopy(obj(entries[0]))
                extra["sourceId"] = "other"
                self.change(PRODUCT + "combo", ("data", field), entries + [extra])
                self.assert_error(self.report(), "catalog.relationship_duplicate")

    def test_publication_requires_source_and_presentations_but_authoring_allows_absence(
        self,
    ) -> None:
        self.drop(ORG + "beta", ("data", "definitionSourceId"))
        self.drop(PRODUCT + "general", ("data", "definitionSourceId"))
        self.drop(PRODUCT + "general", ("data", "presentations"))
        self.assert_valid()
        report = self.publish()
        self.assert_error(report, "catalog.publication_source")
        self.assert_error(report, "catalog.publication_presentations")

    def test_presentation_translation_is_required_without_locale_fallback(self) -> None:
        self.change(
            PRODUCT + "general",
            ("data", "presentations", 0, "localizedContent", "name"),
            {"en-US": "Box"},
        )
        self.assert_valid()
        self.assert_error(self.publish(), "catalog.publication_translation")

    def test_publication_requires_global_and_scoped_owner_dependencies(self) -> None:
        self.consumer({"productId": "product-combo", "presentationId": "bottle-20"})
        self.assert_error(self.publish(("consumer",)), "publication.dependency")
        report = self.publish(("product-combo",))
        missing = {
            error.related_id
            for error in report.diagnostics
            if error.code == "publication.dependency"
        }
        self.assertTrue(
            {
                "org-alpha",
                "org-beta",
                "substance-a",
                "substance-b",
                "br",
                "us",
                "condition-example",
                "taxon-species",
                "product-types",
                "product-classifications",
                "pharmaceutical-forms",
                "administration-routes",
                "product-targets",
            }
            <= missing,
            report.to_dict(),
        )

    def test_condition_target_does_not_bypass_editorial_publication_gate(self) -> None:
        self.assert_error(self.publish(), "condition.publication_editorial")

    def test_moving_product_and_organization_folders_preserves_ids_and_references(self) -> None:
        self.consumer({"productId": "product-combo", "presentationId": "bottle-20"})
        shutil.move(self.root / PRODUCT / "combo", self.root / PRODUCT / "renamed")
        shutil.move(self.root / ORG / "alpha", self.root / ORG / "renamed")
        self.assert_valid()
        shutil.move(self.root / PRODUCT / "renamed", self.root / "knowledge/outside")
        self.assert_error(self.report(), "catalog.path_root")

    def test_validation_is_offline(self) -> None:
        with patch.object(
            socket.socket, "connect", side_effect=AssertionError("network forbidden")
        ):
            self.assert_valid()

    def test_minimal_and_enriched_models_use_production_registry(self) -> None:
        for name in ("minimal", "enriched"):
            with self.subTest(name=name):
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "vet_knowledge",
                        "validate",
                        "--root",
                        str(REPO / "authoring/examples/catalog" / name / "knowledge"),
                        "--mode",
                        "authoring",
                    ],
                    cwd=REPO,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(json.loads(result.stdout)["status"], "valid")


if __name__ == "__main__":
    unittest.main()
