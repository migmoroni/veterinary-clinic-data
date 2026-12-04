from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import PurePosixPath

from vet_knowledge.io import Diagnostic, JSONValue
from vet_knowledge.model import Facts, Inspector, Reference
from vet_knowledge.sources import domain_path

MESH = "knowledge.mesh-concept"
CHEBI = "substance.chebi-class"
ROOTS = {
    MESH: (
        PurePosixPath("biomedical/substance/taxonomies/mesh"),
        PurePosixPath("biomedical/conditions/taxonomies/mesh"),
    ),
    CHEBI: (PurePosixPath("biomedical/substance/taxonomies/chebi"),),
}


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def text(value: JSONValue) -> str:
    assert isinstance(value, str)
    return value


def items(value: JSONValue) -> list[JSONValue]:
    assert isinstance(value, list)
    return value


def inspect_class(value: dict[str, JSONValue]) -> Facts:
    data, profile = obj(value["data"]), text(value["profile"])
    errors: list[tuple[str, str, str]] = []
    source_ids = {text(obj(source)["id"]) for source in items(value.get("sources", []))}
    if data["sourceId"] not in source_ids:
        errors.append(
            ("reference.source", "/data/sourceId", "Fonte local da classificação ausente")
        )
    references = tuple(
        Reference(f"/data/{field}/{index}", text(target), profile)
        for field in ("broaderIds", "parentIds", "roleIds")
        for index, target in enumerate(items(data.get(field, [])))
    )
    return Facts(references=references, errors=tuple(errors))


INSPECTORS: Mapping[str, Inspector] = {MESH: inspect_class, CHEBI: inspect_class}


@dataclass(frozen=True)
class Edge:
    target: str
    kind: str
    pointer: str


@dataclass(frozen=True)
class ClassNode:
    file: str
    profile: str
    code: str
    version: str
    kind: str | None
    edges: tuple[Edge, ...]


@dataclass(frozen=True)
class Assignment:
    file: str
    owner: str
    target: str
    kind: str
    pointer: str


class TaxonomyIndex:
    def __init__(self) -> None:
        self.nodes: dict[str, ClassNode] = {}
        self.assignments: list[Assignment] = []
        self.identities: list[tuple[str, str, str]] = []

    def collect(self, value: dict[str, JSONValue], filename: str) -> None:
        profile, identifier = text(value["profile"]), text(value["id"])
        if profile not in (*ROOTS, "substance.definition"):
            return
        data = obj(value["data"])
        if profile == "substance.definition":
            for index, raw in enumerate(items(data.get("classifications", []))):
                item = obj(raw)
                if "conceptId" in item:
                    self.assignments.append(
                        Assignment(
                            filename,
                            identifier,
                            text(item["conceptId"]),
                            text(item["relation"]),
                            f"/data/classifications/{index}",
                        )
                    )
            for raw in items(value.get("identifiers", [])):
                item = obj(raw)
                if item["system"] == "https://www.ebi.ac.uk/chebi":
                    self.identities.append((filename, identifier, text(item["value"])))
            return
        edges = tuple(
            Edge(text(target), kind, f"/data/{field}/{index}")
            for field, kind in (
                ("broaderIds", "broader"),
                ("parentIds", "isA"),
                ("roleIds", "hasRole"),
            )
            for index, target in enumerate(items(data.get(field, [])))
        )
        self.nodes[identifier] = ClassNode(
            filename,
            profile,
            text(data["code"]),
            text(data["version"]),
            text(data["kind"]) if "kind" in data else None,
            edges,
        )

    def errors(self) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        codes: dict[tuple[str, str], str] = {}
        versions: dict[str, str] = {}
        for identifier, node in self.nodes.items():
            folder, roots = domain_path(node.file).parent, ROOTS[node.profile]
            if not any(folder != root and folder.is_relative_to(root) for root in roots):
                errors.append(
                    Diagnostic(
                        "taxonomy.path",
                        node.file,
                        "/profile",
                        "Conceito deve ocupar pasta própria em " + " ou ".join(map(str, roots)),
                        related_id=identifier,
                    )
                )
            key = (node.profile, node.code)
            if key in codes:
                errors.append(
                    Diagnostic(
                        "taxonomy.code_collision",
                        node.file,
                        "/data/code",
                        "Código oficial já representado por outra entidade",
                        related_id=codes[key],
                    )
                )
            else:
                codes[key] = identifier
            version = versions.setdefault(node.profile, node.version)
            if version != node.version:
                errors.append(
                    Diagnostic(
                        "taxonomy.version",
                        node.file,
                        "/data/version",
                        "Conceitos da mesma taxonomia devem usar uma edição única",
                        related_id=identifier,
                    )
                )
            for edge in node.edges:
                target = self.nodes.get(edge.target)
                if target is None or target.profile != node.profile:
                    continue
                valid_kind = (
                    edge.kind == "broader"
                    or (edge.kind == "isA" and node.kind == target.kind)
                    or (
                        edge.kind == "hasRole"
                        and node.kind == "chemicalClass"
                        and target.kind == "role"
                    )
                )
                if not valid_kind:
                    errors.append(
                        Diagnostic(
                            "taxonomy.relation_kind",
                            node.file,
                            edge.pointer,
                            "Relação incompatível com classe química/papel ChEBI",
                            related_id=edge.target,
                        )
                    )
        for assignment in self.assignments:
            target = self.nodes.get(assignment.target)
            if target is None or target.profile != CHEBI:
                continue
            expected = {"isA": "chemicalClass", "hasRole": "role"}.get(assignment.kind)
            if expected is not None and target.kind != expected:
                errors.append(
                    Diagnostic(
                        "substance.classification_kind",
                        assignment.file,
                        assignment.pointer + "/relation",
                        "isA requer classe química; hasRole requer papel ChEBI",
                        related_id=assignment.target,
                    )
                )
        for filename, identifier, code in self.identities:
            if (CHEBI, code) in codes:
                errors.append(
                    Diagnostic(
                        "substance.classification_identity",
                        filename,
                        "/identifiers",
                        "Código de uma classe local não identifica o objeto substância",
                        related_id=identifier,
                    )
                )
        errors.extend(self._cycles())
        return errors

    def _cycles(self) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        state: dict[str, int] = {}
        for identifier in self.nodes:
            if identifier in state:
                continue
            state[identifier] = 1
            stack: list[tuple[str, Iterator[Edge]]] = [
                (identifier, iter(self.nodes[identifier].edges))
            ]
            while stack:
                owner, edges = stack[-1]
                edge = next(edges, None)
                if edge is None:
                    state[owner] = 2
                    stack.pop()
                elif edge.target in self.nodes:
                    if state.get(edge.target) == 1:
                        errors.append(
                            Diagnostic(
                                "taxonomy.cycle",
                                self.nodes[owner].file,
                                edge.pointer,
                                "Ciclo entre conceitos da taxonomia",
                                related_id=edge.target,
                            )
                        )
                    elif edge.target not in state:
                        state[edge.target] = 1
                        stack.append((edge.target, iter(self.nodes[edge.target].edges)))
        return errors
