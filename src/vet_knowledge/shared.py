from __future__ import annotations

from collections.abc import Collection, Iterator, Mapping
from dataclasses import dataclass
from pathlib import PurePosixPath

from vet_knowledge.io import Diagnostic, JSONValue, pointer_part
from vet_knowledge.model import Entity, Facts, Inspector, Reference, Selection
from vet_knowledge.sources import domain_path

COUNTRY = "urn:iso:std:iso:3166"
SUBDIVISION = "urn:iso:std:iso:3166:-2"
PLACE_ROOT = PurePosixPath("geo/places/editorial")
TAXONOMY_ROOTS = tuple(
    PurePosixPath(domain) / "taxonomies"
    for domain in (
        "biomedical/life",
        "biomedical/substance",
        "biomedical/conditions",
        "catalog/products",
        "catalog/manufacturers",
        "clinical/protocol",
        "geo/places",
    )
)


def _object(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def _strings(value: JSONValue) -> tuple[str, ...]:
    assert isinstance(value, list) and all(isinstance(item, str) for item in value)
    return tuple(str(item) for item in value)


def _text(value: JSONValue) -> str:
    assert isinstance(value, str)
    return value


def _nodes(
    items: JSONValue, pointer: str = "/data/concepts", ancestors: tuple[str, ...] = ()
) -> Iterator[tuple[dict[str, JSONValue], str, tuple[str, ...]]]:
    assert isinstance(items, list)
    for index, item in enumerate(items):
        node = _object(item)
        position = f"{pointer}/{index}"
        yield node, position, ancestors
        if "children" in node:
            yield from _nodes(
                node["children"], position + "/children", (*ancestors, _text(node["id"]))
            )


@dataclass(frozen=True)
class Match:
    pointer: str
    vocabulary_id: str
    concept_id: str


@dataclass(frozen=True)
class Concept:
    role: str
    pointer: str
    locales: frozenset[str]
    matches: tuple[Match, ...]


@dataclass(frozen=True)
class Vocabulary:
    file: str
    scope: tuple[str, ...]
    minimum: int
    maximum: int | None
    concepts: Mapping[str, Concept]


@dataclass(frozen=True)
class Place:
    file: str
    kind: str
    parent_id: str | None
    code: str | None


def selection_facts(value: JSONValue, pointer: str) -> Facts:
    selection = _object(value)
    vocabulary = _text(selection["vocabularyId"])
    return Facts(
        (Reference(pointer + "/vocabularyId", vocabulary, "knowledge.vocabulary"),),
        selections=(Selection(pointer, vocabulary, _strings(selection["conceptIds"])),),
    )


def origin_references(value: JSONValue, pointer: str) -> tuple[Reference, ...]:
    origin = _object(value)
    return (
        tuple(
            Reference(f"{pointer}/placeIds/{index}", place, "geo.place")
            for index, place in enumerate(_strings(origin["placeIds"]))
        )
        if origin["status"] == "known"
        else ()
    )


def inspect_vocabulary(value: dict[str, JSONValue]) -> Facts:
    data = _object(value["data"])
    limits = _object(data["selection"])
    low, high = limits["min"], limits.get("max")
    assert isinstance(low, (int, float)) and (high is None or isinstance(high, (int, float)))
    errors: list[tuple[str, str, str]] = []
    references: list[Reference] = []
    seen: set[str] = set()
    roles: dict[str, str] = {}
    if high is not None and low > high:
        errors.append(("vocabulary.cardinality", "/data/selection", "min não pode superar max"))
    for node, pointer, ancestors in _nodes(data["concepts"]):
        identifier = _text(node["id"])
        role = _text(node["role"])
        if identifier in ancestors:
            errors.append(
                ("concept.cycle", pointer + "/id", "Ancestral repetido na própria árvore")
            )
        elif identifier in seen:
            errors.append(("concept.duplicate", pointer + "/id", "ID repetido no vocabulário"))
        seen.add(identifier)
        if ancestors and role == "group" and roles.get(ancestors[-1]) == "concept":
            errors.append(
                (
                    "concept.group_parent",
                    pointer + "/role",
                    "Grupo não pode ser descendente imediato de conceito",
                )
            )
        roles[identifier] = role
        if data["structure"] == "list" and "children" in node:
            errors.append(
                ("vocabulary.structure", pointer + "/children", "Lista não aceita filhos")
            )
        localized = _object(node["localizedContent"])
        names = _object(localized["name"])
        aliases = _object(localized.get("aliases", {}))
        for locale, values in aliases.items():
            if names.get(locale) in _strings(values):
                errors.append(
                    (
                        "concept.label",
                        pointer + "/localizedContent/aliases/" + pointer_part(locale),
                        "Alias repete rótulo preferencial",
                    )
                )
        matches = node.get("matches", [])
        assert isinstance(matches, list)
        for index, item in enumerate(matches):
            target = _object(_object(item)["target"])
            destination = _text(target["vocabularyId"])
            position = f"{pointer}/matches/{index}/target"
            references.append(
                Reference(position + "/vocabularyId", destination, "knowledge.vocabulary")
            )
            if destination == value["id"]:
                errors.append(
                    (
                        "concept.match_scope",
                        position + "/vocabularyId",
                        "Correspondência exige outro vocabulário",
                    )
                )
    return Facts(tuple(references), tuple(errors))


def inspect_place(value: dict[str, JSONValue]) -> Facts:
    data = _object(value["data"])
    kind = data["kind"]
    parent = data.get("parentId")
    identifiers = value.get("identifiers", [])
    assert isinstance(identifiers, list)
    errors: list[tuple[str, str, str]] = []
    for index, item in enumerate(identifiers):
        system = _object(item)["system"]
        if (system == COUNTRY and kind != "country") or (
            system == SUBDIVISION and kind != "subdivision"
        ):
            errors.append(
                (
                    "place.identifier_kind",
                    f"/identifiers/{index}/system",
                    "Sistema ISO incompatível com tipo geográfico",
                )
            )
    references = (
        (Reference("/data/parentId", parent, "geo.place"),) if isinstance(parent, str) else ()
    )
    return Facts(references, tuple(errors))


INSPECTORS: Mapping[str, Inspector] = {
    "knowledge.vocabulary": inspect_vocabulary,
    "geo.place": inspect_place,
}


class SharedIndex:
    def __init__(self) -> None:
        self.vocabularies: dict[str, Vocabulary] = {}
        self.places: dict[str, Place] = {}

    def collect(self, value: dict[str, JSONValue], filename: str) -> None:
        identifier = _text(value["id"])
        data = _object(value["data"])
        if value["profile"] == "knowledge.vocabulary":
            concepts: dict[str, Concept] = {}
            for node, pointer, _ in _nodes(data["concepts"]):
                raw_matches = node.get("matches", [])
                assert isinstance(raw_matches, list)
                matches = []
                for index, item in enumerate(raw_matches):
                    target = _object(_object(item)["target"])
                    matches.append(
                        Match(
                            f"{pointer}/matches/{index}/target",
                            _text(target["vocabularyId"]),
                            _text(target["conceptId"]),
                        )
                    )
                localized = _object(node["localizedContent"])
                concepts[_text(node["id"])] = Concept(
                    _text(node["role"]),
                    pointer,
                    frozenset(_object(localized["name"])),
                    tuple(matches),
                )
            limits = _object(data["selection"])
            low = limits["min"]
            high = limits.get("max")
            assert isinstance(low, (int, float)) and (
                high is None or isinstance(high, (int, float))
            )
            self.vocabularies[identifier] = Vocabulary(
                filename,
                _strings(data["scope"]),
                int(low),
                int(high) if high is not None else None,
                concepts,
            )
        elif value["profile"] == "geo.place":
            kind = _text(data["kind"])
            parent = data.get("parentId")
            assert parent is None or isinstance(parent, str)
            code = None
            identifiers = value.get("identifiers", [])
            assert isinstance(identifiers, list)
            for item in identifiers:
                record = _object(item)
                if record["system"] == (COUNTRY if kind == "country" else SUBDIVISION):
                    code = _text(record["value"])
            self.places[identifier] = Place(filename, kind, parent, code)

    def errors(
        self,
        entities: Mapping[str, Entity],
        known_profiles: Collection[str],
        *,
        mode: str,
        selected: set[str],
        locale: str | None,
    ) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        for identifier, vocabulary in self.vocabularies.items():
            folder = domain_path(vocabulary.file).parent
            if not any(folder != root and folder.is_relative_to(root) for root in TAXONOMY_ROOTS):
                errors.append(
                    Diagnostic(
                        "vocabulary.path_root",
                        vocabulary.file,
                        "/profile",
                        "Vocabulário exige pasta própria em taxonomies de seu domínio",
                    )
                )
            for index, profile in enumerate(vocabulary.scope):
                if profile not in known_profiles:
                    errors.append(
                        Diagnostic(
                            "vocabulary.scope",
                            vocabulary.file,
                            f"/data/scope/{index}",
                            "Perfil de escopo não registrado",
                            related_id=profile,
                        )
                    )
            if mode == "publication" and identifier in selected:
                if not any(node.role == "concept" for node in vocabulary.concepts.values()):
                    errors.append(
                        Diagnostic(
                            "publication.concepts",
                            vocabulary.file,
                            "/data/concepts",
                            "Vocabulário sem opção selecionável",
                        )
                    )
                for concept in vocabulary.concepts.values():
                    if locale not in concept.locales:
                        errors.append(
                            Diagnostic(
                                "publication.concept_translation",
                                vocabulary.file,
                                concept.pointer + "/localizedContent/name/" + str(locale),
                                "Rótulo ausente no locale solicitado",
                            )
                        )
            for concept in vocabulary.concepts.values():
                for match in concept.matches:
                    self._concept(
                        errors,
                        vocabulary.file,
                        match.pointer + "/conceptId",
                        match.vocabulary_id,
                        match.concept_id,
                    )
        for entity in entities.values():
            for selection in entity.selections:
                selected_vocabulary = self.vocabularies.get(selection.vocabulary_id)
                if selected_vocabulary is None:
                    continue  # A referência de entidade é verificada pelo coordenador.
                if entity.profile not in selected_vocabulary.scope:
                    errors.append(
                        Diagnostic(
                            "selection.scope",
                            entity.file,
                            selection.pointer + "/vocabularyId",
                            "Eixo não permite este perfil",
                            related_id=selection.vocabulary_id,
                        )
                    )
                count = len(selection.concept_ids)
                if count < selected_vocabulary.minimum or (
                    selected_vocabulary.maximum is not None and count > selected_vocabulary.maximum
                ):
                    errors.append(
                        Diagnostic(
                            "selection.cardinality",
                            entity.file,
                            selection.pointer + "/conceptIds",
                            "Seleção não respeita cardinalidade do eixo",
                            related_id=selection.vocabulary_id,
                        )
                    )
                for index, concept_id in enumerate(selection.concept_ids):
                    self._concept(
                        errors,
                        entity.file,
                        f"{selection.pointer}/conceptIds/{index}",
                        selection.vocabulary_id,
                        concept_id,
                    )
        errors.extend(self._place_errors())
        return errors

    def _concept(
        self,
        errors: list[Diagnostic],
        filename: str,
        pointer: str,
        vocabulary_id: str,
        concept_id: str,
    ) -> None:
        vocabulary = self.vocabularies.get(vocabulary_id)
        if vocabulary is None:
            return  # Destino ausente ou de outro perfil é erro do coordenador.
        concept = vocabulary.concepts.get(concept_id)
        if concept is None:
            errors.append(
                Diagnostic(
                    "concept.missing",
                    filename,
                    pointer,
                    "Conceito não encontrado em " + vocabulary_id,
                    related_id=concept_id,
                )
            )
        elif concept.role != "concept":
            errors.append(
                Diagnostic(
                    "concept.group",
                    filename,
                    pointer,
                    "Agrupador não é uma opção selecionável",
                    related_id=concept_id,
                )
            )

    def _place_errors(self) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        codes: dict[str, str] = {}
        roots: dict[str, str | None] = {}
        for identifier, place in self.places.items():
            folder = domain_path(place.file).parent
            if folder == PLACE_ROOT or not folder.is_relative_to(PLACE_ROOT):
                errors.append(
                    Diagnostic(
                        "place.path_root",
                        place.file,
                        "/profile",
                        "Localidade exige pasta própria sob " + str(PLACE_ROOT),
                    )
                )
            if place.code is not None:
                if place.code in codes:
                    errors.append(
                        Diagnostic(
                            "place.code_duplicate",
                            place.file,
                            "/identifiers",
                            "Código ISO também usado em " + codes[place.code],
                            related_id=identifier,
                        )
                    )
                codes[place.code] = identifier
            if place.parent_id in self.places:
                parent = self.places[place.parent_id]
                allowed = (
                    ("country", "subdivision")
                    if place.kind == "subdivision"
                    else ("country", "subdivision", "region")
                )
                if parent.kind not in allowed:
                    errors.append(
                        Diagnostic(
                            "place.parent_kind",
                            place.file,
                            "/data/parentId",
                            "Tipo do pai geográfico incompatível",
                            related_id=place.parent_id,
                        )
                    )
        for identifier in self.places:
            trail: list[str] = []
            positions: dict[str, int] = {}
            current: str | None = identifier
            country: str | None = None
            while current in self.places and current not in roots:
                if current in positions:
                    place = self.places[current]
                    errors.append(
                        Diagnostic(
                            "place.cycle",
                            place.file,
                            "/data/parentId",
                            "Ciclo geográfico",
                            related_id=current,
                        )
                    )
                    break
                positions[current] = len(trail)
                trail.append(current)
                place = self.places[current]
                if place.kind == "country":
                    country = place.code
                    break
                current = place.parent_id
            else:
                country = roots.get(current) if current is not None else None
            for item in trail:
                roots[item] = country
        for identifier, place in self.places.items():
            if place.kind == "subdivision" and (
                place.code is None or roots.get(identifier) != place.code.split("-", 1)[0]
            ):
                errors.append(
                    Diagnostic(
                        "place.country",
                        place.file,
                        "/data/parentId",
                        "Subdivisão precisa terminar no país de seu prefixo ISO",
                        related_id=place.parent_id,
                    )
                )
        return errors
