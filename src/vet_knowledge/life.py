from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import PurePosixPath

from vet_knowledge.io import Diagnostic, JSONValue
from vet_knowledge.model import Facts, Inspector, Reference, Selection
from vet_knowledge.shared import origin_references, selection_facts
from vet_knowledge.sources import domain_path
from vet_knowledge.values import interval_errors

ROOTS = {
    "life.taxon": PurePosixPath("biomedical/life/taxonomies/biological"),
    "life.breed-classification": PurePosixPath("biomedical/life/taxonomies/biological"),
    "life.entry": PurePosixPath("biomedical/life/editorial"),
}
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

    fields = {
        "life.taxon": (
            ("parentNameUsageID", "life.taxon"),
            ("acceptedNameUsageID", "life.taxon"),
        ),
        "life.breed-classification": (("taxonId", "life.taxon"),),
        "life.entry": (("parentEntryId", "life.entry"),),
    }[profile]
    for field, target_profile in fields:
        if field in data:
            references.append(Reference("/data/" + field, _text(data[field]), target_profile))
    if profile == "life.entry":
        classification = _object(data["classification"])
        references.append(
            Reference(
                "/data/classification/id",
                _text(classification["id"]),
                _text(classification["profile"]),
            )
        )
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
    classifications = data.get("classifications", [])
    assert isinstance(classifications, list)
    for index, raw_selection in enumerate(classifications):
        facts = selection_facts(raw_selection, f"/data/classifications/{index}")
        references.extend(facts.references)
        selections.extend(facts.selections)
    axes: set[str] = set()
    for selection in selections:
        if selection.vocabulary_id in axes:
            errors.append(
                (
                    "life.classification_duplicate",
                    selection.pointer + "/vocabularyId",
                    "Eixo já selecionado neste objeto: " + selection.vocabulary_id,
                )
            )
        axes.add(selection.vocabulary_id)
    return Facts(tuple(references), tuple(errors), tuple(selections))


def _sources(value: dict[str, JSONValue]) -> list[JSONValue]:
    sources = value.get("sources", [])
    assert isinstance(sources, list)
    return sources


INSPECTORS: Mapping[str, Inspector] = {
    "life.taxon": inspect_life,
    "life.breed-classification": inspect_life,
    "life.entry": inspect_life,
}


@dataclass(frozen=True)
class LifeNode:
    profile: str
    file: str
    parent_id: str | None
    parent_pointer: str
    taxon_id: str | None
    classification_id: str | None
    classification_profile: str | None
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
        classification = _object(data["classification"]) if profile == "life.entry" else {}
        if profile == "life.taxon":
            field = (
                "acceptedNameUsageID"
                if data.get("taxonomicStatus") == "synonym"
                else "parentNameUsageID"
            )
        elif profile == "life.entry":
            field = "parentEntryId" if "parentEntryId" in data else "classification/id"
        else:
            field = "taxonId"
        parent_id = classification.get("id") if field == "classification/id" else data.get(field)
        self.nodes[_text(value["id"])] = LifeNode(
            profile=profile,
            file=filename,
            parent_id=_optional_text(parent_id),
            parent_pointer="/data/" + field,
            taxon_id=_optional_text(data.get("taxonId")),
            classification_id=_optional_text(classification.get("id")),
            classification_profile=_optional_text(classification.get("profile")),
            status=_optional_text(data.get("taxonomicStatus")),
            rank=_optional_text(data.get("taxonRank")),
            fields=frozenset(data),
        )

    def errors(self, *, mode: str, selected: set[str]) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        classifications: dict[str, str] = {}
        for identifier, node in self.nodes.items():
            errors.extend(self._path_errors(node))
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
            elif node.profile == "life.breed-classification":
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
                                "Destino deve ter rank species ou subspecies",
                                related_id=node.taxon_id,
                            )
                        )
                assert node.taxon_id is not None
                previous = classifications.get(node.taxon_id)
                if previous is not None:
                    errors.append(
                        Diagnostic(
                            "life.classification_duplicate_taxon",
                            node.file,
                            "/data/taxonId",
                            "Táxon já tem uma classificação geral de raças",
                            related_id=previous,
                        )
                    )
                classifications[node.taxon_id] = identifier
            elif node.profile == "life.entry":
                classification = self.nodes.get(node.classification_id or "")
                if (
                    classification is not None
                    and classification.profile == "life.taxon"
                    and classification.status is not None
                    and classification.status != "accepted"
                ):
                    errors.append(
                        Diagnostic(
                            "life.accepted",
                            node.file,
                            "/data/classification/id",
                            "Classificação científica deve ser um táxon aceito",
                            related_id=node.classification_id,
                        )
                    )
                parent = self.nodes.get(node.parent_id or "")
                if (
                    parent is not None
                    and parent.profile == "life.entry"
                    and (
                        parent.classification_id != node.classification_id
                        or parent.classification_profile != node.classification_profile
                    )
                ):
                    errors.append(
                        Diagnostic(
                            "life.classification_context",
                            node.file,
                            node.parent_pointer,
                            "Variação editorial e seu pai devem referenciar a mesma classificação",
                            related_id=node.parent_id,
                        )
                    )
        errors.extend(self._cycle_errors())
        return errors

    def _path_errors(self, node: LifeNode) -> list[Diagnostic]:
        root = ROOTS[node.profile]
        folder = domain_path(node.file).parent
        if folder == root or not folder.is_relative_to(root):
            return [
                Diagnostic(
                    "life.path_root",
                    node.file,
                    "/profile",
                    "Perfil " + node.profile + " exige pasta própria sob " + str(root),
                )
            ]
        return []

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
