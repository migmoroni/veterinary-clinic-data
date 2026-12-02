from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import PurePosixPath

from tools.catalog import CatalogNode
from tools.io import Diagnostic, JSONValue
from tools.life import LifeNode
from tools.model import (
    Entity,
    Facts,
    Inspector,
    ProductItemReference,
    ProtocolStepReference,
    Reference,
    Selection,
)
from tools.values import interval_errors

PROFILE = "clinical.protocol"
ROOT = PurePosixPath("clinical/treatment-protocols")


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def items(value: JSONValue) -> list[dict[str, JSONValue]]:
    assert isinstance(value, list)
    return [obj(item) for item in value]


def text(value: JSONValue) -> str:
    assert isinstance(value, str)
    return value


def protocol_step_facts(value: JSONValue, pointer: str) -> Facts:
    reference = obj(value)
    owner = text(reference["protocolId"])
    return Facts(
        references=(Reference(pointer + "/protocolId", owner, PROFILE),),
        protocol_steps=(
            ProtocolStepReference(pointer + "/stepId", owner, text(reference["stepId"])),
        ),
    )


def inspect_protocol(value: dict[str, JSONValue]) -> Facts:
    data = obj(value["data"])
    sources = {text(s["id"]) for s in items(value.get("sources", []))}
    errors: list[tuple[str, str, str]] = []
    references: list[Reference] = []
    selections: list[Selection] = []
    product_items: list[ProductItemReference] = []

    def source(identifier: JSONValue, pointer: str) -> None:
        if text(identifier) not in sources:
            errors.append(
                ("reference.source", pointer, "Fonte local não encontrada: " + text(identifier))
            )

    def sourced(item: dict[str, JSONValue], pointer: str) -> None:
        if "sourceId" in item:
            source(item["sourceId"], pointer + "/sourceId")

    def reference(identifier: JSONValue, profile: str, pointer: str) -> None:
        references.append(Reference(pointer, text(identifier), profile))

    def unique(seen: set[tuple[str, ...]], key: tuple[str, ...], pointer: str) -> None:
        if key in seen:
            errors.append(
                ("protocol.reference_duplicate", pointer, "Referência repetida no mesmo papel")
            )
        seen.add(key)

    if "definitionSourceId" in data:
        source(data["definitionSourceId"], "/data/definitionSourceId")
    seen: set[tuple[str, ...]] = set()
    for index, item in enumerate(items(data.get("applicability", []))):
        pointer = f"/data/applicability/{index}"
        target = obj(item["subject"])
        profile, identifier = text(target["profile"]), text(target["id"])
        reference(identifier, profile, pointer + "/subject/id")
        sourced(item, pointer)
        unique(seen, (profile, identifier), pointer + "/subject")
    options: set[tuple[str, str]] = set()
    seen = set()
    for index, item in enumerate(items(data.get("productOptions", []))):
        pointer = f"/data/productOptions/{index}"
        identifier = text(item["productId"])
        reference(identifier, "catalog.product", pointer + "/productId")
        sourced(item, pointer)
        presentation = text(item.get("presentationId", ""))
        unique(seen, (identifier, presentation), pointer)
        if presentation:
            product_items.append(
                ProductItemReference(
                    pointer + "/presentationId", identifier, "presentation", presentation
                )
            )
        options.add(("catalog.product", identifier))
    seen = set()
    for index, item in enumerate(items(data.get("substanceOptions", []))):
        pointer = f"/data/substanceOptions/{index}"
        identifier = text(item["substanceId"])
        reference(identifier, "substance.definition", pointer + "/substanceId")
        sourced(item, pointer)
        unique(seen, (identifier,), pointer)
        options.add(("substance.definition", identifier))
    seen = set()
    for index, item in enumerate(items(data.get("indications", []))):
        pointer = f"/data/indications/{index}"
        identifier = text(item["conditionId"])
        reference(identifier, "condition.monograph", pointer + "/conditionId")
        sourced(item, pointer)
        unique(seen, (identifier,), pointer)
    start = obj(data.get("start", {}))
    sourced(start, "/data/start")
    if start.get("kind") == "condition":
        reference(start["conditionId"], "condition.monograph", "/data/start/conditionId")
    if start.get("kind") == "age":
        errors.extend(interval_errors(obj(start["age"]), "/data/start/age"))
    if "courseDuration" in data:
        sourced(obj(data["courseDuration"]), "/data/courseDuration")
    if "review" in data:
        review_sources = obj(data["review"])["sourceIds"]
        assert isinstance(review_sources, list)
        for index, review_source in enumerate(review_sources):
            source(review_source, f"/data/review/sourceIds/{index}")
    steps = items(data.get("steps", []))
    step_ids: set[str] = set()
    for index, step in enumerate(steps):
        pointer = f"/data/steps/{index}"
        identifier = text(step["id"])
        if identifier in step_ids:
            errors.append(
                ("protocol.step_duplicate", pointer + "/id", "ID de etapa repetido no protocolo")
            )
        step_ids.add(identifier)
        sourced(step, pointer)
        dosage_targets: set[tuple[str, str]] = set()
        for position, dose in enumerate(items(step.get("dosages", []))):
            place = pointer + f"/dosages/{position}"
            target = obj(dose["target"])
            profile, target_id = text(target["profile"]), text(target["id"])
            reference(target_id, profile, place + "/target/id")
            sourced(dose, place)
            key = (profile, target_id)
            if key not in options:
                errors.append(
                    (
                        "protocol.dosage_option",
                        place + "/target",
                        "Alvo de quantidade deve pertencer às opções do protocolo",
                    )
                )
            if key in dosage_targets:
                errors.append(
                    (
                        "protocol.dosage_duplicate",
                        place + "/target",
                        "Alvo administrado repetido na mesma etapa",
                    )
                )
            dosage_targets.add(key)
            if "route" in dose:
                route = obj(dose["route"])
                vocabulary = text(route["vocabularyId"])
                reference(vocabulary, "knowledge.vocabulary", place + "/route/vocabularyId")
                selections.append(
                    Selection(place + "/route", vocabulary, (text(route["conceptId"]),))
                )
    ending = obj(data.get("ending", {}))
    if ending.get("kind") == "stop" and steps and "intervalToNext" in steps[-1]:
        errors.append(
            (
                "protocol.stop_interval",
                f"/data/steps/{len(steps) - 1}/intervalToNext",
                "Parada não tem próximo item para receber intervalo",
            )
        )
    if ending.get("kind") == "repeat":
        if text(ending["fromStepId"]) not in step_ids:
            errors.append(
                (
                    "protocol.step_missing",
                    "/data/ending/fromStepId",
                    "Etapa de retorno não existe neste protocolo",
                )
            )
        if ending.get("mode") == "continuous" and "courseDuration" in data:
            errors.append(
                (
                    "protocol.duration_repeat",
                    "/data/courseDuration",
                    "Repetição contínua não declara duração total finita",
                )
            )
    return Facts(tuple(references), tuple(errors), tuple(selections), tuple(product_items))


INSPECTORS: Mapping[str, Inspector] = {PROFILE: inspect_protocol}


@dataclass(frozen=True)
class Step:
    id: str
    pointer: str
    locales: frozenset[str]
    has_interval: bool
    has_source: bool
    missing_routes: tuple[str, ...]


@dataclass(frozen=True)
class Protocol:
    file: str
    fields: frozenset[str]
    steps: tuple[Step, ...]
    has_options: bool
    repeat: bool
    taxa: tuple[tuple[str, str], ...]
    products: tuple[tuple[str, str], ...]


class ProtocolIndex:
    def __init__(self) -> None:
        self.nodes: dict[str, Protocol] = {}

    def collect(self, value: dict[str, JSONValue], filename: str) -> None:
        if value["profile"] != PROFILE:
            return
        data = obj(value["data"])
        steps: list[Step] = []
        for index, step in enumerate(items(data.get("steps", []))):
            pointer = f"/data/steps/{index}"
            missing = tuple(
                pointer + f"/dosages/{position}/route"
                for position, dose in enumerate(items(step.get("dosages", [])))
                if "route" not in dose
            )
            steps.append(
                Step(
                    text(step["id"]),
                    pointer,
                    frozenset(obj(obj(step["localizedContent"])["name"])),
                    "intervalToNext" in step,
                    "sourceId" in step,
                    missing,
                )
            )
        taxa = tuple(
            (text(obj(item["subject"])["id"]), f"/data/applicability/{index}/subject/id")
            for index, item in enumerate(items(data.get("applicability", [])))
            if obj(item["subject"])["profile"] == "life.taxon"
        )
        products = tuple(
            (text(item["productId"]), f"/data/productOptions/{index}/productId")
            for index, item in enumerate(items(data.get("productOptions", [])))
        )
        self.nodes[text(value["id"])] = Protocol(
            filename,
            frozenset(data),
            tuple(steps),
            bool(data.get("productOptions") or data.get("substanceOptions")),
            obj(data.get("ending", {})).get("kind") == "repeat",
            taxa,
            products,
        )

    def errors(
        self,
        entities: Mapping[str, Entity],
        taxa: Mapping[str, LifeNode],
        products: Mapping[str, CatalogNode],
        *,
        mode: str,
        selected: set[str],
        locale: str | None,
    ) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        for identifier, node in self.nodes.items():

            def error(
                code: str,
                pointer: str,
                message: str,
                related: str = identifier,
                filename: str = node.file,
            ) -> None:
                errors.append(Diagnostic(code, filename, pointer, message, related_id=related))

            folder = PurePosixPath(node.file).parent
            if folder == ROOT or not folder.is_relative_to(ROOT):
                error(
                    "protocol.path_root",
                    "/profile",
                    "Protocolo exige pasta própria sob " + str(ROOT),
                )
            for taxon_id, pointer in node.taxa:
                taxon = taxa.get(taxon_id)
                if (
                    taxon is not None
                    and taxon.profile == "life.taxon"
                    and taxon.status != "accepted"
                ):
                    error(
                        "protocol.accepted_taxon",
                        pointer,
                        "Aplicabilidade exige táxon aceito explicitamente referenciado",
                        taxon_id,
                    )
            for product_id, pointer in node.products:
                product = products.get(product_id)
                if (
                    product is not None
                    and product.profile == "catalog.product"
                    and not product.medicinal
                ):
                    error(
                        "protocol.medicinal_product",
                        pointer,
                        "Opção de tratamento exige produto medicinal",
                        product_id,
                    )
            if mode == "publication" and identifier in selected:
                required = {
                    "kind",
                    "definitionSourceId",
                    "applicability",
                    "start",
                    "steps",
                    "ending",
                    "review",
                }
                for field in sorted(required - node.fields):
                    error(
                        "protocol.publication_required",
                        "/data/" + field,
                        "Campo obrigatório para publicação",
                    )
                if not node.has_options:
                    error(
                        "protocol.publication_options",
                        "/data",
                        "Publicação exige opção de produto ou substância",
                    )
                for index, step in enumerate(node.steps):
                    if not step.has_source:
                        error(
                            "protocol.publication_source",
                            step.pointer + "/sourceId",
                            "Etapa publicada exige fonte",
                        )
                    if locale not in step.locales:
                        error(
                            "protocol.publication_translation",
                            step.pointer + "/localizedContent/name/" + str(locale),
                            "Rótulo da etapa ausente no idioma solicitado",
                        )
                    if (index < len(node.steps) - 1 or node.repeat) and not step.has_interval:
                        error(
                            "protocol.publication_interval",
                            step.pointer + "/intervalToNext",
                            "Transição publicada exige intervalo explícito",
                        )
                    for pointer in step.missing_routes:
                        error(
                            "protocol.publication_route",
                            pointer,
                            "Quantidade administrada publicada exige via explícita",
                        )
        step_ids = {
            identifier: frozenset(step.id for step in node.steps)
            for identifier, node in self.nodes.items()
        }
        for entity in entities.values():
            for reference in entity.protocol_steps:
                if (
                    reference.protocol_id in step_ids
                    and reference.step_id not in step_ids[reference.protocol_id]
                ):
                    errors.append(
                        Diagnostic(
                            "protocol.step_missing",
                            entity.file,
                            reference.pointer,
                            "Etapa não existe no protocolo indicado",
                            related_id=reference.protocol_id,
                        )
                    )
        return errors
