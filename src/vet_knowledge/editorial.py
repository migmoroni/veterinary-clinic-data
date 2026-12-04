from __future__ import annotations

import os
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt
from markdown_it.token import Token

from vet_knowledge.io import (
    Diagnostic,
    InputError,
    JSONValue,
    open_regular,
    read_json,
    safe_relative,
)
from vet_knowledge.media import inspect_media
from vet_knowledge.model import Entity
from vet_knowledge.schemas import LOCALES, Catalog, valid_uri
from vet_knowledge.sources import REGISTRY

MAX_MARKDOWN_BYTES = 4 * 1024**2
DOCUMENT_MINIMUMS = {
    "catalog.regulatory-concept": frozenset({"description", "references"}),
    "knowledge.mesh-concept": frozenset({"description"}),
    "substance.chebi-class": frozenset({"description"}),
    "condition.monograph": frozenset({"description", "references"}),
    "life.taxon": frozenset({"description"}),
    "life.breed-classification": frozenset({"description"}),
}


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def array(value: JSONValue) -> list[JSONValue]:
    assert isinstance(value, list)
    return value


def string(value: JSONValue) -> str:
    assert isinstance(value, str)
    return value


@dataclass(frozen=True)
class SectionRule:
    allowed: frozenset[str]
    required: frozenset[str]


@dataclass(frozen=True)
class MediaUse:
    resource: dict[str, JSONValue]
    variant: dict[str, JSONValue]


@dataclass(frozen=True)
class EntityLink:
    owner: str
    locale: str
    target: str
    file: str
    section: str
    line: int


class ValidationMarkdown(MarkdownIt):
    def validateLink(self, url: str) -> bool:
        # Expose every destination to our validator; never render with this parser.
        return True


class EditorialIndex:
    def __init__(
        self,
        root: Path,
        catalog: Catalog,
        *,
        mode: str,
        selected: set[str],
        locale: str | None,
        media_sink: Callable[[dict[str, JSONValue]], None] | None = None,
    ) -> None:
        self.root, self.catalog = root, catalog
        self.mode, self.selected, self.locale = mode, selected, locale
        self.media_sink = media_sink
        self.errors: list[Diagnostic] = []
        self.registered: set[str] = set()
        self.titles: dict[str, frozenset[str]] = {}
        self.rules: dict[str, SectionRule] = {}
        self.links: list[EntityLink] = []
        self.registry_present = os.path.lexists(root / REGISTRY)
        if self.registry_present:
            self._registry()

    def _registry(self) -> None:
        try:
            value = read_json(self.root, REGISTRY)
        except InputError as error:
            self.errors.append(error.diagnostic)
            return
        errors = self.catalog.store.errors(
            "contracts/knowledge/sections.schema.json", value, REGISTRY
        )
        self.errors.extend(errors)
        if errors:
            return
        registry = obj(value)
        for index, section in enumerate(array(registry["sections"])):
            entry = obj(section)
            key = string(entry["key"])
            if key in self.titles:
                self.errors.append(
                    Diagnostic(
                        "editorial.registry_duplicate",
                        REGISTRY,
                        f"/sections/{index}",
                        "Chave de seção repetida",
                        related_id=key,
                    )
                )
            self.titles[key] = frozenset(obj(entry["titles"]))
        for index, rule in enumerate(array(registry["profiles"])):
            entry = obj(rule)
            profile = string(entry["profile"])
            allowed = frozenset(string(key) for key in array(entry["allowedSections"]))
            required = frozenset(string(key) for key in array(entry["requiredSections"]))
            pointer = f"/profiles/{index}"
            if profile in self.rules:
                self.errors.append(
                    Diagnostic(
                        "editorial.registry_duplicate",
                        REGISTRY,
                        pointer,
                        "Regra de perfil repetida",
                        related_id=profile,
                    )
                )
            if profile not in self.catalog.bindings:
                self.errors.append(
                    Diagnostic(
                        "editorial.registry_profile",
                        REGISTRY,
                        pointer,
                        "Perfil não registrado",
                        related_id=profile,
                    )
                )
            if not required <= allowed or not allowed <= self.titles.keys():
                self.errors.append(
                    Diagnostic(
                        "editorial.registry_sections",
                        REGISTRY,
                        pointer,
                        "Seções obrigatórias/permitidas precisam resolver no registro",
                    )
                )
            if not DOCUMENT_MINIMUMS.get(profile, frozenset()) <= required:
                self.errors.append(
                    Diagnostic(
                        "editorial.registry_minimum",
                        REGISTRY,
                        pointer,
                        "Perfil exige seções: " + ", ".join(sorted(DOCUMENT_MINIMUMS[profile])),
                    )
                )
            self.rules[profile] = SectionRule(allowed, required)

    def collect(self, value: dict[str, JSONValue], filename: str) -> None:
        identifier, profile = string(value["id"]), string(value["profile"])
        editorial = obj(value.get("editorial", {}))
        documents = obj(editorial.get("documents", {}))
        publishing = (
            self.mode == "publication" and identifier in self.selected and self.locale in LOCALES
        )
        if (
            publishing
            and self.locale not in documents
            and (documents or profile in DOCUMENT_MINIMUMS)
        ):
            code = {
                "catalog.regulatory-concept": "regulatory.publication_editorial",
                "knowledge.mesh-concept": "taxonomy.publication_editorial",
                "substance.chebi-class": "taxonomy.publication_editorial",
                "condition.monograph": "condition.publication_editorial",
                "life.taxon": "life.publication_editorial",
                "life.breed-classification": "life.publication_editorial",
            }.get(profile, "editorial.translation")
            self.errors.append(
                Diagnostic(
                    code,
                    filename,
                    "/editorial/documents/" + str(self.locale),
                    "Documento ausente no idioma solicitado",
                    related_id=identifier,
                )
            )
        if documents and not self.registry_present:
            self.errors.append(
                Diagnostic(
                    "editorial.registry_missing",
                    filename,
                    "/editorial/documents",
                    "Documentos exigem knowledge-taxonomies/_standards/sections.json",
                    related_id=identifier,
                )
            )
        if documents and profile not in self.rules:
            self.errors.append(
                Diagnostic(
                    "editorial.registry_rule",
                    filename,
                    "/profile",
                    "Perfil com documentos exige regra editorial",
                    related_id=identifier,
                )
            )
        owner = PurePosixPath(filename).parent
        source_ids = {string(obj(s)["id"]) for s in array(value.get("sources", []))}
        resources = self._resources(editorial, owner, filename, identifier, source_ids)
        document_ids: set[str] = set()
        for language, document in documents.items():
            item = obj(document)
            doc_id = string(item["id"])
            pointer = "/editorial/documents/" + language
            if doc_id in document_ids:
                self.errors.append(
                    Diagnostic(
                        "editorial.document_duplicate",
                        filename,
                        pointer + "/id",
                        "ID de documento repetido",
                        related_id=doc_id,
                    )
                )
            document_ids.add(doc_id)
            path = string(item["path"])
            if path != "_content/" + language + ".md":
                self.errors.append(
                    Diagnostic(
                        "editorial.document_path",
                        filename,
                        pointer + "/path",
                        "Caminho deve corresponder ao locale",
                    )
                )
                continue
            full = (owner / path).as_posix()
            self.registered.add(full)
            self._document(
                identifier,
                profile,
                language,
                item,
                full,
                resources,
                source_ids,
                publishing and language == self.locale,
            )

    def _resources(
        self,
        editorial: dict[str, JSONValue],
        owner: PurePosixPath,
        filename: str,
        identifier: str,
        source_ids: set[str],
    ) -> dict[str, MediaUse]:
        paths: dict[str, MediaUse] = {}
        resource_ids: set[str] = set()
        for index, entry in enumerate(array(editorial.get("resources", []))):
            resource = obj(entry)
            resource_id = string(resource["id"])
            pointer = f"/editorial/resources/{index}"
            if resource_id in resource_ids:
                self.errors.append(
                    Diagnostic(
                        "editorial.media_duplicate",
                        filename,
                        pointer + "/id",
                        "ID de recurso repetido",
                        related_id=resource_id,
                    )
                )
            resource_ids.add(resource_id)
            self._sources(
                array(resource.get("sourceIds", [])), source_ids, filename, pointer + "/sourceIds"
            )
            variants = [obj(v) for v in array(resource["variants"])]
            languages = [v.get("locale") for v in variants]
            if len(languages) != len(set(languages)) or (None in languages and len(variants) != 1):
                self.errors.append(
                    Diagnostic(
                        "editorial.variant_duplicate",
                        filename,
                        pointer + "/variants",
                        "Usar um recurso compartilhado ou variantes por locale distintas",
                        related_id=resource_id,
                    )
                )
            if resource["use"] == "decorative" and obj(resource.get("localizedContent", {})).get(
                "alt"
            ):
                self.errors.append(
                    Diagnostic(
                        "editorial.media_alt",
                        filename,
                        pointer,
                        "Imagem decorativa não declara alt informativo",
                        related_id=resource_id,
                    )
                )
            for variant in variants:
                path = string(variant["path"])
                try:
                    local = safe_relative(path)
                    if not path.startswith("_media/") or any(
                        p.startswith(("_", ".")) for p in local.parts[1:]
                    ):
                        raise InputError(
                            Diagnostic(
                                "path.escape",
                                filename,
                                pointer,
                                "Mídia deve pertencer a _media/ da entidade",
                            )
                        )
                    full = (owner / path).as_posix()
                    if full in paths:
                        self.errors.append(
                            Diagnostic(
                                "editorial.media_path_duplicate",
                                filename,
                                pointer,
                                "Arquivo declarado por mais de uma variante/recurso",
                                related_id=resource_id,
                            )
                        )
                    paths[full] = MediaUse(resource, variant)
                    self.registered.add(full)
                    fact = inspect_media(
                        self.root, full, string(resource["kind"]), string(variant["mimeType"])
                    )
                    fact.update(
                        {
                            "entityId": identifier,
                            "resourceId": resource_id,
                            "locale": variant.get("locale"),
                        }
                    )
                    if self.media_sink is not None:
                        self.media_sink(fact)
                except InputError as error:
                    self.errors.append(error.diagnostic)
        return paths

    def _sources(
        self,
        values: list[JSONValue],
        sources: set[str],
        file: str,
        pointer: str,
        line: int | None = None,
    ) -> set[str]:
        result: set[str] = set()
        for value in values:
            source_id = string(value)
            result.add(source_id)
            if source_id not in sources:
                self.errors.append(
                    Diagnostic(
                        "reference.source",
                        file,
                        pointer,
                        "Fonte local não encontrada",
                        line=line,
                        related_id=source_id,
                    )
                )
        return result

    def _document(
        self,
        identifier: str,
        profile: str,
        language: str,
        item: dict[str, JSONValue],
        full: str,
        resources: dict[str, MediaUse],
        sources: set[str],
        publishing: bool,
    ) -> None:
        try:
            with open_regular(self.root, full) as stream:
                if os.fstat(stream.fileno()).st_size > MAX_MARKDOWN_BYTES:
                    raise InputError(
                        Diagnostic("limit.markdown", full, "", "Tamanho Markdown excedido")
                    )
                data = stream.read(MAX_MARKDOWN_BYTES + 1)
                if len(data) > MAX_MARKDOWN_BYTES:
                    raise InputError(
                        Diagnostic("limit.markdown", full, "", "Tamanho Markdown excedido")
                    )
            text = data.decode("utf-8")
        except InputError as error:
            self.errors.append(error.diagnostic)
            return
        except UnicodeDecodeError:
            self.errors.append(
                Diagnostic("editorial.encoding", full, "", "Esperado Markdown UTF-8")
            )
            return
        rule = self.rules.get(profile, SectionRule(frozenset(), frozenset()))
        parser = ValidationMarkdown("commonmark", {"html": False})
        tokens = parser.parse(text)
        sections: dict[str, bool] = {}
        section_sources: dict[str, set[str]] = {}
        section_lines: dict[str, int] = {}
        fragments: list[tuple[str, int, str]] = []
        section = ""
        for index, token in enumerate(tokens):
            line = token.map[0] + 1 if token.map else 1
            if token.type == "heading_open" and token.tag == "h2":
                children = tokens[index + 1].children or []
                key = ""
                if len(children) == 3 and [c.type for c in children] == [
                    "link_open",
                    "text",
                    "link_close",
                ]:
                    href = children[0].attrGet("href") or ""
                    assert isinstance(href, str)
                    if re.fullmatch(r"#[a-z][A-Za-z0-9-]{0,79}", href):
                        key = href[1:]
                if not key:
                    self.errors.append(
                        Diagnostic(
                            "editorial.section_syntax",
                            full,
                            "",
                            "H2 exige um link de título para #sectionKey",
                            line=line,
                            related_id=identifier,
                        )
                    )
                elif key not in self.titles or key not in rule.allowed:
                    self.errors.append(
                        Diagnostic(
                            "editorial.section_unknown",
                            full,
                            "/sections/" + key,
                            "Seção não registrada/permitida pelo perfil",
                            line=line,
                            related_id=identifier,
                        )
                    )
                elif key in sections:
                    self.errors.append(
                        Diagnostic(
                            "editorial.section_duplicate",
                            full,
                            "/sections/" + key,
                            "Seção repetida",
                            line=line,
                            related_id=identifier,
                        )
                    )
                sections[key] = False
                section_lines[key] = line
                section = key
            if token.type == "inline":
                heading = index > 0 and tokens[index - 1].type == "heading_open"
                if heading and tokens[index - 1].tag == "h2":
                    continue
                if heading:
                    self._links(
                        token,
                        full,
                        identifier,
                        language,
                        section,
                        line,
                        resources,
                        sources,
                        section_sources,
                        fragments,
                        publishing,
                    )
                    continue
                if token.content.strip():
                    if not section:
                        self.errors.append(
                            Diagnostic(
                                "editorial.section_missing",
                                full,
                                "",
                                "Conteúdo deve pertencer a uma seção H2",
                                line=line,
                                related_id=identifier,
                            )
                        )
                    else:
                        sections[section] = True
                self._links(
                    token,
                    full,
                    identifier,
                    language,
                    section,
                    line,
                    resources,
                    sources,
                    section_sources,
                    fragments,
                    publishing,
                )
            elif token.type in ("fence", "code_block", "hr"):
                if section:
                    if token.type != "hr" and token.content.strip():
                        sections[section] = True
                else:
                    self.errors.append(
                        Diagnostic(
                            "editorial.section_missing",
                            full,
                            "",
                            "Bloco deve pertencer a uma seção H2",
                            line=line,
                            related_id=identifier,
                        )
                    )
        for key, values in obj(item.get("sectionSources", {})).items():
            if key not in sections:
                self.errors.append(
                    Diagnostic(
                        "editorial.source_section",
                        full,
                        "/sections/" + key,
                        "Fonte atribuída a seção ausente",
                        related_id=identifier,
                    )
                )
            section_sources.setdefault(key, set()).update(
                self._sources(
                    array(values), sources, full, "/sections/" + key, section_lines.get(key)
                )
            )
        for target, line, current in fragments:
            if target not in sections:
                self.errors.append(
                    Diagnostic(
                        "editorial.fragment",
                        full,
                        "/sections/" + current,
                        "Âncora de seção inexistente",
                        line=line,
                        related_id=target,
                    )
                )
        if publishing:
            if item["status"] != "reviewed":
                self.errors.append(
                    Diagnostic(
                        "editorial.review",
                        full,
                        "",
                        "Documento publicado exige revisão explícita",
                        related_id=identifier,
                    )
                )
            for key in sorted(rule.required - sections.keys()):
                self.errors.append(
                    Diagnostic(
                        "editorial.required_section",
                        full,
                        "/sections/" + key,
                        "Seção obrigatória ausente",
                        related_id=identifier,
                    )
                )
            for key in sections:
                if language not in self.titles.get(key, ()):
                    self.errors.append(
                        Diagnostic(
                            "editorial.title_translation",
                            full,
                            "/sections/" + key,
                            "Título do registro ausente no locale",
                            line=section_lines[key],
                            related_id=identifier,
                        )
                    )
                if key in rule.required and not sections[key]:
                    self.errors.append(
                        Diagnostic(
                            "editorial.section_empty",
                            full,
                            "/sections/" + key,
                            "Seção obrigatória sem conteúdo",
                            line=section_lines[key],
                            related_id=identifier,
                        )
                    )
            used = set().union(
                *(values for key, values in section_sources.items() if key != "references")
            )
            bibliography = section_sources.get("references", set())
            if not used <= bibliography or (profile == "condition.monograph" and not bibliography):
                self.errors.append(
                    Diagnostic(
                        "editorial.bibliography",
                        full,
                        "/sections/references",
                        "Referências devem listar as fontes utilizadas",
                        related_id=identifier,
                    )
                )
            if profile in (
                "condition.monograph",
                "knowledge.mesh-concept",
            ) and not section_sources.get("description"):
                self.errors.append(
                    Diagnostic(
                        "editorial.section_source",
                        full,
                        "/sections/description",
                        "Descrição exige fonte associada à seção",
                        related_id=identifier,
                    )
                )

    def _links(
        self,
        token: Token,
        file: str,
        identifier: str,
        language: str,
        section: str,
        line: int,
        resources: dict[str, MediaUse],
        sources: set[str],
        section_sources: dict[str, set[str]],
        fragments: list[tuple[str, int, str]],
        publishing: bool,
    ) -> None:
        pointer = "/sections/" + section
        for child in token.children or []:
            if child.type not in ("link_open", "image"):
                continue
            image = child.type == "image"
            href = child.attrGet("src" if image else "href") or ""
            assert isinstance(href, str)
            try:
                parsed = urlsplit(href)
                if re.search(r"%(?![0-9A-Fa-f]{2})", href):
                    raise ValueError("Escape percentual inválido")
                if parsed.scheme in ("http", "https") and valid_uri(href):
                    if image:
                        self.errors.append(
                            Diagnostic(
                                "editorial.remote_media",
                                file,
                                pointer,
                                "Imagem de pacote deve ser local",
                                line=line,
                                related_id=identifier,
                            )
                        )
                    continue
                if (
                    parsed.scheme in ("source", "entity")
                    and not image
                    and not parsed.query
                    and not parsed.fragment
                ):
                    target = parsed.path
                    if self.catalog.store.errors(
                        "contracts/knowledge/common/id.schema.json", target, file
                    ):
                        raise ValueError("ID inválido no link")
                    if parsed.scheme == "source":
                        section_sources.setdefault(section, set()).update(
                            self._sources([target], sources, file, pointer, line)
                        )
                    else:
                        self.links.append(
                            EntityLink(identifier, language, target, file, section, line)
                        )
                    continue
                if href.startswith("#") and not image:
                    fragments.append((href[1:], line, section))
                    continue
                if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment:
                    raise ValueError("Esquema ou URL fora do contrato")
                decoded = unquote(href, errors="strict")
                if not decoded.startswith("../_media/"):
                    raise ValueError("Referência deve apontar à mídia da entidade")
                local = safe_relative(decoded[3:])
                target_path = (PurePosixPath(file).parent.parent / local.as_posix()).as_posix()
                media = resources.get(target_path)
                if media is None:
                    self.errors.append(
                        Diagnostic(
                            "editorial.media_missing",
                            file,
                            pointer,
                            "Mídia local não declarada",
                            line=line,
                            related_id=identifier,
                        )
                    )
                    continue
                resource, variant = media.resource, media.variant
                if image and resource["kind"] != "image":
                    self.errors.append(
                        Diagnostic(
                            "editorial.media_usage",
                            file,
                            pointer,
                            "Imagem inline exige recurso image",
                            line=line,
                            related_id=string(resource["id"]),
                        )
                    )
                if publishing:
                    self._media_publication(
                        resource, variant, language, image, child.content, file, pointer, line
                    )
            except ValueError, UnicodeDecodeError, InputError:
                self.errors.append(
                    Diagnostic(
                        "editorial.url",
                        file,
                        pointer,
                        "Destino de link fora do contrato: " + href[:200],
                        line=line,
                        related_id=identifier,
                    )
                )

    def _media_publication(
        self,
        resource: dict[str, JSONValue],
        variant: dict[str, JSONValue],
        language: str,
        image: bool,
        alt: str,
        file: str,
        pointer: str,
        line: int,
    ) -> None:
        identifier = string(resource["id"])

        def error(code: str, message: str) -> None:
            self.errors.append(
                Diagnostic(code, file, pointer, message, line=line, related_id=identifier)
            )

        if variant.get("locale") not in (None, language):
            error("editorial.media_translation", "Variante não corresponde ao locale solicitado")
        if not resource.get("creators") or not resource.get("license"):
            error("editorial.media_rights", "Recurso publicado exige criadores e licença")
        localized = obj(resource.get("localizedContent", {}))
        if resource["kind"] == "image":
            if resource["use"] == "informative":
                if language not in obj(localized.get("alt", {})) or (image and not alt.strip()):
                    error(
                        "editorial.media_alt",
                        "Imagem informativa exige alt no locale e no uso inline",
                    )
            elif image and alt.strip():
                error("editorial.media_alt", "Imagem decorativa exige alt vazio no uso inline")
        elif language not in obj(localized.get("caption", {})):
            error("editorial.media_caption", "Recurso exige legenda no idioma solicitado")

    def resolve(self, entities: Mapping[str, Entity]) -> list[Diagnostic]:
        for link in self.links:
            if link.target not in entities:
                self.errors.append(
                    Diagnostic(
                        "reference.missing",
                        link.file,
                        "/sections/" + link.section,
                        "Entidade de destino não encontrada",
                        line=link.line,
                        related_id=link.target,
                    )
                )
            if (
                self.mode == "publication"
                and link.owner in self.selected
                and link.locale == self.locale
                and link.target not in self.selected
            ):
                self.errors.append(
                    Diagnostic(
                        "publication.dependency",
                        link.file,
                        "/sections/" + link.section,
                        "Dependência editorial precisa pertencer à seleção",
                        line=link.line,
                        related_id=link.target,
                    )
                )
        return self.errors
