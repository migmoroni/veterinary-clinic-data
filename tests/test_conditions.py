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

from tools.io import JSONValue, read_json
from tools.model import Report
from tools.schemas import Catalog, SchemaStore
from tools.validation import validate

REPO = Path(__file__).resolve().parents[1]
BASE = "knowledge/biomedical/conditions/editorial/"
LIFE = "knowledge-taxonomies/biomedical/life/taxonomies/biological/genus/"
SNOMED = "http://snomed.info/sct"


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def items(value: JSONValue) -> list[JSONValue]:
    assert isinstance(value, list)
    return value


class ConditionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        shutil.copytree(REPO / "tests/fixtures/conditions", self.root, dirs_exist_ok=True)
        self.catalog = Catalog(SchemaStore(REPO))

    def read(self, path: str) -> dict[str, JSONValue]:
        return obj(read_json(self.root, path + "/_entity.json"))

    def write(self, path: str, value: JSONValue) -> None:
        (self.root / path / "_entity.json").write_text(json.dumps(value, ensure_ascii=False))

    def value(self, name: str = "coded") -> dict[str, JSONValue]:
        return self.read(BASE + name)

    def data(self, name: str = "coded") -> dict[str, JSONValue]:
        return obj(self.value(name)["data"])

    def change(self, field: str, value: JSONValue, name: str = "coded") -> None:
        entity = self.value(name)
        obj(entity["data"])[field] = value
        self.write(BASE + name, entity)

    def report(self) -> Report:
        return validate(self.root / "knowledge", self.catalog)

    def ids(self) -> tuple[str, ...]:
        return tuple(
            str(obj(read_json(self.root, path.relative_to(self.root).as_posix()))["id"])
            for path in sorted(self.root.rglob("_entity.json"))
        )

    def publication(self, ids: tuple[str, ...] | None = None, locale: str = "pt-BR") -> Report:
        return validate(
            self.root / "knowledge",
            self.catalog,
            mode="publication",
            ids=self.ids() if ids is None else ids,
            locale=locale,
        )

    def assert_error(self, report: Report, code: str, pointer: str | None = None) -> None:
        self.assertFalse(report.valid, report.to_dict())
        errors = [error for error in report.diagnostics if error.code == code]
        self.assertTrue(errors, report.to_dict())
        if pointer is not None:
            self.assertEqual(errors[0].pointer, pointer, report.to_dict())
        self.catalog.store.validator("contracts/knowledge/report.schema.json").validate(
            report.to_dict()
        )

    def match(self) -> dict[str, JSONValue]:
        return obj(items(self.data()["externalMatches"])[0])

    def set_match(self, match: JSONValue) -> None:
        self.change("externalMatches", [match])

    def snomed_match(self) -> dict[str, JSONValue]:
        # Números sintéticos: somente prova de sintaxe, sem atribuição clínica.
        entity = self.value()
        obj(items(entity["sources"])[1])["license"] = {
            "name": "Condições de uso fictícias",
            "url": "https://example.org/terms",
        }
        self.write(BASE + "coded", entity)
        return {
            "relation": "related",
            "identifier": {
                "system": SNOMED,
                "value": "111111",
                "version": SNOMED + "/111111/version/20261201",
                "sourceId": "coding",
            },
        }

    def test_fixtures_satisfy_schemas_before_semantic_rules(self) -> None:
        for path in self.root.rglob("_entity.json"):
            value = obj(read_json(self.root, path.relative_to(self.root).as_posix()))
            binding = self.catalog.bindings[str(value["profile"])]
            self.assertEqual(self.catalog.store.errors(binding.schema, value, str(path)), [])

    def test_uncoded_and_contextually_coded_monographs_are_valid_authoring(self) -> None:
        report = self.report()
        self.assertTrue(report.valid, report.to_dict())
        self.assertEqual(report.entities, 12)
        self.assertNotIn("externalMatches", self.data("uncoded"))
        self.assertEqual(obj(self.match()["identifier"])["value"], "0007")

    def test_minimal_draft_needs_no_external_code_source_or_classification(self) -> None:
        value = self.value("uncoded")
        value["data"] = {}
        value["localizedContent"] = {"name": {}}
        value.pop("sources")
        self.write(BASE + "uncoded", value)
        self.assertTrue(self.report().valid, self.report().to_dict())

    def test_disease_and_agent_are_distinct_referenced_entities(self) -> None:
        agent = self.read(LIFE + "agent")
        self.assertEqual(agent["profile"], "life.taxon")
        self.assertNotEqual(agent["id"], self.value()["id"])
        self.assertEqual(
            self.data()["etiologicAgents"], [{"taxonId": "agent", "sourceId": "evidence"}]
        )
        self.assertTrue(self.report().valid, self.report().to_dict())

    def test_monograph_references_multiple_relevant_taxa(self) -> None:
        self.assertEqual(len(items(self.data()["relevantTaxa"])), 2)
        self.assertTrue(self.report().valid, self.report().to_dict())

    def test_definition_and_all_claims_resolve_local_sources(self) -> None:
        original = self.value()
        for field in (
            "definitionSourceId",
            "relevantTaxa",
            "etiologicAgents",
            "causativeSubstances",
            "classifications",
            "externalMatches",
        ):
            with self.subTest(field=field):
                value = copy.deepcopy(original)
                data = obj(value["data"])
                pointer = "/data/" + field
                if field == "definitionSourceId":
                    data[field] = "missing"
                else:
                    entry = obj(items(data[field])[0])
                    if field == "externalMatches":
                        entry = obj(entry["identifier"])
                        pointer += "/0/identifier/sourceId"
                    else:
                        pointer += "/0/sourceId"
                    entry["sourceId"] = "missing"
                self.write(BASE + "coded", value)
                self.assert_error(self.report(), "reference.source", pointer)

    def test_clinical_relationships_require_evidence(self) -> None:
        original = self.value()
        for field in ("relevantTaxa", "etiologicAgents", "causativeSubstances", "classifications"):
            with self.subTest(field=field):
                self.write(BASE + "coded", original)
                entries = items(self.data()[field])
                del obj(entries[0])["sourceId"]
                self.change(field, entries)
                self.assert_error(self.report(), "schema.required")

    def test_relationship_targets_must_exist(self) -> None:
        original = self.value()
        for field, key in (
            ("relevantTaxa", "taxonId"),
            ("etiologicAgents", "taxonId"),
            ("causativeSubstances", "substanceId"),
        ):
            with self.subTest(field=field):
                self.write(BASE + "coded", original)
                self.change(field, [{key: "missing", "sourceId": "evidence"}])
                self.assert_error(self.report(), "reference.missing", f"/data/{field}/0/{key}")

    def test_condition_cannot_be_its_own_etiologic_agent(self) -> None:
        self.change("etiologicAgents", [{"taxonId": "condition-coded", "sourceId": "evidence"}])
        self.assert_error(self.report(), "reference.profile", "/data/etiologicAgents/0/taxonId")

    def test_target_groups_cannot_replace_taxa_or_substances(self) -> None:
        original = self.value()
        for field, key in (
            ("relevantTaxa", "taxonId"),
            ("etiologicAgents", "taxonId"),
            ("causativeSubstances", "substanceId"),
        ):
            with self.subTest(field=field):
                self.write(BASE + "coded", original)
                self.change(field, [{key: "targets", "sourceId": "evidence"}])
                self.assert_error(self.report(), "reference.profile")

    def test_synonym_is_not_silently_resolved_as_relevant_or_causal_taxon(self) -> None:
        original = self.value()
        for field in ("relevantTaxa", "etiologicAgents"):
            with self.subTest(field=field):
                self.write(BASE + "coded", original)
                self.change(field, [{"taxonId": "synonym", "sourceId": "evidence"}])
                self.assert_error(
                    self.report(), "condition.accepted_taxon", f"/data/{field}/0/taxonId"
                )

    def test_duplicate_clinical_target_with_different_sources_is_rejected(self) -> None:
        original = self.value()
        for field, key, target in (
            ("relevantTaxa", "taxonId", "host-one"),
            ("etiologicAgents", "taxonId", "agent"),
            ("causativeSubstances", "substanceId", "substance-example"),
        ):
            with self.subTest(field=field):
                self.write(BASE + "coded", original)
                self.change(
                    field,
                    [{key: target, "sourceId": "evidence"}, {key: target, "sourceId": "coding"}],
                )
                self.assert_error(self.report(), "condition.relationship_duplicate")

    def test_taxon_can_have_two_different_roles_without_an_inferred_inverse(self) -> None:
        self.change("relevantTaxa", [{"taxonId": "agent", "sourceId": "evidence"}])
        self.assertTrue(self.report().valid, self.report().to_dict())
        self.assertNotIn("conditions", obj(self.read(LIFE + "agent")["data"]))

    def test_patient_and_occurrence_fields_are_outside_monograph(self) -> None:
        original = self.value()
        for field in (
            "patientId",
            "subject",
            "encounter",
            "onsetDateTime",
            "clinicalStatus",
            "verificationStatus",
            "dose",
            "prescription",
        ):
            with self.subTest(field=field):
                self.write(BASE + "coded", original)
                self.change(field, "out-of-context")
                self.assert_error(self.report(), "schema.additional_properties", "/data")

    def test_code_requires_system_version_and_source(self) -> None:
        original = self.match()
        for field in ("system", "version", "sourceId"):
            with self.subTest(field=field):
                match = copy.deepcopy(original)
                del obj(match["identifier"])[field]
                self.set_match(match)
                self.assert_error(self.report(), "schema.required")

    def test_match_requires_explicit_equivalence_relation(self) -> None:
        match = self.match()
        del match["relation"]
        self.set_match(match)
        self.assert_error(self.report(), "schema.required")

    def test_unknown_equivalence_relation_is_rejected(self) -> None:
        match = self.match()
        match["relation"] = "equivalent-maybe"
        self.set_match(match)
        self.assert_error(self.report(), "schema.enum")

    def test_exact_close_broader_narrower_and_related_remain_distinct(self) -> None:
        for relation in ("exact", "close", "broader", "narrower", "related"):
            with self.subTest(relation=relation):
                match = self.match()
                match["relation"] = relation
                self.set_match(match)
                self.assertTrue(self.report().valid, self.report().to_dict())
                self.assertEqual(self.match()["relation"], relation)

    def test_same_external_target_cannot_claim_conflicting_relations(self) -> None:
        match = self.match()
        other = copy.deepcopy(match)
        other["relation"] = "broader"
        obj(other["identifier"])["sourceId"] = "evidence"
        self.change("externalMatches", [match, other])
        self.assert_error(self.report(), "condition.match_duplicate")

    def test_snomed_uses_explicit_edition_and_recorded_terms(self) -> None:
        self.set_match(self.snomed_match())
        self.assertTrue(self.report().valid, self.report().to_dict())

    def test_snomed_rejects_date_without_module_and_invalid_code_syntax(self) -> None:
        original = self.snomed_match()
        cases: tuple[tuple[str, str], ...] = (
            ("version", "20261201"),
            ("version", SNOMED + "/111111"),
            ("value", "011111"),
            ("value", "ABC"),
            ("value", "111111:222222=333333"),
        )
        for field, text in cases:
            with self.subTest(field=field, text=text):
                match = copy.deepcopy(original)
                obj(match["identifier"])[field] = text
                self.set_match(match)
                self.assert_error(self.report(), "schema.pattern")

    def test_snomed_rejects_whitespace_in_code_and_version(self) -> None:
        original = self.snomed_match()
        for field in ("value", "version"):
            for suffix in ("\n", "\r\n", " "):
                with self.subTest(field=field, suffix=repr(suffix)):
                    match = copy.deepcopy(original)
                    identifier = obj(match["identifier"])
                    identifier[field] = str(identifier[field]) + suffix
                    self.set_match(match)
                    report = self.report()
                    self.assertFalse(report.valid, report.to_dict())
                    self.assertTrue(
                        any(error.code.startswith("schema.") for error in report.diagnostics),
                        report.to_dict(),
                    )

    def test_snomed_edition_date_must_exist(self) -> None:
        match = self.snomed_match()
        obj(match["identifier"])["version"] = SNOMED + "/111111/version/20260230"
        self.set_match(match)
        self.assert_error(self.report(), "condition.coding_date")

    def test_snomed_requires_origin_and_license_urls(self) -> None:
        self.set_match(self.snomed_match())
        original = self.value()
        for field in ("url", "license", "license-url"):
            with self.subTest(field=field):
                value = copy.deepcopy(original)
                source = obj(items(value["sources"])[1])
                if field == "license-url":
                    del obj(source["license"])["url"]
                else:
                    del source[field]
                self.write(BASE + "coded", value)
                self.assert_error(self.report(), "condition.coding_terms")

    def test_snomed_cannot_bypass_relation_in_envelope_identifier(self) -> None:
        value = self.value()
        value["identifiers"] = [obj(self.snomed_match()["identifier"])]
        self.write(BASE + "coded", value)
        self.assert_error(self.report(), "schema.not")

    def test_own_identifiers_require_source_without_becoming_external_matches(self) -> None:
        value = self.value("uncoded")
        value["identifiers"] = [
            {"system": "urn:example:monographs", "value": "001", "sourceId": "evidence"}
        ]
        self.write(BASE + "uncoded", value)
        self.assertTrue(self.report().valid, self.report().to_dict())
        self.assertNotIn("externalMatches", self.data("uncoded"))
        del obj(items(value["identifiers"])[0])["sourceId"]
        self.write(BASE + "uncoded", value)
        self.assert_error(self.report(), "schema.required")

    def test_category_uses_exactly_one_concept_on_its_axis(self) -> None:
        for concepts, code in (
            ([], "schema.min_items"),
            (["example-type", "another"], "schema.max_items"),
            (["missing"], "concept.missing"),
        ):
            with self.subTest(concepts=concepts):
                self.change(
                    "categories", {"vocabularyId": "condition-types", "conceptIds": list(concepts)}
                )
                self.assert_error(self.report(), code)
        self.change(
            "categories",
            {"vocabularyId": "condition-classifications", "conceptIds": ["example-assessment"]},
        )
        self.assert_error(self.report(), "schema.const")

    def test_vocabulary_scope_is_enforced(self) -> None:
        path = "knowledge-taxonomies/biomedical/conditions/taxonomies/types"
        value = self.read(path)
        obj(value["data"])["scope"] = ["life.taxon"]
        self.write(path, value)
        self.assert_error(self.report(), "selection.scope")

    def test_general_classification_requires_explicit_general_context(self) -> None:
        classifications = items(self.data()["classifications"])
        obj(classifications[0])["context"] = {"scope": "general"}
        self.change("classifications", classifications)
        self.assertTrue(self.report().valid, self.report().to_dict())
        del obj(classifications[0])["context"]
        self.change("classifications", classifications)
        self.assert_error(self.report(), "schema.required")

    def test_jurisdiction_requires_place_ids_and_a_full_valid_date(self) -> None:
        original = items(self.data()["classifications"])
        cases: tuple[dict[str, JSONValue], ...] = (
            {"scope": "jurisdiction", "placeIds": ["place-br"]},
            {"scope": "jurisdiction", "asOf": "2026-12-01"},
            {"scope": "jurisdiction", "placeIds": [], "asOf": "2026-12-01"},
            {"scope": "jurisdiction", "placeIds": ["place-br"], "asOf": "2026"},
            {"scope": "jurisdiction", "placeIds": ["place-br"], "asOf": "2026-02-30"},
        )
        for context in cases:
            with self.subTest(context=context):
                classifications = copy.deepcopy(original)
                obj(classifications[0])["context"] = context
                self.change("classifications", classifications)
                self.assert_error(self.report(), "schema.one_of")

    def test_jurisdiction_place_reference_is_typed_and_resolved(self) -> None:
        for target, code in (("missing", "reference.missing"), ("host-one", "reference.profile")):
            with self.subTest(target=target):
                classifications = items(self.data()["classifications"])
                obj(obj(classifications[0])["context"])["placeIds"] = [target]
                self.change("classifications", classifications)
                self.assert_error(self.report(), code, "/data/classifications/0/context/placeIds/0")

    def test_classification_axis_and_concepts_are_checked(self) -> None:
        for vocab, concept, code in (
            ("condition-types", "example-type", "schema.const"),
            ("condition-classifications", "missing", "concept.missing"),
        ):
            with self.subTest(vocab=vocab, concept=concept):
                entries = items(self.data()["classifications"])
                obj(entries[0])["selection"] = {"vocabularyId": vocab, "conceptIds": [concept]}
                self.change("classifications", entries)
                self.assert_error(self.report(), code)

    def test_duplicate_classification_claim_does_not_hide_in_different_sources(self) -> None:
        entries = items(self.data()["classifications"])
        extra = copy.deepcopy(obj(entries[0]))
        extra["sourceId"] = "coding"
        self.change("classifications", [entries[0], extra])
        self.assert_error(self.report(), "condition.classification_duplicate")

    def test_overlapping_concepts_in_classification_claims_are_rejected(self) -> None:
        path = "knowledge-taxonomies/biomedical/conditions/taxonomies/classifications"
        vocabulary = self.read(path)
        concepts = items(obj(vocabulary["data"])["concepts"])
        extra_concept = copy.deepcopy(obj(concepts[0]))
        extra_concept["id"] = "another-assessment"
        concepts.append(extra_concept)
        self.write(path, vocabulary)
        entries = items(self.data()["classifications"])
        extra_claim = copy.deepcopy(obj(entries[0]))
        extra_claim["sourceId"] = "coding"
        obj(obj(entries[0])["selection"])["conceptIds"] = [
            "example-assessment",
            "another-assessment",
        ]
        self.change("classifications", [entries[0], extra_claim])
        self.assert_error(self.report(), "condition.classification_duplicate")

    def test_distinct_classification_dates_remain_distinct_assertions(self) -> None:
        entries = items(self.data()["classifications"])
        extra = copy.deepcopy(obj(entries[0]))
        obj(extra["context"])["asOf"] = "2026-11-01"
        self.change("classifications", [entries[0], extra])
        self.assertTrue(self.report().valid, self.report().to_dict())

    def test_reordering_places_cannot_hide_duplicate_classification(self) -> None:
        place = self.read("knowledge/geo/places/editorial/br")
        place["id"] = "place-us"
        obj(items(place["identifiers"])[0])["value"] = "US"
        destination = self.root / "knowledge/geo/places/editorial/us"
        destination.mkdir()
        self.write("knowledge/geo/places/editorial/us", place)
        entries = items(self.data()["classifications"])
        obj(obj(entries[0])["context"])["placeIds"] = ["place-br", "place-us"]
        extra = copy.deepcopy(obj(entries[0]))
        obj(extra["context"])["placeIds"] = ["place-us", "place-br"]
        self.change("classifications", [entries[0], extra])
        self.assert_error(self.report(), "condition.classification_duplicate")

    def test_publication_requires_definition_source_independently_of_editorial(self) -> None:
        entity = self.value("uncoded")
        del obj(entity["data"])["definitionSourceId"]
        self.write(BASE + "uncoded", entity)
        self.assertTrue(self.report().valid, self.report().to_dict())
        report = self.publication()
        self.assert_error(report, "condition.publication_source")
        self.assert_error(report, "condition.publication_editorial")

    def test_metadata_alone_cannot_approve_editorial_publication(self) -> None:
        report = self.publication()
        self.assert_error(report, "condition.publication_editorial")
        self.assertEqual(
            sum(error.code == "condition.publication_editorial" for error in report.diagnostics), 2
        )
        self.assertFalse(
            any(error.code == "condition.publication_source" for error in report.diagnostics)
        )

    def test_editorial_guard_applies_only_to_selected_monographs(self) -> None:
        ids = tuple(value for value in self.ids() if not value.startswith("condition-"))
        report = self.publication(ids)
        self.assertTrue(report.valid, report.to_dict())

    def test_publication_requires_taxa_substance_vocabulary_and_place_selection(self) -> None:
        report = self.publication(("condition-coded",))
        self.assert_error(report, "publication.dependency")
        missing = {
            error.related_id
            for error in report.diagnostics
            if error.code == "publication.dependency"
        }
        self.assertTrue(
            {
                "agent",
                "host-one",
                "host-two",
                "substance-example",
                "condition-types",
                "condition-classifications",
                "place-br",
            }
            <= missing
        )

    def test_missing_locale_is_reported_without_name_fallback(self) -> None:
        report = self.publication(locale="fr-FR")
        self.assert_error(report, "publication.translation")
        self.assertTrue(
            any(
                error.related_id == "condition-coded"
                and error.pointer == "/localizedContent/name/fr-FR"
                for error in report.diagnostics
            )
        )

    def test_undeclared_editorial_document_cannot_bypass_publication(self) -> None:
        content = self.root / BASE / "coded/_content"
        content.mkdir()
        (content / "pt-BR.md").write_text("# Descrição\n\nTexto fictício.\n")
        self.assert_error(self.report(), "path.unregistered")
        self.assert_error(self.publication(), "condition.publication_editorial")

    def test_names_and_paths_do_not_define_identity(self) -> None:
        entity = self.value()
        entity["localizedContent"] = self.value("uncoded")["localizedContent"]
        self.write(BASE + "coded", entity)
        destination = self.root / BASE / "organizational/renamed"
        destination.parent.mkdir()
        shutil.move(self.root / BASE / "coded", destination)
        self.assertTrue(self.report().valid, self.report().to_dict())
        self.assertEqual(self.read(BASE + "organizational/renamed")["id"], "condition-coded")
        shutil.move(destination, self.root / "knowledge/outside")
        self.assert_error(self.report(), "condition.path_root")

    def test_validation_never_contacts_terminology_or_external_sources(self) -> None:
        with patch.object(
            socket.socket, "connect", side_effect=AssertionError("network forbidden")
        ):
            report = self.report()
        self.assertTrue(report.valid, report.to_dict())

    def test_models_validate_with_production_cli(self) -> None:
        for name in ("minimal", "enriched"):
            with self.subTest(name=name):
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "tools.cli",
                        "--root",
                        str(REPO / "authoring/examples/conditions" / name / "knowledge"),
                        "--mode",
                        "authoring",
                    ],
                    cwd=REPO,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertTrue(json.loads(result.stdout)["valid"])


if __name__ == "__main__":
    unittest.main()
