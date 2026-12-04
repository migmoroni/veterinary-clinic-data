from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import PurePosixPath

from vet_knowledge.io import Diagnostic, JSONValue
from vet_knowledge.life import LifeNode
from vet_knowledge.model import Entity, Facts, Inspector, ProductItemReference, Reference, Selection
from vet_knowledge.product_regulatory import inspect_assignments
from vet_knowledge.shared import selection_facts
from vet_knowledge.sources import domain_path

ORGANIZATION = "catalog.organization"
PRODUCT = "catalog.product"
PARTY_GLN = "https://ref.gs1.org/ai/417"
ROOTS = {
    ORGANIZATION: PurePosixPath("catalog/manufacturers/editorial"),
    PRODUCT: PurePosixPath("catalog/products/editorial"),
}
DIMENSIONS = {
    "kg": "mass",
    "g": "mass",
    "mg": "mass",
    "ug": "mass",
    "L": "volume",
    "mL": "volume",
    "1": "count",
}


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


def _check_digit(value: str) -> bool:
    total = sum(
        int(digit) * (3 if index % 2 == 0 else 1)
        for index, digit in enumerate(reversed(value[:-1]))
    )
    return (10 - total % 10) % 10 == int(value[-1])


def product_item_facts(value: JSONValue, pointer: str) -> Facts:
    item = _object(value)
    owner = _text(item["productId"])
    reference = (
        ProductItemReference(
            pointer + "/presentationId", owner, "presentation", _text(item["presentationId"])
        )
        if "presentationId" in item
        else ProductItemReference(
            pointer + "/componentId", owner, "component", _text(item["componentId"])
        )
    )
    return Facts(
        references=(Reference(pointer + "/productId", owner, PRODUCT),),
        product_items=(reference,),
    )


def inspect_catalog(value: dict[str, JSONValue]) -> Facts:
    profile = _text(value["profile"])
    data = _object(value["data"])
    sources = {_text(item["id"]) for item in _items(value.get("sources", []))}
    errors: list[tuple[str, str, str]] = []
    references: list[Reference] = []
    selections: list[Selection] = []

    def source(item: dict[str, JSONValue], pointer: str, field: str = "sourceId") -> None:
        if _text(item[field]) not in sources:
            errors.append(
                (
                    "reference.source",
                    pointer + "/" + field,
                    "Fonte local não encontrada: " + _text(item[field]),
                )
            )

    def reference(
        item: dict[str, JSONValue], field: str, target_profile: str, pointer: str
    ) -> None:
        references.append(Reference(pointer + "/" + field, _text(item[field]), target_profile))

    def selection(value: JSONValue, pointer: str) -> None:
        facts = selection_facts(value, pointer)
        references.extend(facts.references)
        selections.extend(facts.selections)

    def dimension(quantity: dict[str, JSONValue], pointer: str) -> None:
        if "contentUnit" not in data:
            errors.append(
                (
                    "catalog.content_unit",
                    "/data/contentUnit",
                    "Razão/conteúdo exige unidade de referência do produto",
                )
            )
        elif DIMENSIONS[_text(quantity["unit"])] != DIMENSIONS[_text(data["contentUnit"])]:
            errors.append(
                (
                    "catalog.unit_dimension",
                    pointer + "/unit",
                    "Unidade não corresponde à dimensão do conteúdo do produto",
                )
            )

    if "definitionSourceId" in data:
        source(data, "/data", "definitionSourceId")
    for index, identifier in enumerate(_items(value.get("identifiers", []))):
        if identifier["system"] == PARTY_GLN and not _check_digit(_text(identifier["value"])):
            errors.append(
                (
                    "catalog.gln_checksum",
                    f"/identifiers/{index}/value",
                    "Checksum GS1 do GLN inválido",
                )
            )
    if "categories" in data:
        selection(data["categories"], "/data/categories")
    seen_classes: set[tuple[str, str, str, tuple[str, ...], str]] = set()
    for index, item in enumerate(_items(data.get("classifications", []))):
        pointer = f"/data/classifications/{index}"
        source(item, pointer)
        selection(item["selection"], pointer + "/selection")
        selected = _object(item["selection"])
        context = _object(item["context"])
        places = _strings(context.get("placeIds", []))
        context_places = tuple(sorted(places))
        scope, date = _text(context["scope"]), _text(context.get("asOf", ""))
        for position, place in enumerate(places):
            references.append(
                Reference(pointer + f"/context/placeIds/{position}", place, "geo.place")
            )
        for concept in _strings(selected["conceptIds"]):
            class_key = (_text(selected["vocabularyId"]), concept, scope, context_places, date)
            if class_key in seen_classes:
                errors.append(
                    (
                        "catalog.classification_duplicate",
                        pointer,
                        "Classificação repetida no mesmo contexto",
                    )
                )
            seen_classes.add(class_key)
    if profile == ORGANIZATION:
        for index, item in enumerate(_items(data.get("contacts", []))):
            source(item, f"/data/contacts/{index}")
        for field in ("locations", "serviceAreas"):
            seen_places: set[str] = set()
            for index, item in enumerate(_items(data.get(field, []))):
                pointer = f"/data/{field}/{index}"
                source(item, pointer)
                reference(item, "placeId", "geo.place", pointer)
                place = _text(item["placeId"])
                # Different physical addresses within one place can coexist.
                key = (
                    place
                    if field == "serviceAreas"
                    else place + "\n" + _text(item.get("address", ""))
                )
                if key in seen_places:
                    errors.append(
                        ("catalog.relationship_duplicate", pointer, "Localização/área repetida")
                    )
                seen_places.add(key)
        return Facts(tuple(references), tuple(errors), tuple(selections))

    seen_markets: set[str] = set()
    for index, market in enumerate(_items(data.get("marketAreas", []))):
        pointer = f"/data/marketAreas/{index}"
        source(market, pointer)
        reference(market, "placeId", "geo.place", pointer)
        place = _text(market["placeId"])
        if place in seen_markets:
            errors.append(("catalog.relationship_duplicate", pointer, "Mercado repetido"))
        seen_markets.add(place)
    seen_stages: set[str] = set()
    for index, stage in enumerate(_items(data.get("applicableLifeStages", []))):
        pointer = f"/data/applicableLifeStages/{index}"
        source(stage, pointer)
        kind = _text(stage["stage"])
        if kind in seen_stages:
            errors.append(("catalog.relationship_duplicate", pointer, "Estágio de vida repetido"))
        seen_stages.add(kind)
    if "therapeuticSpectrum" in data:
        source(_object(data["therapeuticSpectrum"]), "/data/therapeuticSpectrum")
    seen_roles: set[tuple[str, str]] = set()
    for index, item in enumerate(_items(data.get("organizations", []))):
        pointer = f"/data/organizations/{index}"
        source(item, pointer)
        reference(item, "organizationId", ORGANIZATION, pointer)
        role_key = (_text(item["organizationId"]), _text(item["role"]))
        if role_key in seen_roles:
            errors.append(("catalog.role_duplicate", pointer, "Organização/papel repetidos"))
        seen_roles.add(role_key)
    seen_taxa: set[str] = set()
    for index, item in enumerate(_items(data.get("applicableTaxa", []))):
        pointer = f"/data/applicableTaxa/{index}"
        source(item, pointer)
        reference(item, "taxonId", "life.taxon", pointer)
        taxon = _text(item["taxonId"])
        if taxon in seen_taxa:
            errors.append(
                ("catalog.relationship_duplicate", pointer, "Táxon de aplicabilidade repetido")
            )
        seen_taxa.add(taxon)
    seen_targets: set[tuple[str, str, str]] = set()
    for index, item in enumerate(_items(data.get("targets", []))):
        pointer = f"/data/targets/{index}"
        source(item, pointer)
        target = _object(item["target"])
        purpose = _text(item.get("purpose", ""))
        target_keys: tuple[tuple[str, str, str], ...]
        if "profile" in target:
            reference(target, "id", _text(target["profile"]), pointer + "/target")
            target_keys = ((purpose, _text(target["profile"]), _text(target["id"])),)
        else:
            selection(target, pointer + "/target")
            target_keys = tuple(
                (purpose, _text(target["vocabularyId"]), concept)
                for concept in _strings(target["conceptIds"])
            )
        for target_key in target_keys:
            if target_key in seen_targets:
                errors.append(("catalog.relationship_duplicate", pointer, "Alvo/papel repetidos"))
            seen_targets.add(target_key)
    formulation = _object(data.get("formulation", {}))
    for field in ("form", "routes"):
        if field in formulation:
            selection(formulation[field], "/data/formulation/" + field)
    component_ids: set[str] = set()
    substances: set[str] = set()
    for index, component in enumerate(_items(formulation.get("components", []))):
        pointer = f"/data/formulation/components/{index}"
        source(component, pointer)
        reference(component, "substanceId", "substance.definition", pointer)
        local_id, substance = _text(component["id"]), _text(component["substanceId"])
        if local_id in component_ids:
            errors.append(
                (
                    "catalog.component_duplicate",
                    pointer + "/id",
                    "ID de componente repetido no produto",
                )
            )
        component_ids.add(local_id)
        if substance in substances:
            errors.append(
                (
                    "catalog.substance_duplicate",
                    pointer + "/substanceId",
                    "Substância repetida na mesma preparação",
                )
            )
        substances.add(substance)
        if "strength" in component:
            dimension(
                _object(_object(component["strength"])["denominator"]),
                pointer + "/strength/denominator",
            )
    presentation_ids: set[str] = set()
    for index, presentation in enumerate(_items(data.get("presentations", []))):
        pointer = f"/data/presentations/{index}"
        source(presentation, pointer)
        local_id = _text(presentation["id"])
        if local_id in presentation_ids:
            errors.append(
                (
                    "catalog.presentation_duplicate",
                    pointer + "/id",
                    "ID de apresentação repetido no produto",
                )
            )
        presentation_ids.add(local_id)
        content = _object(presentation["content"])
        dimension(content, pointer + "/content")
        amount = content["value"]
        assert isinstance(amount, (int, float))
        if content["unit"] == "1" and amount % 1 != 0:
            errors.append(
                (
                    "catalog.content_count",
                    pointer + "/content/value",
                    "Contagem de itens deve ser inteira",
                )
            )
        if "gtin" in presentation and not _check_digit(_text(presentation["gtin"])):
            errors.append(
                ("catalog.gtin_checksum", pointer + "/gtin", "Checksum GS1 do GTIN inválido")
            )
        seen_availability: set[tuple[str, str]] = set()
        for position, availability in enumerate(_items(presentation.get("availability", []))):
            place_pointer = pointer + f"/availability/{position}"
            source(availability, place_pointer)
            reference(availability, "placeId", "geo.place", place_pointer)
            availability_key = (_text(availability["placeId"]), _text(availability["asOf"]))
            if availability_key in seen_availability:
                errors.append(
                    (
                        "catalog.availability_duplicate",
                        place_pointer,
                        "Lugar/data com disponibilidade repetida ou conflitante",
                    )
                )
            seen_availability.add(availability_key)
    seen_authorizations: set[tuple[str, str, str, str, str]] = set()
    authorization_ids: set[str] = set()
    for index, authorization in enumerate(_items(data.get("authorizations", []))):
        pointer = f"/data/authorizations/{index}"
        source(authorization, pointer)
        local_id = _text(authorization["id"])
        if local_id in authorization_ids:
            errors.append(
                (
                    "catalog.authorization_id_duplicate",
                    pointer + "/id",
                    "ID de autorização repetido no produto",
                )
            )
        authorization_ids.add(local_id)
        for field, target_profile in (
            ("authorityId", ORGANIZATION),
            ("holderId", ORGANIZATION),
            ("jurisdictionId", "geo.place"),
        ):
            reference(authorization, field, target_profile, pointer)
        identifier = _object(authorization["identifier"])
        auth_key = (
            _text(identifier["system"]),
            _text(identifier["value"]),
            _text(identifier.get("version", "")),
            _text(authorization["authorityId"]),
            _text(authorization["jurisdictionId"]),
        )
        if auth_key in seen_authorizations:
            errors.append(
                (
                    "catalog.authorization_duplicate",
                    pointer,
                    "Autorização repetida; reunir o escopo no mesmo vínculo",
                )
            )
        seen_authorizations.add(auth_key)
        for position, presentation_id in enumerate(
            _strings(authorization.get("presentationIds", []))
        ):
            if presentation_id not in presentation_ids:
                errors.append(
                    (
                        "catalog.presentation_missing",
                        pointer + f"/presentationIds/{position}",
                        "Apresentação não existe neste produto: " + presentation_id,
                    )
                )
    regulatory = inspect_assignments(value)
    return Facts(
        tuple(references) + regulatory.references,
        tuple(errors) + regulatory.errors,
        tuple(selections),
        regulatory.product_items,
    )


INSPECTORS: Mapping[str, Inspector] = {ORGANIZATION: inspect_catalog, PRODUCT: inspect_catalog}


@dataclass(frozen=True)
class Presentation:
    id: str
    pointer: str
    locales: frozenset[str]
    gtin: str | None


@dataclass(frozen=True)
class CatalogNode:
    profile: str
    file: str
    definition_source: bool
    presentations: tuple[Presentation, ...]
    component_ids: frozenset[str]
    formulation_ready: bool
    has_active: bool
    medicinal: bool
    taxa: tuple[tuple[str, str], ...]
    glns: tuple[tuple[str, str], ...]
    missing_target_purposes: tuple[str, ...]


class CatalogIndex:
    def __init__(self) -> None:
        self.nodes: dict[str, CatalogNode] = {}

    def collect(self, value: dict[str, JSONValue], filename: str) -> None:
        profile = _text(value["profile"])
        if profile not in INSPECTORS:
            return
        data = _object(value["data"])
        presentations = tuple(
            Presentation(
                _text(item["id"]),
                f"/data/presentations/{index}",
                frozenset(_object(_object(item["localizedContent"])["name"])),
                _text(item["gtin"]) if "gtin" in item else None,
            )
            for index, item in enumerate(_items(data.get("presentations", [])))
        )
        formulation = _object(data.get("formulation", {}))
        components = _items(formulation.get("components", []))
        taxa = [
            (_text(item["taxonId"]), f"/data/applicableTaxa/{index}/taxonId")
            for index, item in enumerate(_items(data.get("applicableTaxa", [])))
        ]
        for index, item in enumerate(_items(data.get("targets", []))):
            target = _object(item["target"])
            if target.get("profile") == "life.taxon":
                taxa.append((_text(target["id"]), f"/data/targets/{index}/target/id"))
        glns = tuple(
            (_text(item["value"]), f"/identifiers/{index}/value")
            for index, item in enumerate(_items(value.get("identifiers", [])))
            if item["system"] == PARTY_GLN
        )
        self.nodes[_text(value["id"])] = CatalogNode(
            profile,
            filename,
            "definitionSourceId" in data,
            presentations,
            frozenset(_text(item["id"]) for item in components),
            all(field in formulation for field in ("form", "routes", "components"))
            and "contentUnit" in data,
            any(item["role"] == "active" for item in components),
            data.get("kind") == "medicinal",
            tuple(taxa),
            glns,
            tuple(
                f"/data/targets/{index}/purpose"
                for index, target in enumerate(_items(data.get("targets", [])))
                if "purpose" not in target
            ),
        )

    def errors(
        self,
        entities: Mapping[str, Entity],
        taxa: Mapping[str, LifeNode],
        *,
        mode: str,
        selected: set[str],
        locale: str | None,
    ) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        gtins: dict[str, tuple[str, str]] = {}
        glns: dict[str, str] = {}
        for identifier, node in self.nodes.items():

            def error(
                code: str,
                pointer: str,
                message: str,
                related: str | None = identifier,
                filename: str = node.file,
            ) -> None:
                errors.append(Diagnostic(code, filename, pointer, message, related_id=related))

            root = ROOTS[node.profile]
            folder = domain_path(node.file).parent
            if folder == root or not folder.is_relative_to(root):
                error(
                    "catalog.path_root",
                    "/profile",
                    "Entidade deve ocupar pasta própria dentro de " + str(root),
                )
            for code, pointer in node.glns:
                owner = glns.get(code)
                if owner is not None and owner != identifier:
                    error(
                        "catalog.gln_collision",
                        pointer,
                        "GLN também reivindicado em " + self.nodes[owner].file,
                        owner,
                    )
                else:
                    glns[code] = identifier
            for presentation in node.presentations:
                if presentation.gtin is not None:
                    normalized = presentation.gtin.zfill(14)
                    gtin_owner = gtins.get(normalized)
                    if gtin_owner is not None:
                        owner_id, owner_pointer = gtin_owner
                        error(
                            "catalog.gtin_collision",
                            presentation.pointer + "/gtin",
                            "GTIN também usado em "
                            + self.nodes[owner_id].file
                            + " "
                            + owner_pointer,
                            owner_id,
                        )
                    else:
                        gtins[normalized] = (identifier, presentation.pointer + "/gtin")
            for taxon_id, pointer in node.taxa:
                taxon = taxa.get(taxon_id)
                if (
                    taxon is not None
                    and taxon.profile == "life.taxon"
                    and taxon.status is not None
                    and taxon.status != "accepted"
                ):
                    error(
                        "catalog.accepted_taxon",
                        pointer,
                        "Aplicabilidade/alvo exige táxon aceito explicitamente referenciado",
                        taxon_id,
                    )
            if mode == "publication" and identifier in selected:
                if not node.definition_source:
                    error(
                        "catalog.publication_source",
                        "/data/definitionSourceId",
                        "Publicação exige fonte da definição",
                    )
                if node.profile == PRODUCT:
                    for pointer in node.missing_target_purposes:
                        error(
                            "catalog.publication_target_purpose",
                            pointer,
                            "Publicação exige finalidade explícita do alvo",
                        )
                    if not node.presentations:
                        error(
                            "catalog.publication_presentations",
                            "/data/presentations",
                            "Publicação de produto exige apresentação conhecida",
                        )
                    if node.medicinal:
                        if not node.formulation_ready:
                            error(
                                "catalog.publication_formulation",
                                "/data/formulation",
                                "Publicação medicinal exige forma, vias, componentes "
                                "e unidade de conteúdo",
                            )
                        elif not node.has_active:
                            error(
                                "catalog.publication_active",
                                "/data/formulation/components",
                                "Publicação medicinal exige ao menos um componente active",
                            )
                    for presentation in node.presentations:
                        if locale not in presentation.locales:
                            error(
                                "catalog.publication_translation",
                                presentation.pointer + "/localizedContent/name/" + str(locale),
                                "Nome da apresentação ausente no locale solicitado",
                            )
        presentation_ids = {
            id: frozenset(item.id for item in node.presentations)
            for id, node in self.nodes.items()
            if node.profile == PRODUCT
        }
        for entity in entities.values():
            for reference in entity.product_items:
                owner_node = self.nodes.get(reference.product_id)
                if owner_node is None or owner_node.profile != PRODUCT:
                    continue  # The typed global reference reports missing/wrong owner.
                available = (
                    presentation_ids[reference.product_id]
                    if reference.kind == "presentation"
                    else owner_node.component_ids
                )
                if reference.item_id not in available:
                    errors.append(
                        Diagnostic(
                            "catalog." + reference.kind + "_missing",
                            entity.file,
                            reference.pointer,
                            "Subitem não existe no produto indicado: " + reference.item_id,
                            related_id=reference.product_id,
                        )
                    )
        return errors
