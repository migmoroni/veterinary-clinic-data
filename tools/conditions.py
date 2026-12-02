from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import PurePosixPath

from tools.io import Diagnostic, JSONValue
from tools.life import LifeNode
from tools.model import Facts, Inspector, Reference, Selection
from tools.shared import selection_facts

PROFILE = "condition.monograph"
ROOT = PurePosixPath("biomedical/conditions/editorial")
SNOMED = "http://snomed.info/sct"
CLINICAL_FIELDS = (
    ("relevantTaxa", "taxonId", "life.taxon"),
    ("etiologicAgents", "taxonId", "life.taxon"),
    ("causativeSubstances", "substanceId", "substance.definition"),
)


def _object(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def _text(value: JSONValue) -> str:
    assert isinstance(value, str)
    return value


def _items(value: JSONValue) -> list[dict[str, JSONValue]]:
    assert isinstance(value, list)
    return [_object(item) for item in value]


def _strings(value: JSONValue) -> tuple[str, ...]:
    assert isinstance(value, list)
    return tuple(_text(item) for item in value)


def inspect_condition(value: dict[str, JSONValue]) -> Facts:
    data = _object(value["data"])
    sources = {_text(item["id"]): item for item in _items(value.get("sources", []))}
    errors: list[tuple[str, str, str]] = []
    references: list[Reference] = []
    selections: list[Selection] = []

    def source(item: dict[str, JSONValue], field: str, pointer: str) -> None:
        if _text(item[field]) not in sources:
            errors.append(
                (
                    "reference.source",
                    pointer + "/" + field,
                    "Fonte local não encontrada: " + _text(item[field]),
                )
            )

    def selection(value: JSONValue, pointer: str) -> None:
        facts = selection_facts(value, pointer)
        references.extend(facts.references)
        selections.extend(facts.selections)

    if "definitionSourceId" in data:
        source(data, "definitionSourceId", "/data")
    if "categories" in data:
        selection(data["categories"], "/data/categories")
    for field, target_field, profile in CLINICAL_FIELDS:
        seen_targets: set[str] = set()
        for index, item in enumerate(_items(data.get(field, []))):
            pointer = f"/data/{field}/{index}"
            target = _text(item[target_field])
            references.append(Reference(pointer + "/" + target_field, target, profile))
            source(item, "sourceId", pointer)
            if target in seen_targets:
                errors.append(
                    (
                        "condition.relationship_duplicate",
                        pointer + "/" + target_field,
                        "Mesmo destino repetido no mesmo papel clínico",
                    )
                )
            seen_targets.add(target)
    seen_claims: set[tuple[str, str, str, tuple[str, ...], str]] = set()
    for index, claim in enumerate(_items(data.get("classifications", []))):
        pointer = f"/data/classifications/{index}"
        source(claim, "sourceId", pointer)
        selection(claim["selection"], pointer + "/selection")
        context = _object(claim["context"])
        places = _strings(context.get("placeIds", []))
        for position, place in enumerate(places):
            references.append(
                Reference(pointer + f"/context/placeIds/{position}", place, "geo.place")
            )
        selected = _object(claim["selection"])
        scope = _text(context["scope"])
        context_places = tuple(sorted(places))
        as_of = _text(context.get("asOf", ""))
        for concept in _strings(selected["conceptIds"]):
            key = (
                _text(selected["vocabularyId"]),
                concept,
                scope,
                context_places,
                as_of,
            )
            if key in seen_claims:
                errors.append(
                    (
                        "condition.classification_duplicate",
                        pointer,
                        "Conceito repetido no mesmo contexto de classificação",
                    )
                )
            seen_claims.add(key)
    seen_matches: set[tuple[str, str, str]] = set()
    for index, match in enumerate(_items(data.get("externalMatches", []))):
        identifier = _object(match["identifier"])
        pointer = f"/data/externalMatches/{index}/identifier"
        source(identifier, "sourceId", pointer)
        system, code, version = (
            _text(identifier["system"]),
            _text(identifier["value"]),
            _text(identifier["version"]),
        )
        if (system, code, version) in seen_matches:
            errors.append(
                ("condition.match_duplicate", pointer, "Alvo externo repetido na mesma edição")
            )
        seen_matches.add((system, code, version))
        if system == SNOMED:
            stamp = version.rsplit("/", 1)[1]
            try:
                date(int(stamp[:4]), int(stamp[4:6]), int(stamp[6:]))
            except ValueError:
                errors.append(
                    ("condition.coding_date", pointer + "/version", "Data da edição não existe")
                )
            coding_source = sources.get(_text(identifier["sourceId"]))
            if coding_source is not None:
                license = coding_source.get("license")
                if (
                    "url" not in coding_source
                    or not isinstance(license, dict)
                    or "url" not in license
                ):
                    errors.append(
                        (
                            "condition.coding_terms",
                            pointer + "/sourceId",
                            "SNOMED/VetSCT exige fonte com URL de origem e licença com nome e URL",
                        )
                    )
    return Facts(tuple(references), tuple(errors), tuple(selections))


INSPECTORS: Mapping[str, Inspector] = {PROFILE: inspect_condition}


@dataclass(frozen=True)
class Condition:
    file: str
    definition_source: bool
    taxa: tuple[tuple[str, str], ...]


class ConditionIndex:
    def __init__(self) -> None:
        self.nodes: dict[str, Condition] = {}

    def collect(self, value: dict[str, JSONValue], filename: str) -> None:
        if value["profile"] != PROFILE:
            return
        data = _object(value["data"])
        taxa = tuple(
            (_text(item["taxonId"]), f"/data/{field}/{index}/taxonId")
            for field in ("relevantTaxa", "etiologicAgents")
            for index, item in enumerate(_items(data.get(field, [])))
        )
        self.nodes[_text(value["id"])] = Condition(filename, "definitionSourceId" in data, taxa)

    def errors(
        self, taxa: Mapping[str, LifeNode], *, mode: str, selected: set[str]
    ) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        for identifier, condition in self.nodes.items():
            folder = PurePosixPath(condition.file).parent
            if folder == ROOT or not folder.is_relative_to(ROOT):
                errors.append(
                    Diagnostic(
                        "condition.path_root",
                        condition.file,
                        "/profile",
                        "Monografia deve ocupar pasta própria dentro de " + str(ROOT),
                        related_id=identifier,
                    )
                )
            for taxon_id, pointer in condition.taxa:
                taxon = taxa.get(taxon_id)
                if (
                    taxon is not None
                    and taxon.profile == "life.taxon"
                    and taxon.status != "accepted"
                ):
                    errors.append(
                        Diagnostic(
                            "condition.accepted_taxon",
                            condition.file,
                            pointer,
                            "Relação clínica exige táxon aceito explicitamente referenciado",
                            related_id=taxon_id,
                        )
                    )
            if mode == "publication" and identifier in selected:
                if not condition.definition_source:
                    errors.append(
                        Diagnostic(
                            "condition.publication_source",
                            condition.file,
                            "/data/definitionSourceId",
                            "Publicação exige fonte local da definição",
                            related_id=identifier,
                        )
                    )
                errors.append(
                    Diagnostic(
                        "condition.publication_editorial",
                        condition.file,
                        "/editorial",
                        "Publicação exige documento com descrição e referências no locale; "
                        "verificação editorial pertence à fase 07",
                        related_id=identifier,
                    )
                )
        return errors
