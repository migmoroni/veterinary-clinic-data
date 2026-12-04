from __future__ import annotations

import os
import stat
from collections.abc import Callable, Mapping
from pathlib import Path

from vet_knowledge.catalog import INSPECTORS as CATALOG_INSPECTORS
from vet_knowledge.catalog import CatalogIndex
from vet_knowledge.conditions import INSPECTORS as CONDITION_INSPECTORS
from vet_knowledge.conditions import ConditionIndex
from vet_knowledge.editorial import EditorialIndex
from vet_knowledge.io import Diagnostic, InputError, JSONValue, read_json
from vet_knowledge.life import INSPECTORS as LIFE_INSPECTORS
from vet_knowledge.life import LifeIndex
from vet_knowledge.model import Entity, Inspector, Report
from vet_knowledge.product_regulatory import INSPECTORS as REGULATORY_INSPECTORS
from vet_knowledge.product_regulatory import ProductRegulatoryIndex
from vet_knowledge.protocols import INSPECTORS as PROTOCOL_INSPECTORS
from vet_knowledge.protocols import ProtocolIndex
from vet_knowledge.schemas import LOCALES, Catalog
from vet_knowledge.shared import INSPECTORS as SHARED_INSPECTORS
from vet_knowledge.shared import SharedIndex
from vet_knowledge.sources import EDITORIAL_ROOTS, REGISTRY, SHARED, Sources, role_errors
from vet_knowledge.substances import INSPECTORS as SUBSTANCE_INSPECTORS
from vet_knowledge.substances import SubstanceIndex
from vet_knowledge.taxonomies import INSPECTORS as TAXONOMY_INSPECTORS
from vet_knowledge.taxonomies import TaxonomyIndex

INSPECTORS: Mapping[str, Inspector] = {
    **SHARED_INSPECTORS,
    **LIFE_INSPECTORS,
    **SUBSTANCE_INSPECTORS,
    **TAXONOMY_INSPECTORS,
    **CONDITION_INSPECTORS,
    **CATALOG_INSPECTORS,
    **REGULATORY_INSPECTORS,
    **PROTOCOL_INSPECTORS,
}

MAX_ENTRIES = 500_000
MAX_ENTITIES = 100_000
MAX_DIAGNOSTICS = 1000


def _discover(
    root: Path,
    errors: list[Diagnostic],
    editorial_files: list[str],
    budget: list[int],
) -> list[str]:
    found: list[str] = []
    if root.name not in (*EDITORIAL_ROOTS, SHARED) or not root.is_dir():
        errors.append(
            Diagnostic("path.root", root.name, "", "Fonte obrigatória ausente ou nome inválido")
        )
        return found
    if root.absolute() != root.resolve():
        errors.append(
            Diagnostic("path.symlink", root.name, "", "A raiz não pode atravessar symlinks")
        )
        return found

    def onerror(error: OSError) -> None:
        errors.append(
            Diagnostic(
                "io.walk", ".", "", "Não foi possível enumerar a fonte: " + str(error.strerror)
            )
        )

    for folder, directories, files in os.walk(
        root, topdown=True, followlinks=False, onerror=onerror
    ):
        parent = Path(folder)
        for name in sorted(directories + files):
            budget[0] += 1
            if budget[0] > MAX_ENTRIES:
                errors.append(Diagnostic("limit.entries", ".", "", "Limite de entradas excedido"))
                return found
            path = parent / name
            relative = path.relative_to(root.parent).as_posix()
            try:
                mode = path.lstat().st_mode
            except OSError:
                errors.append(Diagnostic("io.walk", relative, "", "Entrada indisponível"))
                if name in directories:
                    directories.remove(name)
                continue
            if stat.S_ISLNK(mode):
                errors.append(Diagnostic("path.symlink", relative, "", "Symlink não permitido"))
                if name in directories:
                    directories.remove(name)
            elif stat.S_ISDIR(mode):
                if name in (".git", ".work"):
                    directories.remove(name)
                elif name == "_standards":
                    if parent != root or root.name != SHARED:
                        directories.remove(name)
                        errors.append(
                            Diagnostic(
                                "path.reserved",
                                relative,
                                "",
                                "_standards pertence à raiz de knowledge-taxonomies",
                            )
                        )
                elif name in ("_content", "_media"):
                    if not (parent / "_entity.json").is_file():
                        directories.remove(name)
                        errors.append(
                            Diagnostic(
                                "path.owner",
                                relative,
                                "",
                                "Diretório editorial sem proprietário imediato",
                            )
                        )
                elif name.startswith(("_", ".")):
                    directories.remove(name)
                    errors.append(
                        Diagnostic("path.reserved", relative, "", "Nome de diretório reservado")
                    )
            elif not stat.S_ISREG(mode):
                errors.append(Diagnostic("path.file", relative, "", "Esperado arquivo regular"))
            elif any(
                part in ("_content", "_media", "_standards")
                for part in path.relative_to(root).parts[:-1]
            ):
                editorial_files.append(relative)
            elif name == "_entity.json":
                if budget[1] >= MAX_ENTITIES:
                    errors.append(
                        Diagnostic("limit.entities", relative, "", "Limite de entidades excedido")
                    )
                    return found
                budget[1] += 1
                found.append(relative)
            elif name != "README.md":
                errors.append(
                    Diagnostic("path.file", relative, "", "Arquivo não reconhecido na fonte")
                )
            if len(errors) >= MAX_DIAGNOSTICS:
                errors.append(
                    Diagnostic("limit.diagnostics", ".", "", "Limite de diagnósticos excedido")
                )
                return found
        directories.sort()
    return found


def discover(
    sources: Sources,
    errors: list[Diagnostic],
    editorial_files: list[str],
) -> list[str]:
    if sources.editorial.name not in EDITORIAL_ROOTS:
        errors.append(Diagnostic("path.root", ".", "", "Selecione knowledge ou knowledge-test"))
        return []
    budget = [0, 0]
    paths: list[str] = []
    for root in sources.roots:
        paths.extend(_discover(root, errors, editorial_files, budget))
        if any(error.code.startswith("limit.") for error in errors):
            break
    return paths


def _common_errors(value: dict[str, JSONValue], filename: str) -> list[Diagnostic]:
    errors: list[Diagnostic] = []
    sources = value.get("sources", [])
    identifiers = value.get("identifiers", [])
    assert isinstance(sources, list) and isinstance(identifiers, list)
    source_ids: set[str] = set()
    for index, source in enumerate(sources):
        assert isinstance(source, dict) and isinstance(source["id"], str)
        source_id = source["id"]
        if source_id in source_ids:
            errors.append(
                Diagnostic(
                    "source.duplicate",
                    filename,
                    f"/sources/{index}/id",
                    "ID de fonte repetido",
                    related_id=source_id,
                )
            )
        source_ids.add(source_id)
    external: set[tuple[str, str, str | None]] = set()
    for index, identifier in enumerate(identifiers):
        assert isinstance(identifier, dict)
        system, code, version = identifier["system"], identifier["value"], identifier.get("version")
        assert isinstance(system, str) and isinstance(code, str)
        assert version is None or isinstance(version, str)
        key = (system, code, version)
        if key in external:
            errors.append(
                Diagnostic(
                    "identifier.duplicate",
                    filename,
                    f"/identifiers/{index}",
                    "Identificador externo repetido",
                )
            )
        external.add(key)
        identifier_source = identifier.get("sourceId")
        if isinstance(identifier_source, str) and identifier_source not in source_ids:
            errors.append(
                Diagnostic(
                    "reference.source",
                    filename,
                    f"/identifiers/{index}/sourceId",
                    "Fonte local não encontrada",
                    related_id=identifier_source,
                )
            )
    return errors


def validate(
    root: Path,
    catalog: Catalog,
    *,
    mode: str = "authoring",
    ids: tuple[str, ...] = (),
    locale: str | None = None,
    inspectors: Mapping[str, Inspector] | None = None,
    media_sink: Callable[[dict[str, JSONValue]], None] | None = None,
) -> Report:
    errors: list[Diagnostic] = []
    rules = INSPECTORS if inspectors is None else inspectors
    shared = SharedIndex()
    life = LifeIndex()
    substances = SubstanceIndex()
    taxonomies = TaxonomyIndex()
    conditions = ConditionIndex()
    products = CatalogIndex()
    regulatory = ProductRegulatoryIndex()
    protocols = ProtocolIndex()
    entities: dict[str, Entity] = {}
    if mode not in ("authoring", "publication"):
        raise ValueError("Modo de validação desconhecido")
    if mode == "authoring" and (ids or locale is not None):
        errors.append(
            Diagnostic(
                "publication.options", ".", "", "Seleção e locale pertencem ao modo publication"
            )
        )
    if mode == "publication":
        if not ids or len(set(ids)) != len(ids) or any(not value for value in ids):
            errors.append(
                Diagnostic(
                    "publication.selection",
                    ".",
                    "",
                    "Seleção explícita não vazia e sem repetições é obrigatória",
                )
            )
        if locale not in LOCALES:
            errors.append(
                Diagnostic("publication.locale", ".", "", "Locale suportado é obrigatório")
            )
    editorial_files: list[str] = []
    sources = Sources(root)
    paths = discover(sources, errors, editorial_files)
    if any(error.code in ("path.root", "path.symlink") for error in errors):
        return Report(mode, 0, 0, tuple(errors))
    editorial = EditorialIndex(
        sources.base, catalog, mode=mode, selected=set(ids), locale=locale, media_sink=media_sink
    )
    if not paths and not errors:
        errors.append(Diagnostic("source.empty", ".", "", "Nenhuma entidade encontrada"))
    for filename in paths:
        if len(errors) + len(editorial.errors) >= MAX_DIAGNOSTICS:
            errors.append(
                Diagnostic("limit.diagnostics", ".", "", "Limite de diagnósticos excedido")
            )
            break
        try:
            value = read_json(sources.base, filename)
        except InputError as error:
            errors.append(error.diagnostic)
            continue
        local_errors = catalog.store.errors(
            "contracts/knowledge/common/envelope.schema.json", value, filename
        )
        if local_errors:
            errors.extend(local_errors)
            continue
        assert isinstance(value, dict)
        identifier, profile, version = value["id"], value["profile"], value["schemaVersion"]
        assert (
            isinstance(identifier, str)
            and isinstance(profile, str)
            and isinstance(version, (int, float))
        )
        binding = catalog.bindings.get(profile)
        if binding is None:
            errors.append(
                Diagnostic(
                    "profile.unknown",
                    filename,
                    "/profile",
                    "Perfil não registrado",
                    related_id=identifier,
                )
            )
            continue
        if version != binding.version:
            errors.append(
                Diagnostic(
                    "profile.version",
                    filename,
                    "/schemaVersion",
                    "Versão do perfil não registrada",
                    related_id=identifier,
                )
            )
            continue
        local_errors = catalog.store.errors(binding.schema, value, filename)
        if local_errors:
            errors.extend(local_errors)
            continue
        if identifier in entities:
            errors.append(
                Diagnostic(
                    "id.duplicate",
                    filename,
                    "/id",
                    "ID também usado em " + entities[identifier].file,
                    related_id=identifier,
                )
            )
            continue
        inspector = rules.get(profile)
        if inspector is None:
            errors.append(
                Diagnostic(
                    "profile.rules",
                    filename,
                    "/profile",
                    "Verificações do perfil não implementadas",
                    related_id=identifier,
                )
            )
            continue
        errors.extend(role_errors(filename, profile))
        errors.extend(_common_errors(value, filename))
        facts = inspector(value)
        errors.extend(
            Diagnostic(code, filename, pointer, message, related_id=identifier)
            for code, pointer, message in facts.errors
        )
        localized = value["localizedContent"]
        assert isinstance(localized, dict) and isinstance(localized["name"], dict)
        entities[identifier] = Entity(
            identifier,
            profile,
            filename,
            frozenset(localized["name"]),
            facts.references,
            facts.selections,
            facts.product_items,
        )
        shared.collect(value, filename)
        life.collect(value, filename)
        substances.collect(value, filename)
        taxonomies.collect(value, filename)
        conditions.collect(value, filename)
        products.collect(value, filename)
        regulatory.collect(value, filename)
        protocols.collect(value, filename)
        editorial.collect(value, filename)
    selected: set[str] = set()
    for requested_id in ids:
        if catalog.store.errors("contracts/knowledge/common/id.schema.json", requested_id, "."):
            errors.append(
                Diagnostic("publication.selection", ".", "", "ID solicitado tem formato inválido")
            )
        else:
            selected.add(requested_id)
    for entity in entities.values():
        for reference in entity.references:
            target = entities.get(reference.target_id)
            if target is None:
                errors.append(
                    Diagnostic(
                        "reference.missing",
                        entity.file,
                        reference.pointer,
                        "Entidade de destino não encontrada",
                        related_id=reference.target_id,
                    )
                )
            elif target.profile != reference.profile:
                errors.append(
                    Diagnostic(
                        "reference.profile",
                        entity.file,
                        reference.pointer,
                        "Perfil do destino incompatível",
                        related_id=reference.target_id,
                    )
                )
            if (
                mode == "publication"
                and entity.id in selected
                and reference.target_id not in selected
            ):
                errors.append(
                    Diagnostic(
                        "publication.dependency",
                        entity.file,
                        reference.pointer,
                        "Dependência precisa pertencer à seleção",
                        related_id=reference.target_id,
                    )
                )
        if (
            mode == "publication"
            and entity.id in selected
            and locale in LOCALES
            and locale not in entity.locales
        ):
            errors.append(
                Diagnostic(
                    "publication.translation",
                    entity.file,
                    "/localizedContent/name/" + str(locale),
                    "Nome ausente no locale solicitado",
                    related_id=entity.id,
                )
            )
    if mode == "publication":
        for identifier in sorted(selected - entities.keys()):
            errors.append(
                Diagnostic(
                    "publication.missing",
                    ".",
                    "",
                    "ID solicitado não está disponível",
                    related_id=identifier,
                )
            )
    errors.extend(
        shared.errors(
            entities, catalog.bindings.keys(), mode=mode, selected=selected, locale=locale
        )
    )
    errors.extend(life.errors(mode=mode, selected=selected))
    errors.extend(substances.errors(mode=mode, selected=selected))
    errors.extend(taxonomies.errors())
    errors.extend(regulatory.errors(mode=mode, selected=selected, locale=locale))
    errors.extend(conditions.errors(life.nodes, mode=mode, selected=selected))
    errors.extend(
        products.errors(entities, life.nodes, mode=mode, selected=selected, locale=locale)
    )
    errors.extend(
        protocols.errors(life.nodes, products.nodes, mode=mode, selected=selected, locale=locale)
    )
    errors.extend(editorial.resolve(entities))
    for filename in editorial_files:
        if filename != REGISTRY and filename not in editorial.registered:
            errors.append(
                Diagnostic(
                    "path.unregistered",
                    filename,
                    "",
                    "Arquivo editorial não declarado pelo proprietário",
                )
            )
    if len(errors) > MAX_DIAGNOSTICS:
        errors = errors[:MAX_DIAGNOSTICS] + [
            Diagnostic("limit.diagnostics", ".", "", "Limite de diagnósticos excedido")
        ]
    errors.sort(key=lambda e: (e.file, e.pointer, e.code, e.related_id or ""))
    return Report(mode, len(entities), len(selected) if mode == "publication" else 0, tuple(errors))
