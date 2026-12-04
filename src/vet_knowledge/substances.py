from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import PurePosixPath

from vet_knowledge.io import Diagnostic, JSONValue
from vet_knowledge.model import Facts, Inspector, Reference
from vet_knowledge.sources import domain_path
from vet_knowledge.taxonomies import CHEBI as CHEBI_CLASS
from vet_knowledge.taxonomies import MESH as MESH_CLASS

CAS = "https://www.cas.org/cas-data/cas-registry"
CHEBI = "https://www.ebi.ac.uk/chebi"
ROOT = PurePosixPath("biomedical/substance/editorial")
PROFILE = "substance.definition"


def _object(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def _text(value: JSONValue) -> str:
    assert isinstance(value, str)
    return value


def _items(value: JSONValue) -> list[dict[str, JSONValue]]:
    assert isinstance(value, list)
    return [_object(item) for item in value]


def _identifier_key(value: dict[str, JSONValue]) -> tuple[str, str]:
    return _text(value["system"]), _text(value["value"])


def inspect_substance(value: dict[str, JSONValue]) -> Facts:
    data = _object(value["data"])
    identifier = _text(value["id"])
    errors: list[tuple[str, str, str]] = []
    references: list[Reference] = []
    source_ids = {_text(source["id"]) for source in _items(value.get("sources", []))}

    def source(item: dict[str, JSONValue], field: str, pointer: str) -> None:
        if _text(item[field]) not in source_ids:
            errors.append(
                (
                    "reference.source",
                    pointer + "/" + field,
                    "Fonte local não encontrada: " + _text(item[field]),
                )
            )

    def checksum(item: dict[str, JSONValue], pointer: str) -> None:
        if item["system"] == CAS:
            digits = _text(item["value"]).replace("-", "")
            expected = (
                sum(
                    position * int(digit) for position, digit in enumerate(reversed(digits[:-1]), 1)
                )
                % 10
            )
            if expected != int(digits[-1]):
                errors.append(
                    (
                        "substance.cas_checksum",
                        pointer + "/value",
                        "Dígito verificador CAS inválido",
                    )
                )

    if "definitionSourceId" in data:
        source(data, "definitionSourceId", "/data")
    seen_names: set[tuple[str, str, str]] = set()
    dcb_codes: set[str] = set()
    for index, name in enumerate(_items(data.get("names", []))):
        pointer = f"/data/names/{index}"
        source(name, "sourceId", pointer)
        key = (_text(name["system"]), _text(name["language"]), _text(name["text"]))
        code = _text(name["code"]) if "code" in name else None
        if key in seen_names or (code is not None and code in dcb_codes):
            errors.append(
                ("substance.name_duplicate", pointer, "Denominação contextualizada repetida")
            )
        seen_names.add(key)
        if code is not None:
            dcb_codes.add(code)
    for index, item in enumerate(_items(value.get("identifiers", []))):
        checksum(item, f"/identifiers/{index}")
    seen_matches: set[tuple[str, str]] = set()
    for index, match in enumerate(_items(data.get("externalMatches", []))):
        item = _object(match["identifier"])
        pointer = f"/data/externalMatches/{index}/identifier"
        source(item, "sourceId", pointer)
        checksum(item, pointer)
        match_key = _identifier_key(item)
        if match_key in seen_matches:
            errors.append(("substance.match_duplicate", pointer, "Alvo externo repetido"))
        seen_matches.add(match_key)
    seen_classes: set[tuple[str, ...]] = set()
    for index, item in enumerate(_items(data.get("classifications", []))):
        pointer = f"/data/classifications/{index}"
        source(item, "sourceId", pointer)
        class_key: tuple[str, ...]
        if "conceptId" in item:
            relation = _text(item["relation"])
            target = _text(item["conceptId"])
            references.append(
                Reference(
                    pointer + "/conceptId",
                    target,
                    MESH_CLASS if relation == "classifiedAs" else CHEBI_CLASS,
                )
            )
            class_key = (target, relation)
        else:
            class_key = (_text(item["system"]), _text(item["code"]), _text(item["version"]))
        if class_key in seen_classes:
            errors.append(
                (
                    "substance.classification_duplicate",
                    pointer,
                    "Classificação repetida para o mesmo conceito e relação",
                )
            )
        seen_classes.add(class_key)
    seen_relations: set[tuple[str, str]] = set()
    for index, item in enumerate(_items(data.get("relationships", []))):
        pointer = f"/data/relationships/{index}"
        source(item, "sourceId", pointer)
        kind, target = _text(item["type"]), _text(item["substanceId"])
        references.append(Reference(pointer + "/substanceId", target, PROFILE))
        if (kind, target) in seen_relations:
            errors.append(
                (
                    "substance.relationship_duplicate",
                    pointer,
                    "Relação repetida para o mesmo destino",
                )
            )
        seen_relations.add((kind, target))
        if target == identifier:
            errors.append(
                (
                    "substance.self_reference",
                    pointer + "/substanceId",
                    "Substância não pode referenciar a si nesta relação",
                )
            )
        if kind == "hasComponent" and data.get("compositionKind") != "mixture":
            errors.append(
                (
                    "substance.mixture",
                    "/data/compositionKind",
                    "hasComponent exige compositionKind mixture",
                )
            )
        if kind in ("saltOf", "hydrateOf") and data.get("nature") not in (None, "chemical"):
            errors.append(
                (
                    "substance.relationship_nature",
                    pointer + "/type",
                    "Relação sal/hidrato requer origem chemical",
                )
            )
    return Facts(tuple(references), tuple(errors))


INSPECTORS: Mapping[str, Inspector] = {PROFILE: inspect_substance}


@dataclass(frozen=True)
class Relation:
    kind: str
    target: str
    pointer: str


@dataclass(frozen=True)
class Substance:
    file: str
    nature: str | None
    definition_source: bool
    relationships: tuple[Relation, ...]
    identifiers: tuple[tuple[str, str, str], ...]


class SubstanceIndex:
    def __init__(self) -> None:
        self.nodes: dict[str, Substance] = {}

    def collect(self, value: dict[str, JSONValue], filename: str) -> None:
        if value["profile"] != PROFILE:
            return
        data = _object(value["data"])
        relationships = tuple(
            Relation(
                _text(item["type"]),
                _text(item["substanceId"]),
                f"/data/relationships/{index}/substanceId",
            )
            for index, item in enumerate(_items(data.get("relationships", [])))
        )
        identifiers = tuple(
            (*_identifier_key(item), f"/identifiers/{index}/value")
            for index, item in enumerate(_items(value.get("identifiers", [])))
            if item["system"] in (CAS, CHEBI)
        )
        self.nodes[_text(value["id"])] = Substance(
            filename,
            _text(data["nature"]) if "nature" in data else None,
            "definitionSourceId" in data,
            relationships,
            identifiers,
        )

    def errors(self, *, mode: str, selected: set[str]) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        owners: dict[tuple[str, str], str] = {}
        for identifier, node in self.nodes.items():
            folder = domain_path(node.file).parent
            if folder == ROOT or not folder.is_relative_to(ROOT):
                errors.append(
                    Diagnostic(
                        "substance.path_root",
                        node.file,
                        "/profile",
                        "Substância deve ocupar pasta própria dentro de " + str(ROOT),
                        related_id=identifier,
                    )
                )
            if mode == "publication" and identifier in selected and node.nature is None:
                errors.append(
                    Diagnostic(
                        "substance.publication_nature",
                        node.file,
                        "/data/nature",
                        "Publicação exige natureza da substância",
                        related_id=identifier,
                    )
                )
            if mode == "publication" and identifier in selected and not node.definition_source:
                errors.append(
                    Diagnostic(
                        "substance.publication_source",
                        node.file,
                        "/data/definitionSourceId",
                        "Publicação exige fonte local da definição",
                        related_id=identifier,
                    )
                )
            for system, code, pointer in node.identifiers:
                owner = owners.get((system, code))
                if owner is not None and owner != identifier:
                    errors.append(
                        Diagnostic(
                            "substance.identifier_collision",
                            node.file,
                            pointer,
                            "Identificador também reivindicado em " + self.nodes[owner].file,
                            related_id=owner,
                        )
                    )
                else:
                    owners[(system, code)] = identifier
            for relation in node.relationships:
                target = self.nodes.get(relation.target)
                if (
                    target is not None
                    and relation.kind in ("saltOf", "hydrateOf")
                    and target.nature is not None
                    and target.nature != "chemical"
                ):
                    errors.append(
                        Diagnostic(
                            "substance.relationship_nature",
                            node.file,
                            relation.pointer,
                            "Destino de sal/hidrato deve ter natureza chemical",
                            related_id=relation.target,
                        )
                    )
        errors.extend(self._cycle_errors())
        return errors

    def _cycle_errors(self) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        state: dict[str, int] = {}
        for identifier in self.nodes:
            if identifier in state:
                continue
            state[identifier] = 1
            stack: list[tuple[str, Iterator[Relation]]] = [
                (identifier, iter(self.nodes[identifier].relationships))
            ]
            while stack:
                owner, relations = stack[-1]
                relation = next(relations, None)
                if relation is None:
                    state[owner] = 2
                    stack.pop()
                elif relation.target in self.nodes:
                    if state.get(relation.target) == 1:
                        errors.append(
                            Diagnostic(
                                "substance.cycle",
                                self.nodes[owner].file,
                                relation.pointer,
                                "Ciclo entre relações de substâncias",
                                related_id=relation.target,
                            )
                        )
                    elif relation.target not in state:
                        state[relation.target] = 1
                        stack.append(
                            (relation.target, iter(self.nodes[relation.target].relationships))
                        )
        return errors
