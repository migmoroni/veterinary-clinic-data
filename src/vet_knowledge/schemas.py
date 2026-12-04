from __future__ import annotations

import re
import weakref
from collections.abc import Iterator, Mapping
from contextlib import ExitStack
from dataclasses import dataclass
from importlib.resources import as_file, files
from pathlib import Path
from types import TracebackType
from typing import Self
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError
from referencing import Registry, Resource
from referencing.exceptions import Unresolvable
from referencing.jsonschema import DRAFT202012

from vet_knowledge.io import (
    Diagnostic,
    InputError,
    JSONValue,
    pointer_part,
    read_json,
    safe_relative,
)
from vet_knowledge.model import Locale

DRAFT = "https://json-schema.org/draft/2020-12/schema"
LOCALES: tuple[Locale, ...] = ("pt-BR", "pt-PT", "gn-PY", "en-US", "es-ES", "fr-FR")
FORMATS = FormatChecker(["date"])


@FORMATS.checks("uri", raises=ValueError)
def valid_uri(value: object) -> bool:
    if not isinstance(value, str):
        return True
    if not value.isascii() or re.search(r"[^A-Za-z0-9:/?#\[\]@!$&\'()*+,;=._~%\-]", value):
        return False
    if re.search(r"%(?![0-9A-Fa-f]{2})", value):
        return False
    parsed = urlsplit(value)
    if parsed.scheme in ("http", "https"):
        return bool(parsed.hostname) and (parsed.port is None or 0 < parsed.port <= 65535)
    if parsed.scheme == "urn":
        return re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{1,31}:.+", parsed.path) is not None
    return False


def objects(value: JSONValue) -> Iterator[dict[str, JSONValue]]:
    if isinstance(value, dict):
        yield value
        for item in value.values():
            yield from objects(item)
    elif isinstance(value, list):
        for item in value:
            yield from objects(item)


class SchemaStore:
    """Installed contracts; explicit trusted directories are used only by tooling/tests."""

    def __init__(self, root: Path | None = None, *, fixture_root: Path | None = None) -> None:
        self._resources = ExitStack()
        self._finalizer = weakref.finalize(self, self._resources.close)
        self.root = (
            root
            if root is not None
            else self._resources.enter_context(as_file(files("vet_knowledge")))
        ).absolute()
        self.fixture_root = fixture_root.absolute() if fixture_root is not None else None
        self.documents: dict[str, dict[str, JSONValue]] = {}
        self.paths: dict[str, str] = {}
        folders = [(self.root, "contracts/knowledge"), (self.root, "contracts/validation")]
        if self.fixture_root is not None:
            folders.append((self.fixture_root, "tests/contracts"))
        try:
            for base, folder in folders:
                for path in sorted((base / folder).rglob("*.schema.json")):
                    relative = path.relative_to(base).as_posix()
                    raw = read_json(base, relative)
                    if not isinstance(raw, dict) or raw.get("$schema") != DRAFT:
                        raise InputError(
                            Diagnostic(
                                "schema.draft", relative, "", "Esperado schema Draft 2020-12"
                            )
                        )
                    try:
                        Draft202012Validator.check_schema(raw)
                    except SchemaError as error:
                        raise InputError(
                            Diagnostic("schema.invalid", relative, "", str(error))
                        ) from error
                    uri = (self.root / relative).as_uri()
                    self.documents[uri] = raw
                    self.paths[uri] = relative
            if not self.documents:
                raise InputError(Diagnostic("schema.empty", ".", "", "Nenhum schema encontrado"))
            resources: list[tuple[str, Resource[bool | Mapping[str, object]]]] = [
                (uri, Resource.from_contents(document, default_specification=DRAFT202012))
                for uri, document in self.documents.items()
            ]
            self.registry: Registry[bool | Mapping[str, object]] = Registry().with_resources(
                resources
            )
            for uri, document in self.documents.items():
                for item in objects(document):
                    if "format" in item and item["format"] not in ("date", "uri"):
                        raise InputError(
                            Diagnostic(
                                "schema.format",
                                self.relative(uri),
                                "",
                                "Formato sem verificador explícito",
                            )
                        )
                    if "$id" in item or "$dynamicRef" in item:
                        raise InputError(
                            Diagnostic(
                                "schema.reference",
                                self.relative(uri),
                                "",
                                "Schemas locais não redefinem base nem usam referências dinâmicas",
                            )
                        )
                    if "$ref" in item:
                        reference = item["$ref"]
                        if (
                            not isinstance(reference, str)
                            or ":" in reference
                            or "\\" in reference
                            or reference.startswith("/")
                        ):
                            raise InputError(
                                Diagnostic(
                                    "schema.reference",
                                    self.relative(uri),
                                    "",
                                    "Referência deve resolver em schema local registrado",
                                )
                            )
                        try:
                            self.registry.resolver(uri).lookup(reference)
                        except (Unresolvable, ValueError) as error:
                            raise InputError(
                                Diagnostic(
                                    "schema.reference",
                                    self.relative(uri),
                                    "",
                                    "Referência local não resolvida: " + reference,
                                )
                            ) from error
        except BaseException:
            self.close()
            raise

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        self._finalizer()

    def read(self, relative: str) -> JSONValue:
        safe_relative(relative)
        if relative.startswith("contracts/"):
            return read_json(self.root, relative)
        if relative.startswith("tests/contracts/") and self.fixture_root is not None:
            return read_json(self.fixture_root, relative)
        raise InputError(
            Diagnostic("schema.reference", relative, "", "Recurso contratual não registrado")
        )

    def relative(self, uri: str) -> str:
        return self.paths.get(uri, ".")

    def validator(self, relative: str) -> Draft202012Validator:
        uri = (self.root / safe_relative(relative)).as_uri()
        if uri not in self.documents:
            raise InputError(Diagnostic("schema.reference", relative, "", "Schema não registrado"))
        return Draft202012Validator({"$ref": uri}, registry=self.registry, format_checker=FORMATS)

    def errors(self, relative: str, value: JSONValue, filename: str) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        for error in self.validator(relative).iter_errors(value):
            pointer = "".join("/" + pointer_part(part) for part in error.absolute_path)
            keyword = re.sub(r"(?<!^)(?=[A-Z])", "_", error.validator or "invalid").lower()
            # Combinators otherwise include the entire instance in jsonschema's message.
            # Report the constraint at its pointer without dumping an authored object.
            message = {
                "not": "Valor contém uma estrutura proibida neste contexto",
                "any_of": "Valor não atende a nenhuma das alternativas permitidas",
                "one_of": "Valor deve atender a exatamente uma das alternativas permitidas",
                "contains": "Lista não contém o item exigido",
            }.get(keyword, error.message)
            errors.append(Diagnostic("schema." + keyword, filename, pointer, message))
            if len(errors) >= 1000:
                errors.append(
                    Diagnostic("limit.diagnostics", filename, "", "Limite de diagnósticos excedido")
                )
                break
        return errors


@dataclass(frozen=True)
class Binding:
    profile: str
    version: int
    schema: str


class Catalog:
    def __init__(self, store: SchemaStore, extra_registry_path: Path | None = None) -> None:
        self.store = store
        self.bindings: dict[str, Binding] = {}
        self._load("contracts/knowledge/profiles.json")
        if extra_registry_path is not None:
            if store.fixture_root is None:
                raise ValueError("Registro de teste exige raiz de fixtures explícita")
            self._load(extra_registry_path.relative_to(store.fixture_root).as_posix())

    def _load(self, relative: str) -> None:
        raw = self.store.read(relative)
        errors = self.store.errors("contracts/knowledge/registry.schema.json", raw, relative)
        if errors:
            raise InputError(errors[0])
        assert isinstance(raw, dict) and isinstance(raw["profiles"], list)
        for index, entry in enumerate(raw["profiles"]):
            assert isinstance(entry, dict)
            name, version, schema = entry["profile"], entry["schemaVersion"], entry["schema"]
            assert (
                isinstance(name, str)
                and isinstance(version, (int, float))
                and isinstance(schema, str)
            )
            if name in self.bindings:
                raise InputError(
                    Diagnostic(
                        "profile.duplicate",
                        relative,
                        f"/profiles/{index}",
                        "Perfil já registrado",
                        related_id=name,
                    )
                )
            self.store.validator(schema)
            self.bindings[name] = Binding(name, int(version), schema)
