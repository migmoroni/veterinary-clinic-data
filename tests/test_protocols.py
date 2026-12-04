from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.model import Report
from vet_knowledge.schemas import LOCALES, Catalog, SchemaStore
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]
BASE = "knowledge/clinical/protocol/editorial/"


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def items(value: JSONValue) -> list[JSONValue]:
    assert isinstance(value, list)
    return value


class ProtocolTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(REPO / "tests/fixtures/protocols", self.root, dirs_exist_ok=True)
        self.catalog = Catalog(SchemaStore())

    def value(self, name: str = "sequence") -> dict[str, JSONValue]:
        return obj(read_json(self.root, BASE + name + "/_entity.json"))

    def write(self, value: JSONValue, name: str = "sequence") -> None:
        (self.root / BASE / name / "_entity.json").write_text(json.dumps(value))

    def data(self, name: str = "sequence") -> dict[str, JSONValue]:
        return obj(self.value(name)["data"])

    def change(self, field: str, value: JSONValue, name: str = "sequence") -> None:
        entity = self.value(name)
        obj(entity["data"])[field] = value
        self.write(entity, name)

    def drop(self, field: str) -> None:
        entity = self.value()
        del obj(entity["data"])[field]
        self.write(entity)

    def report(self) -> Report:
        return validate(self.root / "knowledge", self.catalog)

    def ids(self) -> tuple[str, ...]:
        return tuple(
            str(obj(read_json(self.root, p.relative_to(self.root).as_posix()))["id"])
            for p in sorted(self.root.rglob("_entity.json"))
            if p.parent.name != "draft"
        )

    def publish(self, locale: str = "pt-BR", ids: tuple[str, ...] | None = None) -> Report:
        return validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=self.ids() if ids is None else ids,
            locale=locale,
        )

    def error(self, code: str, report: Report | None = None) -> None:
        result = self.report() if report is None else report
        self.assertIn(code, [d.code for d in result.diagnostics], result.to_dict())

    def step_change(
        self, field: str, value: JSONValue, index: int = 0, name: str = "sequence"
    ) -> None:
        entity = self.value(name)
        obj(items(obj(entity["data"])["steps"])[index])[field] = value
        self.write(entity, name)

    def test_complete_sequence_repeat_and_partial_authoring(self) -> None:
        self.assertTrue(self.report().valid, self.report().to_dict())
        self.assertEqual(self.report().entities, 25)
        for locale in LOCALES:
            self.assertTrue(self.publish(locale).valid, self.publish(locale).to_dict())

    def test_draft_is_not_silently_dropped_when_selected(self) -> None:
        self.error(
            "protocol.publication_required", self.publish(ids=(*self.ids(), "protocol-draft"))
        )

    def test_period_is_outgoing_to_next_list_item(self) -> None:
        self.assertNotIn("intervalToNext", obj(items(self.data()["steps"])[-1]))
        self.assertTrue(self.publish().valid, self.publish().to_dict())
        self.step_change(
            "intervalToNext", {"basis": "calendar", "value": 9, "unit": "day"}, index=-1
        )
        self.error("protocol.stop_interval")

    def test_last_period_without_ending_is_authoring_only(self) -> None:
        self.drop("ending")
        self.step_change(
            "intervalToNext", {"basis": "calendar", "value": 1, "unit": "year"}, index=-1
        )
        self.assertTrue(self.report().valid, self.report().to_dict())
        self.error("protocol.publication_required", self.publish())

    def test_missing_transition_interval_is_explicit(self) -> None:
        entity = self.value()
        del obj(items(obj(entity["data"])["steps"])[0])["intervalToNext"]
        self.write(entity)
        self.assertTrue(self.report().valid)
        self.error("protocol.publication_interval", self.publish())

    def test_repeat_requires_last_interval(self) -> None:
        entity = self.value("repeat")
        del obj(items(obj(entity["data"])["steps"])[-1])["intervalToNext"]
        self.write(entity, "repeat")
        self.error("protocol.publication_interval", self.publish())

    def test_explicit_continuous_repeat_without_inference(self) -> None:
        self.change(
            "ending", {"kind": "repeat", "fromStepId": "booster", "mode": "continuous"}, "repeat"
        )
        self.assertTrue(self.publish().valid, self.publish().to_dict())

    def test_repeat_reference_resolves_in_same_protocol(self) -> None:
        self.change(
            "ending",
            {"kind": "repeat", "fromStepId": "missing", "mode": "finite", "additionalCycles": 2},
            "repeat",
        )
        self.error("protocol.step_missing")

    def test_duplicate_step_ids(self) -> None:
        self.step_change("id", "start", index=1)
        self.error("protocol.step_duplicate")

    def test_reordering_preserves_authoring_ids_and_return_target(self) -> None:
        value = self.value("repeat")
        data = obj(value["data"])
        steps = items(data["steps"])
        previous_ids = [obj(step)["id"] for step in steps]
        previous_ending = copy.deepcopy(data["ending"])
        steps.reverse()
        obj(steps[0])["intervalToNext"] = {"basis": "calendar", "value": 5, "unit": "day"}
        self.write(value, "repeat")
        self.assertTrue(self.publish().valid, self.publish().to_dict())
        result = self.data("repeat")
        self.assertEqual([obj(step)["id"] for step in items(result["steps"])], previous_ids[::-1])
        self.assertEqual(result["ending"], previous_ending)

    def test_renaming_labels_and_folder_preserves_ids(self) -> None:
        entity = self.value()
        template_id = entity["id"]
        step_ids = [obj(step)["id"] for step in items(obj(entity["data"])["steps"])]
        obj(items(obj(entity["data"])["steps"])[0])["localizedContent"] = {
            "name": {language: "New synthetic label" for language in LOCALES}
        }
        self.write(entity)
        (self.root / BASE / "sequence").rename(self.root / BASE / "readable-name")
        self.assertTrue(self.publish().valid, self.publish().to_dict())
        result = self.value("readable-name")
        self.assertEqual(result["id"], template_id)
        self.assertEqual(
            [obj(step)["id"] for step in items(obj(result["data"])["steps"])], step_ids
        )

    def test_return_does_not_resolve_step_from_another_template(self) -> None:
        self.step_change("id", "only-in-repeat", index=0, name="repeat")
        self.change(
            "ending", {"kind": "repeat", "fromStepId": "only-in-repeat", "mode": "continuous"}
        )
        self.error("protocol.step_missing")

    def test_step_translation_required_no_fallback(self) -> None:
        self.step_change("localizedContent", {"name": {"pt-BR": "Step"}})
        self.assertTrue(self.report().valid)
        self.error("protocol.publication_translation", self.publish("fr-FR"))

    def test_definition_source_and_review_required(self) -> None:
        for field in (
            "definitionSourceId",
            "review",
            "kind",
            "start",
            "applicability",
            "steps",
            "ending",
        ):
            original = self.value()
            self.drop(field)
            self.error("protocol.publication_required", self.publish())
            self.write(original)

    def test_step_source_required_in_publication(self) -> None:
        value = self.value()
        del obj(items(obj(value["data"])["steps"])[0])["sourceId"]
        self.write(value)
        self.assertTrue(self.report().valid)
        self.error("protocol.publication_source", self.publish())

    def test_sources_resolve_for_all_protocol_facts(self) -> None:
        for field in ("definitionSourceId",):
            self.change(field, "missing")
            self.error("reference.source")
        self.step_change("sourceId", "missing")
        self.error("reference.source")

    def test_review_source_must_exist(self) -> None:
        self.change(
            "review", {"reviewer": "Editor", "reviewedOn": "2026-12-02", "sourceIds": ["missing"]}
        )
        self.error("reference.source")

    def test_invalid_review_date_is_rejected(self) -> None:
        self.change(
            "review", {"reviewer": "Editor", "reviewedOn": "2026-02-31", "sourceIds": ["evidence"]}
        )
        self.assertFalse(self.report().valid)

    def test_options_required_in_publication(self) -> None:
        self.drop("productOptions")
        self.drop("substanceOptions")
        self.assertTrue(self.report().valid)
        self.error("protocol.publication_options", self.publish())

    def test_product_wrong_profile_and_missing(self) -> None:
        for target, expected in (
            ("missing", "reference.missing"),
            ("substance-a", "reference.profile"),
        ):
            self.change("productOptions", [{"productId": target, "sourceId": "evidence"}])
            self.error(expected)

    def test_non_medicinal_product_cannot_be_treatment_option(self) -> None:
        self.change("productOptions", [{"productId": "product-general", "sourceId": "evidence"}])
        self.error("protocol.medicinal_product")

    def test_presentation_is_qualified_by_product(self) -> None:
        self.change(
            "productOptions",
            [{"productId": "product-combo", "presentationId": "missing", "sourceId": "evidence"}],
        )
        self.error("catalog.presentation_missing")

    def test_duplicate_product_substance_and_population(self) -> None:
        original = self.value()
        for field in ("productOptions", "substanceOptions", "applicability", "indications"):
            value = copy.deepcopy(original)
            entries = items(obj(value["data"])[field])
            entries.append({**obj(entries[0]), "sourceId": "other"})
            value["sources"] = [
                *items(value["sources"]),
                {"id": "other", "title": "Other evidence"},
            ]
            self.write(value)
            self.error("protocol.reference_duplicate")

    def test_synonym_population_is_not_implicitly_accepted(self) -> None:
        self.change(
            "applicability",
            [{"subject": {"profile": "life.taxon", "id": "taxon-synonym"}, "sourceId": "evidence"}],
        )
        self.error("protocol.accepted_taxon")

    def test_wrong_population_profile(self) -> None:
        self.change(
            "applicability",
            [
                {
                    "subject": {"profile": "catalog.product", "id": "product-combo"},
                    "sourceId": "evidence",
                }
            ],
        )
        self.assertFalse(self.report().valid)

    def test_condition_start_and_indication_dependency(self) -> None:
        self.change(
            "start",
            {"kind": "condition", "conditionId": "condition-example", "sourceId": "evidence"},
        )
        self.assertTrue(self.publish().valid, self.publish().to_dict())
        self.error("publication.dependency", self.publish(ids=("protocol-sequence",)))

    def test_age_start_accepts_calendar_and_elapsed_range(self) -> None:
        cases: tuple[dict[str, JSONValue], ...] = (
            {"basis": "calendar", "min": 2, "max": 8, "unit": "month"},
            {"basis": "elapsed", "min": 1.5, "unit": "h"},
        )
        for age in cases:
            self.change("start", {"kind": "age", "age": age, "sourceId": "evidence"})
            self.assertTrue(self.publish().valid, self.publish().to_dict())

    def test_age_range_contradiction(self) -> None:
        self.change(
            "start",
            {
                "kind": "age",
                "age": {"basis": "calendar", "min": 8, "max": 2, "unit": "month"},
                "sourceId": "evidence",
            },
        )
        self.error("value.interval")

    def test_interval_types_do_not_convert_calendar_to_days(self) -> None:
        cases: tuple[dict[str, JSONValue], ...] = (
            {"basis": "calendar", "value": 1, "unit": "month"},
            {"basis": "elapsed", "value": 1.25, "unit": "h"},
        )
        for period in cases:
            self.step_change("intervalToNext", period)
            self.assertTrue(self.publish().valid, self.publish().to_dict())
            self.assertEqual(obj(items(self.data()["steps"])[0])["intervalToNext"], period)

    def test_missing_unit_zero_negative_fractional_calendar_and_fixed_year(self) -> None:
        cases: tuple[dict[str, JSONValue], ...] = (
            {"basis": "calendar", "value": 1},
            {"basis": "calendar", "value": 0, "unit": "day"},
            {"basis": "elapsed", "value": -1, "unit": "h"},
            {"basis": "calendar", "value": 1.5, "unit": "month"},
            {"basis": "elapsed", "value": 1, "unit": "year"},
            {"basis": "calendar", "value": 1, "unit": "year", "daysEquivalent": 365},
        )
        for period in cases:
            self.step_change("intervalToNext", period)
            self.assertFalse(self.report().valid, str(period))

    def test_continuous_repeat_and_finite_course_duration_contradict(self) -> None:
        self.change(
            "ending", {"kind": "repeat", "fromStepId": "booster", "mode": "continuous"}, "repeat"
        )
        self.change(
            "courseDuration",
            {"period": {"basis": "calendar", "value": 1, "unit": "year"}, "sourceId": "evidence"},
            "repeat",
        )
        self.error("protocol.duration_repeat")

    def test_course_duration_is_separate_from_transition_period(self) -> None:
        self.change(
            "courseDuration",
            {"period": {"basis": "elapsed", "value": 7, "unit": "d"}, "sourceId": "evidence"},
        )
        self.assertTrue(self.publish().valid, self.publish().to_dict())

    def dosage(self) -> dict[str, JSONValue]:
        return {
            "target": {"profile": "catalog.product", "id": "product-combo"},
            "amount": {"value": 2, "unit": "mL"},
            "route": {"vocabularyId": "administration-routes", "conceptId": "route-example"},
            "sourceId": "evidence",
        }

    def test_structured_amount_has_target_and_source(self) -> None:
        self.step_change("dosages", [self.dosage()])
        self.assertTrue(self.publish().valid, self.publish().to_dict())

    def test_substance_amount_with_mass_denominator(self) -> None:
        dose = self.dosage()
        dose["target"] = {"profile": "substance.definition", "id": "substance-a"}
        dose["amount"] = {"value": 2, "unit": "mg"}
        dose["perBodyMass"] = {"value": 1, "unit": "kg"}
        self.step_change("dosages", [dose])
        self.assertTrue(self.publish().valid, self.publish().to_dict())

    def test_dose_target_must_belong_to_protocol_options(self) -> None:
        dose = self.dosage()
        dose["target"] = {"profile": "catalog.product", "id": "product-strong"}
        self.step_change("dosages", [dose])
        self.error("protocol.dosage_option")

    def test_invalid_quantity_context_and_free_formula(self) -> None:
        original = self.dosage()
        cases: tuple[tuple[str, JSONValue], ...] = (
            ("amount", {"value": 0, "unit": "mL"}),
            ("amount", {"value": 1}),
            ("perBodyMass", {"value": 1, "unit": "mL"}),
            ("formula", "weight * 10"),
        )
        for key, bad in cases:
            dose: dict[str, JSONValue] = {**original, key: bad}
            self.step_change("dosages", [dose])
            self.assertFalse(self.report().valid)

    def test_fractional_administered_quantity_is_not_package_count(self) -> None:
        dose = self.dosage()
        dose["amount"] = {"value": 1.5, "unit": "1"}
        self.step_change("dosages", [dose])
        self.assertTrue(self.publish().valid, self.publish().to_dict())

    def test_missing_dosage_route_is_authoring_only(self) -> None:
        dose = self.dosage()
        del dose["route"]
        self.step_change("dosages", [dose])
        self.assertTrue(self.report().valid)
        self.error("protocol.publication_route", self.publish())

    def test_dosage_route_axis_and_option_resolve(self) -> None:
        dose = self.dosage()
        obj(dose["route"])["conceptId"] = "missing"
        self.step_change("dosages", [dose])
        self.error("concept.missing")

    def test_route_vocabulary_must_allow_protocol_profile(self) -> None:
        self.step_change("dosages", [self.dosage()])
        p = (
            self.root
            / "knowledge-taxonomies/catalog/products/taxonomies/administration-routes/_entity.json"
        )
        value = obj(read_json(self.root, p.relative_to(self.root).as_posix()))
        obj(value["data"])["scope"] = ["catalog.product"]
        p.write_text(json.dumps(value))
        self.error("selection.scope")

    def test_reference_closure_does_not_drop_dependencies(self) -> None:
        self.error("publication.dependency", self.publish(ids=("protocol-sequence",)))

    def test_single_step_stop_and_explicit_self_repeat(self) -> None:
        self.change("steps", [items(self.data()["steps"])[-1]])
        self.assertTrue(self.publish().valid, self.publish().to_dict())
        self.step_change("intervalToNext", {"basis": "calendar", "value": 1, "unit": "month"})
        self.change("ending", {"kind": "repeat", "fromStepId": "booster", "mode": "continuous"})
        self.assertTrue(self.publish().valid, self.publish().to_dict())

    def test_patient_state_and_automatic_execution_are_unknown_fields(self) -> None:
        for field in ("petId", "appliedAt", "execute", "schedule", "sortOrder"):
            original = self.value()
            self.change(field, "not part of authoring")
            self.assertFalse(self.report().valid)
            self.write(original)

    def test_manifest_path_must_be_in_protocol_domain(self) -> None:
        (self.root / BASE / "sequence").rename(self.root / "knowledge/misplaced")
        self.error("protocol.path_root")

    def test_validation_does_not_use_network(self) -> None:
        with patch("socket.socket", side_effect=AssertionError("Network forbidden")):
            self.assertTrue(self.publish().valid, self.publish().to_dict())

    def test_optional_editorial_is_validated_when_present(self) -> None:
        value = self.value()
        value["editorial"] = {
            "documents": {
                "pt-BR": {"id": "protocol-doc", "path": "_content/pt-BR.md", "status": "draft"}
            }
        }
        self.write(value)
        folder = self.root / BASE / "sequence/_content"
        folder.mkdir()
        (folder / "pt-BR.md").write_text(
            "## [Description](#description)\n\nSynthetic content.\n\n"
            "## [Sources](#references)\n\n[Source](source:evidence)\n"
        )
        self.assertTrue(self.report().valid, self.report().to_dict())
        self.error("editorial.review", self.publish())

    def test_model_examples_use_production_cli(self) -> None:
        root = REPO / "authoring/examples/protocols/enriched"
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "vet_knowledge",
                "validate",
                "--root",
                str(root / "knowledge"),
                "--mode",
                "authoring",
            ],
            capture_output=True,
            text=True,
            check=False,
            cwd=REPO,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_repetition_count_and_mode_are_explicit(self) -> None:
        invalid: tuple[dict[str, JSONValue], ...] = (
            {"kind": "repeat", "fromStepId": "booster", "mode": "finite"},
            {"kind": "repeat", "fromStepId": "booster", "mode": "finite", "additionalCycles": 0},
            {"kind": "repeat", "fromStepId": "booster", "mode": "finite", "additionalCycles": 1.5},
            {
                "kind": "repeat",
                "fromStepId": "booster",
                "mode": "continuous",
                "additionalCycles": 2,
            },
            {"kind": "repeat", "fromStepId": "booster"},
        )
        for ending in invalid:
            self.change("ending", ending, "repeat")
            self.assertFalse(self.report().valid)

    def test_amount_without_source_is_invalid_even_in_authoring(self) -> None:
        dose = self.dosage()
        del dose["sourceId"]
        self.step_change("dosages", [dose])
        self.assertFalse(self.report().valid)

    def test_duplicate_administered_target_is_invalid(self) -> None:
        self.step_change(
            "dosages", [self.dosage(), {**self.dosage(), "amount": {"value": 4, "unit": "mL"}}]
        )
        self.error("protocol.dosage_duplicate")

    def test_product_only_option_is_valid_without_package_selection(self) -> None:
        self.change("productOptions", [{"productId": "product-combo", "sourceId": "evidence"}])
        self.assertTrue(self.publish().valid, self.publish().to_dict())

    def test_beginning_age_requires_source(self) -> None:
        self.change(
            "start", {"kind": "age", "age": {"basis": "calendar", "min": 1, "unit": "month"}}
        )
        self.assertFalse(self.report().valid)

    def test_same_step_ids_are_local_to_distinct_protocols(self) -> None:
        self.assertNotEqual(self.value()["id"], self.value("repeat")["id"])
        ids = {obj(step)["id"] for step in items(self.data()["steps"])}
        other_ids = {obj(step)["id"] for step in items(self.data("repeat")["steps"])}
        self.assertTrue(ids & other_ids)
        self.assertTrue(self.publish().valid, self.publish().to_dict())

    def test_life_age_uses_the_same_canonical_temporal_range(self) -> None:
        value: dict[str, JSONValue] = {
            "id": "animal-measurement",
            "profile": "life.entry",
            "schemaVersion": 1,
            "localizedContent": {"name": {"pt-BR": "Animal de teste"}},
            "sources": [{"id": "evidence", "title": "Medição ilustrativa"}],
            "data": {"classification": {"id": "taxon-species", "profile": "life.taxon"}},
        }
        path = "knowledge/biomedical/life/editorial/animal/_entity.json"
        (self.root / path).parent.mkdir(parents=True)
        age: dict[str, JSONValue] = {"basis": "calendar", "min": 1, "max": 3, "unit": "month"}
        obj(value["data"])["features"] = {
            "measurements": [
                {
                    "kind": "bodyMass",
                    "range": {"min": 1, "unit": "kg"},
                    "context": {"age": age},
                    "sourceId": "evidence",
                }
            ]
        }
        (self.root / path).write_text(json.dumps(value))
        self.assertTrue(self.publish().valid, self.publish().to_dict())
        age.pop("basis")
        (self.root / path).write_text(json.dumps(value))
        self.assertFalse(self.report().valid)

    def test_sources_for_start_population_options_and_duration(self) -> None:
        original = self.value()
        for field in ("applicability", "productOptions", "substanceOptions", "indications"):
            value = copy.deepcopy(original)
            obj(items(obj(value["data"])[field])[0])["sourceId"] = "missing"
            self.write(value)
            self.error("reference.source")
        self.write(original)
        self.change(
            "start",
            {"kind": "condition", "conditionId": "condition-example", "sourceId": "missing"},
        )
        self.error("reference.source")
        self.change(
            "courseDuration",
            {"period": {"basis": "elapsed", "value": 2, "unit": "d"}, "sourceId": "missing"},
        )
        self.error("reference.source")

    def test_minimal_authoring_model_has_no_invented_sequence(self) -> None:
        root = REPO / "authoring/examples/protocols/minimal"
        result = validate(root / "knowledge", Catalog(SchemaStore()))
        self.assertTrue(result.valid, result.to_dict())
        result = validate(
            root / "knowledge",
            Catalog(SchemaStore()),
            mode="publication",
            ids=("example-protocol",),
            locale="pt-BR",
        )
        self.assertFalse(result.valid)

    def test_clinical_step_role_is_optional_and_not_inferred_from_position(self) -> None:
        value = self.value()
        for step in items(obj(value["data"])["steps"]):
            obj(step).pop("kind")
        self.write(value)
        self.assertTrue(self.publish().valid, self.publish().to_dict())
        for step in items(self.data()["steps"]):
            self.assertNotIn("kind", obj(step))
