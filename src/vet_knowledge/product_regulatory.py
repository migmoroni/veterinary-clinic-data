from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import PurePosixPath

from vet_knowledge.io import Diagnostic, JSONValue
from vet_knowledge.model import Facts, Inspector, ProductItemReference, Reference
from vet_knowledge.sources import domain_path

PROFILE = "catalog.regulatory-concept"
ROOT = PurePosixPath("catalog/products/taxonomies/regulatory")


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def text(value: JSONValue) -> str:
    assert isinstance(value, str)
    return value


def items(value: JSONValue) -> list[JSONValue]:
    assert isinstance(value, list)
    return value


def strings(value: JSONValue) -> tuple[str, ...]:
    return tuple(text(item) for item in items(value))


def scope(value: dict[str, JSONValue]) -> frozenset[str] | None:
    return (
        frozenset(strings(value["presentationIds"])) if value["level"] == "presentations" else None
    )


def inspect_concept(value: dict[str, JSONValue]) -> Facts:
    data = obj(value["data"])
    sources = {obj(source)["id"] for source in items(value.get("sources", []))}
    errors: list[tuple[str, str, str]] = []
    if data["sourceId"] not in sources:
        errors.append(("reference.source", "/data/sourceId", "Fonte da definição ausente"))
    references = [Reference("/data/authorityId", text(data["authorityId"]), "catalog.organization")]
    for field, profile in (("jurisdictionIds", "geo.place"), ("broaderIds", PROFILE)):
        for index, identifier in enumerate(strings(data.get(field, []))):
            references.append(Reference(f"/data/{field}/{index}", identifier, profile))
    return Facts(references=tuple(references), errors=tuple(errors))


def inspect_assignments(value: dict[str, JSONValue]) -> Facts:
    data = obj(value["data"])
    sources = {obj(source)["id"] for source in items(value.get("sources", []))}
    references: list[Reference] = []
    product_items: list[ProductItemReference] = []
    errors: list[tuple[str, str, str]] = []
    authorizations = {text(obj(a)["id"]): obj(a) for a in items(data.get("authorizations", []))}
    for index, raw in enumerate(items(data.get("regulatory", []))):
        claim, pointer = obj(raw), f"/data/regulatory/{index}"
        if claim["sourceId"] not in sources:
            errors.append(
                ("reference.source", pointer + "/sourceId", "Fonte da atribuição ausente")
            )
        for field, profile in (
            ("conceptId", PROFILE),
            ("jurisdictionId", "geo.place"),
            ("authorityId", "catalog.organization"),
        ):
            references.append(Reference(pointer + "/" + field, text(claim[field]), profile))
        applies = scope(obj(claim["scope"]))
        if applies is not None:
            for position, identifier in enumerate(strings(obj(claim["scope"])["presentationIds"])):
                product_items.append(
                    ProductItemReference(
                        pointer + f"/scope/presentationIds/{position}",
                        text(value["id"]),
                        "presentation",
                        identifier,
                    )
                )
        if text(claim.get("validFrom", "0001-01-01")) > text(claim.get("validUntil", "9999-12-31")):
            errors.append(("regulatory.period", pointer, "Início da vigência posterior ao fim"))
        if "authorizationId" in claim:
            authorization = authorizations.get(text(claim["authorizationId"]))
            if authorization is None:
                errors.append(
                    (
                        "regulatory.authorization_missing",
                        pointer + "/authorizationId",
                        "Autorização local do produto não encontrada",
                    )
                )
            else:
                if any(claim[k] != authorization[k] for k in ("authorityId", "jurisdictionId")):
                    errors.append(
                        (
                            "regulatory.authorization_context",
                            pointer,
                            "Jurisdição e autoridade divergem da autorização referenciada",
                        )
                    )
                if "presentationIds" in authorization:
                    allowed = set(strings(authorization["presentationIds"]))
                    if applies is None or not applies <= allowed:
                        errors.append(
                            (
                                "regulatory.authorization_scope",
                                pointer + "/scope",
                                "Escopo excede as apresentações da autorização",
                            )
                        )
    return Facts(
        references=tuple(references), errors=tuple(errors), product_items=tuple(product_items)
    )


INSPECTORS: Mapping[str, Inspector] = {PROFILE: inspect_concept}


@dataclass(frozen=True)
class Concept:
    file: str
    system: str
    code: str
    version: str
    kind: str
    authority: str
    assignment_mode: str
    jurisdictions: frozenset[str]
    parents: tuple[str, ...]


@dataclass(frozen=True)
class Assignment:
    file: str
    pointer: str
    concept: str
    jurisdiction: str
    presentations: frozenset[str] | None
    start: str
    end: str
    note_locales: frozenset[str] | None

    def overlaps(self, other: Assignment) -> bool:
        return (
            self.jurisdiction == other.jurisdiction
            and max(self.start, other.start) <= min(self.end, other.end)
            and (
                self.presentations is None
                or other.presentations is None
                or bool(self.presentations & other.presentations)
            )
        )


class ProductRegulatoryIndex:
    def __init__(self) -> None:
        self.concepts: dict[str, Concept] = {}
        self.assignments: dict[str, tuple[Assignment, ...]] = {}

    def collect(self, value: dict[str, JSONValue], filename: str) -> None:
        data, profile, identifier = obj(value["data"]), value["profile"], text(value["id"])
        if profile == PROFILE:
            self.concepts[identifier] = Concept(
                filename,
                text(data["system"]),
                text(data["code"]),
                text(data["version"]),
                text(data["kind"]),
                text(data["authorityId"]),
                text(data["assignmentMode"]),
                frozenset(strings(data["jurisdictionIds"])),
                strings(data.get("broaderIds", [])),
            )
        elif profile == "catalog.product" and "regulatory" in data:
            claims = []
            for index, raw in enumerate(items(data["regulatory"])):
                claim = obj(raw)
                claims.append(
                    Assignment(
                        filename,
                        f"/data/regulatory/{index}",
                        text(claim["conceptId"]),
                        text(claim["jurisdictionId"]),
                        scope(obj(claim["scope"])),
                        text(claim.get("validFrom", "0001-01-01")),
                        text(claim.get("validUntil", "9999-12-31")),
                        frozenset(obj(claim["notes"])) if "notes" in claim else None,
                    )
                )
            self.assignments[identifier] = tuple(claims)

    def errors(self, *, mode: str, selected: set[str], locale: str | None) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        codes: dict[tuple[str, str], str] = {}
        schemes: dict[str, tuple[str, str, str, frozenset[str]]] = {}
        for identifier, node in self.concepts.items():
            folder = domain_path(node.file).parent
            if folder == ROOT or not folder.is_relative_to(ROOT):
                errors.append(
                    Diagnostic(
                        "regulatory.path",
                        node.file,
                        "/profile",
                        "Conceito deve ocupar pasta própria dentro de " + str(ROOT),
                    )
                )
            key = node.system, node.code
            if key in codes:
                errors.append(
                    Diagnostic(
                        "regulatory.code_collision",
                        node.file,
                        "/data/code",
                        "Código já definido no sistema",
                        related_id=codes[key],
                    )
                )
            else:
                codes[key] = identifier
            metadata = node.version, node.kind, node.authority, node.jurisdictions
            if schemes.setdefault(node.system, metadata) != metadata:
                errors.append(
                    Diagnostic(
                        "regulatory.scheme",
                        node.file,
                        "/data/system",
                        "Sistema exige edição, tipo, autoridade e cobertura únicos",
                    )
                )
            for index, parent in enumerate(node.parents):
                target = self.concepts.get(parent)
                if target is not None and target.system != node.system:
                    errors.append(
                        Diagnostic(
                            "regulatory.parent_scheme",
                            node.file,
                            f"/data/broaderIds/{index}",
                            "Conceito mais amplo pertence a outro sistema",
                            related_id=parent,
                        )
                    )
        errors.extend(self._cycles())
        for owner, assignments in self.assignments.items():
            for index, claim in enumerate(assignments):
                concept = self.concepts.get(claim.concept)
                if concept is None:
                    continue
                if (
                    concept.assignment_mode == "presentationSummary"
                    and claim.presentations is not None
                ):
                    errors.append(
                        Diagnostic(
                            "regulatory.summary_scope",
                            claim.file,
                            claim.pointer + "/scope",
                            "Resumo de apresentações só pode ser atribuído ao produto",
                        )
                    )
                if claim.jurisdiction not in concept.jurisdictions:
                    errors.append(
                        Diagnostic(
                            "regulatory.jurisdiction",
                            claim.file,
                            claim.pointer + "/jurisdictionId",
                            "Jurisdição fora da cobertura explícita do sistema",
                            related_id=claim.concept,
                        )
                    )
                if (
                    mode == "publication"
                    and owner in selected
                    and claim.note_locales is not None
                    and locale not in claim.note_locales
                ):
                    errors.append(
                        Diagnostic(
                            "regulatory.publication_notes",
                            claim.file,
                            claim.pointer + "/notes/" + str(locale),
                            "Nota regulatória ausente no idioma solicitado",
                        )
                    )
                for other in assignments[:index]:
                    if not claim.overlaps(other):
                        continue
                    previous = self.concepts.get(other.concept)
                    if previous is None:
                        continue
                    if claim.concept == other.concept:
                        errors.append(
                            Diagnostic(
                                "regulatory.duplicate",
                                claim.file,
                                claim.pointer,
                                "Mesmo conceito com escopo e vigência sobrepostos",
                                related_id=claim.concept,
                            )
                        )
                    elif concept.system == previous.system and concept.kind in (
                        "supplyStatus",
                        "controlSchedule",
                    ):
                        if (
                            concept.assignment_mode == "presentationSummary"
                            and other.presentations is not None
                            or previous.assignment_mode == "presentationSummary"
                            and claim.presentations is not None
                        ):
                            continue
                        errors.append(
                            Diagnostic(
                                "regulatory.conflict",
                                claim.file,
                                claim.pointer,
                                "Condições exclusivas do mesmo sistema se sobrepõem",
                                related_id=other.concept,
                            )
                        )
        return errors

    def _cycles(self) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        visited: dict[str, int] = {}
        for identifier in self.concepts:
            if identifier in visited:
                continue
            visited[identifier] = 1
            stack: list[tuple[str, Iterator[str]]] = [
                (identifier, iter(self.concepts[identifier].parents))
            ]
            while stack:
                owner, parents = stack[-1]
                parent = next(parents, None)
                if parent is None:
                    visited[owner] = 2
                    stack.pop()
                elif parent in self.concepts:
                    if visited.get(parent) == 1:
                        errors.append(
                            Diagnostic(
                                "regulatory.cycle",
                                self.concepts[owner].file,
                                "/data/broaderIds",
                                "Ciclo entre conceitos",
                                related_id=parent,
                            )
                        )
                    elif parent not in visited:
                        visited[parent] = 1
                        stack.append((parent, iter(self.concepts[parent].parents)))
        return errors
