from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError
from referencing import Registry, Resource
from referencing.exceptions import Unresolvable
from referencing.jsonschema import DRAFT202012

from tools.io import Diagnostic, InputError, JSONValue, pointer_part, read_json, safe_relative

DRAFT = "https://json-schema.org/draft/2020-12/schema"
LOCALES = ("pt-BR", "pt-PT", "gn-PY", "en-US", "es-ES", "fr-FR")
FORMATS = FormatChecker(["date"])


@FORMATS.checks("uri", raises=ValueError)
def valid_uri(value: object) -> bool:
    if not isinstance(value, str):
        return True  # O keyword type trata valores não textuais.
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
    def __init__(self, root: Path, *, include_tests: bool = False) -> None:
        self.root = root.absolute()
        self.documents: dict[str, dict[str, JSONValue]] = {}
        self.paths: dict[str, str] = {}
        folders = [
            self.root / "contracts/knowledge",
            self.root / "src/vet_knowledge/contracts/validation",
        ]
        if include_tests:
            folders.append(self.root / "tests/contracts")
        for folder in folders:
            for path in sorted(folder.rglob("*.schema.json")):
                relative = path.relative_to(self.root).as_posix()
                raw = read_json(self.root, relative)
                if not isinstance(raw, dict) or raw.get("$schema") != DRAFT:
                    raise InputError(
                        Diagnostic("schema.draft", relative, "", "Esperado schema Draft 2020-12")
                    )
                try:
                    Draft202012Validator.check_schema(raw)
                except SchemaError as error:
                    raise InputError(
                        Diagnostic("schema.invalid", relative, "", str(error))
                    ) from error
                self.documents[path.as_uri()] = raw
                self.paths[path.as_uri()] = relative
        if not self.documents:
            raise InputError(Diagnostic("schema.empty", ".", "", "Nenhum schema encontrado"))
        resources: list[tuple[str, Resource[bool | Mapping[str, object]]]] = [
            (uri, Resource.from_contents(document, default_specification=DRAFT202012))
            for uri, document in self.documents.items()
        ]
        self.registry: Registry[bool | Mapping[str, object]] = Registry().with_resources(resources)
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

    def relative(self, uri: str) -> str:
        return self.paths.get(uri, ".")

    def validator(self, relative: str) -> Draft202012Validator:
        path = self.root / safe_relative(relative)
        if path.as_uri() not in self.documents:
            raise InputError(Diagnostic("schema.reference", relative, "", "Schema não registrado"))
        return Draft202012Validator(
            {"$ref": path.as_uri()}, registry=self.registry, format_checker=FORMATS
        )

    def errors(self, relative: str, value: JSONValue, filename: str) -> list[Diagnostic]:
        errors: list[Diagnostic] = []
        for error in self.validator(relative).iter_errors(value):
            pointer = "".join("/" + pointer_part(part) for part in error.absolute_path)
            keyword = re.sub(r"(?<!^)(?=[A-Z])", "_", error.validator or "invalid").lower()
            errors.append(Diagnostic("schema." + keyword, filename, pointer, error.message[:1000]))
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
        self._load(store.root / "contracts/knowledge/profiles.json")
        if extra_registry_path is not None:
            self._load(extra_registry_path)

    def _load(self, path: Path) -> None:
        store = self.store
        relative = path.relative_to(store.root).as_posix()
        raw = read_json(store.root, relative)
        errors = store.errors("contracts/knowledge/registry.schema.json", raw, relative)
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
            store.validator(schema)
            self.bindings[name] = Binding(name, int(version), schema)


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    try:
        store = SchemaStore(root, include_tests=True)
        Catalog(store)
        Catalog(store, root / "tests/contracts/profiles.json")
        raw = read_json(root, "contracts/knowledge/standards.lock.json")
        errors = store.errors(
            "contracts/knowledge/standards-lock.schema.json",
            raw,
            "contracts/knowledge/standards.lock.json",
        )
        if errors:
            raise InputError(errors[0])
    except InputError as error:
        print(error.diagnostic.to_dict())
        return 1
    print(f"PASS: {len(store.documents)} schemas, referências locais e registros")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
