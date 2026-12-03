from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import PurePosixPath

from tools.io import Diagnostic, JSONValue
from tools.model import Entity, Facts, Inspector, Reference, Selection
from tools.shared import origin_references, selection_facts
from tools.values import interval_errors

LIFE_ROOT = PurePosixPath("biomedical/life/editorial")
RANKS = (
    "domain",
    "kingdom",
    "phylum",
    "class",
    "order",
    "superfamily",
    "family",
    "subfamily",
    "tribe",
    "genus",
    "subgenus",
    "species",
    "subspecies",
    "varietas",
    "forma",
)


def _object(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def _text(value: JSONValue) -> str:
    assert isinstance(value, str)
    return value


def _optional_text(value: JSONValue) -> str | None:
    assert value is None or isinstance(value, str)
    return value


def inspect_life(value: dict[str, JSONValue]) -> Facts:
    profile = _text(value["profile"])
    data = _object(value["data"])
    errors: list[tuple[str, str, str]] = []
    references: list[Reference] = []
    selections: list[Selection] = []
    source_ids = {_text(_object(source)["id"]) for source in _sources(value)}

    def source(identifier: JSONValue, pointer: str) -> None:
        if _text(identifier) not in source_ids:
            errors.append(
                ("reference.source", pointer, "Fonte local não encontrada: " + _text(identifier))
            )

    fields = (
        (("parentNameUsageID", "life.taxon"), ("acceptedNameUsageID", "life.taxon"))
        if profile == "life.taxon"
        else (
            ("taxonId", "life.taxon"),
            ("parentBreedId", "life.breed"),
            ("parentGroupId", "life.group"),
        )
    )
    for field, target_profile in fields:
        if field in data:
            references.append(Reference("/data/" + field, _text(data[field]), target_profile))
    if profile == "life.taxon":
        if "nameAccordingToSourceId" in data:
            source(data["nameAccordingToSourceId"], "/data/nameAccordingToSourceId")
        matches = data.get("externalMatches", [])
        assert isinstance(matches, list)
        seen: set[tuple[str, str, str | None]] = set()
        for index, match in enumerate(matches):
            identifier = _object(_object(match)["identifier"])
            pointer = f"/data/externalMatches/{index}/identifier"
            source(identifier["sourceId"], pointer + "/sourceId")
            key = (
                _text(identifier["system"]),
                _text(identifier["value"]),
                _optional_text(identifier.get("version")),
            )
            if key in seen:
                errors.append(("life.match_duplicate", pointer, "Correspondência externa repetida"))
            seen.add(key)
    if "features" in data:
        features = _object(data["features"])
        if "origin" in features:
            references.extend(origin_references(features["origin"], "/data/features/origin"))
        if "size" in features:
            facts = selection_facts(features["size"], "/data/features/size")
            references.extend(facts.references)
            selections.extend(facts.selections)
        measures = features.get("measurements", [])
        assert isinstance(measures, list)
        for index, measure in enumerate(measures):
            item = _object(measure)
            pointer = f"/data/features/measurements/{index}"
            source(item["sourceId"], pointer + "/sourceId")
            errors.extend(interval_errors(_object(item["range"]), pointer + "/range"))
            context = _object(item.get("context", {}))
            if "age" in context:
                errors.extend(interval_errors(_object(context["age"]), pointer + "/context/age"))
    return Facts(tuple(references), tuple(errors), tuple(selections))


def _sources(value: dict[str, JSONValue]) -> list[JSONValue]:
    sources = value.get("sources", [])
    assert isinstance(sources, list)
    return sources


INSPECTORS: Mapping[str, Inspector] = {
    "life.taxon": inspect_life,
    "life.breed": inspect_life,
    "life.group": inspect_life,
}


@dataclass(frozen=True)
class LifeNode:
    profile: str
    file: str
    parent_id: str | None
    parent_pointer: str
    taxon_id: str | None
    status: str | None
    rank: str | None
    fields: frozenset[str]


class LifeIndex:
    def __init__(self) -> None:
        self.nodes: dict[str, LifeNode] = {}

    def collect(self, value: dict[str, JSONValue], filename: str) -> None:
        profile = _text(value["profile"])
        if profile not in INSPECTORS:
            return
        data = _object(value["data"])
        if profile == "life.taxon":
            field = (
                "acceptedNameUsageID"
                if data.get("taxonomicStatus") == "synonym"
                else "parentNameUsageID"
            )
            taxon_id = None
        else:
            parent_field = "parentBreedId" if profile == "life.breed" else "parentGroupId"
            field = parent_field if parent_field in data else "taxonId"
            taxon_id = _text(data["taxonId"])
        self.nodes[_text(value["id"])] = LifeNode(
            profile,
            filename,
            _optional_text(data.get(field)),
            "/data/" + field,
            taxon_id,
            _optional_text(data.get("taxonomicStatus")),
            _optional_text(data.get("taxonRank")),
            frozenset(data),
        )

    def errors(
        self, entities: Mapping[str, Entity], *, mode: str, selected: set[str]
    ) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        folders = {
            PurePosixPath(entity.file).parent: identifier for identifier, entity in entities.items()
        }
        for identifier, node in self.nodes.items():
            errors.extend(self._path_errors(node, folders, entities))
            if node.profile == "life.taxon":
                if mode == "publication" and identifier in selected:
                    required = {
                        "scientificName",
                        "taxonRank",
                        "taxonomicStatus",
                        "nameAccordingToSourceId",
                    }
                    for field in sorted(required - node.fields):
                        errors.append(
                            Diagnostic(
                                "life.publication_required",
                                node.file,
                                "/data/" + field,
                                "Publicação exige definição taxonômica completa",
                                related_id=identifier,
                            )
                        )
                parent = self.nodes.get(node.parent_id or "")
                if parent is not None and parent.profile == "life.taxon":
                    if parent.status is not None and parent.status != "accepted":
                        errors.append(
                            Diagnostic(
                                "life.accepted",
                                node.file,
                                node.parent_pointer,
                                "Destino deve ser um táxon aceito",
                                related_id=node.parent_id,
                            )
                        )
                    elif (
                        node.status != "synonym"
                        and node.rank is not None
                        and parent.rank is not None
                        and RANKS.index(parent.rank) >= RANKS.index(node.rank)
                    ):
                        errors.append(
                            Diagnostic(
                                "life.rank",
                                node.file,
                                node.parent_pointer,
                                "Rank do pai deve ser superior ao do filho",
                                related_id=node.parent_id,
                            )
                        )
            else:
                taxon = self.nodes.get(node.taxon_id or "")
                if taxon is not None and taxon.profile == "life.taxon":
                    if taxon.status is not None and taxon.status != "accepted":
                        errors.append(
                            Diagnostic(
                                "life.accepted",
                                node.file,
                                "/data/taxonId",
                                "Destino deve ser um táxon aceito",
                                related_id=node.taxon_id,
                            )
                        )
                    elif taxon.rank is not None and taxon.rank not in ("species", "subspecies"):
                        errors.append(
                            Diagnostic(
                                "life.taxon_rank",
                                node.file,
                                "/data/taxonId",
                                "Raça/grupo requer táxon em rank species ou subspecies",
                                related_id=node.taxon_id,
                            )
                        )
                parent = self.nodes.get(node.parent_id or "")
                if (
                    parent is not None
                    and parent.profile == node.profile
                    and parent.taxon_id != node.taxon_id
                ):
                    errors.append(
                        Diagnostic(
                            "life.taxon_context",
                            node.file,
                            node.parent_pointer,
                            "Pai e subgrupo devem referenciar o mesmo táxon",
                            related_id=node.parent_id,
                        )
                    )
            assert identifier in entities
        errors.extend(self._cycle_errors())
        return errors

    def _path_errors(
        self, node: LifeNode, folders: Mapping[PurePosixPath, str], entities: Mapping[str, Entity]
    ) -> list[Diagnostic]:
        folder = PurePosixPath(node.file).parent
        if folder == LIFE_ROOT or not folder.is_relative_to(LIFE_ROOT):
            return [
                Diagnostic(
                    "life.path_root",
                    node.file,
                    "/profile",
                    "Nó life deve ocupar pasta própria dentro de " + str(LIFE_ROOT),
                )
            ]
        expected: str | None = None
        for ancestor in folder.parents:
            if not ancestor.is_relative_to(LIFE_ROOT):
                break
            if ancestor in folders:
                expected = folders[ancestor]
                break
        if expected == node.parent_id:
            return []
        declared_entity = entities.get(node.parent_id) if node.parent_id is not None else None
        expected_entity = entities.get(expected) if expected is not None else None
        declared_path = declared_entity.file if declared_entity is not None else "sem manifesto"
        expected_path = expected_entity.file if expected_entity is not None else str(LIFE_ROOT)
        return [
            Diagnostic(
                "life.path_parent",
                node.file,
                node.parent_pointer,
                f"Pai declarado {node.parent_id or '(raiz)'} em {declared_path}; "
                f"ancestral esperado {expected or '(raiz)'} em {expected_path}",
                related_id=expected,
            )
        ]

    def _cycle_errors(self) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        done: set[str] = set()
        for identifier in self.nodes:
            trail: set[str] = set()
            current: str | None = identifier
            while current in self.nodes and current not in done:
                node = self.nodes[current]
                if current in trail:
                    errors.append(
                        Diagnostic(
                            "life.cycle",
                            node.file,
                            node.parent_pointer,
                            "Ciclo entre nós life",
                            related_id=current,
                        )
                    )
                    break
                trail.add(current)
                current = node.parent_id
            done.update(trail)
        return errors
