from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from tools.io import Diagnostic, InputError, JSONValue, read_json
from tools.schemas import LOCALES, Catalog, SchemaStore
from tools.validation import validate

REPO = Path(__file__).resolve().parents[1]
REVIEW = "docs/plans/knowledge-reform/preservation-review.json"
ROOTS = ("knowledge", "knowledge-test")


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def items(value: JSONValue) -> list[JSONValue]:
    assert isinstance(value, list)
    return value


def text(value: JSONValue) -> str:
    assert isinstance(value, str)
    return value


def digest(value: JSONValue) -> str:
    content = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(content.encode()).hexdigest()


def manifest_paths(root: Path) -> dict[str, str]:
    paths: dict[str, str] = {}
    for path in sorted(root.rglob("_entity.json")):
        relative = path.relative_to(root).as_posix()
        value = obj(read_json(root, relative))
        identifier = text(value["id"])
        if identifier in paths:
            raise InputError(
                Diagnostic("id.duplicate", relative, "/id", "ID repetido", related_id=identifier)
            )
        paths[identifier] = relative
    return paths


def pointer_value(value: JSONValue, pointer: str) -> JSONValue:
    current = value
    for part in pointer.removeprefix("/").split("/"):
        key = part.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict):
            current = current[key]
        elif isinstance(current, list) and key.isdecimal():
            current = current[int(key)]
        else:
            raise KeyError(pointer)
    return current


def audit_preservation(repo: Path, store: SchemaStore) -> list[Diagnostic]:
    review = obj(read_json(repo, REVIEW))
    errors = store.errors("tests/contracts/corpus-review.schema.json", review, REVIEW)
    if errors:
        return errors
    paths = {name: manifest_paths(repo / name) for name in ROOTS}
    expected_official = {
        text(obj(entry)["id"])
        for entry in items(review["entities"])
        if obj(entry)["root"] == "knowledge"
    }
    for entry in items(review["entities"]):
        witness = obj(entry)
        name, identifier = text(witness["root"]), text(witness["id"])
        relative = paths[name].get(identifier)
        if relative is None:
            errors.append(
                Diagnostic(
                    "corpus.entity_missing",
                    name,
                    "",
                    "Entidade revisada ausente",
                    related_id=identifier,
                )
            )
            continue
        value = obj(read_json(repo / name, relative))
        if value["profile"] != witness["profile"]:
            errors.append(
                Diagnostic(
                    "corpus.profile",
                    name + "/" + relative,
                    "/profile",
                    "Perfil diverge da revisão",
                    related_id=identifier,
                )
            )
        localized = obj(value["localizedContent"])
        if digest(localized["name"]) != witness["nameDigest"]:
            errors.append(
                Diagnostic(
                    "corpus.names",
                    name + "/" + relative,
                    "/localizedContent/name",
                    "Nomes divergem da revisão",
                    related_id=identifier,
                )
            )
        for fact in items(witness["facts"]):
            assertion = obj(fact)
            pointer = text(assertion["pointer"])
            try:
                matches = pointer_value(value, pointer) == assertion["value"]
            except KeyError, IndexError:
                matches = False
            if not matches:
                errors.append(
                    Diagnostic(
                        "corpus.fact",
                        name + "/" + relative,
                        pointer,
                        "Informação diverge da revisão semântica",
                        related_id=identifier,
                    )
                )
        if (
            name == "knowledge-test"
            and identifier not in expected_official
            and identifier in paths["knowledge"]
        ):
            errors.append(
                Diagnostic(
                    "corpus.test_in_official",
                    "knowledge",
                    "/id",
                    "Exemplo demonstrativo presente na fonte oficial",
                    related_id=identifier,
                )
            )
    for entry in items(review["retired"]):
        identifier = text(obj(entry)["id"])
        for name in ROOTS:
            if identifier in paths[name]:
                errors.append(
                    Diagnostic(
                        "corpus.retired",
                        name,
                        "/id",
                        "Marcador substituído não pertence ao acervo",
                        related_id=identifier,
                    )
                )
    for entry in items(review["documents"]):
        witness = obj(entry)
        identifier, locale = text(witness["id"]), text(witness["locale"])
        relative = paths["knowledge-test"].get(identifier)
        if relative is None:
            errors.append(
                Diagnostic(
                    "corpus.document_owner",
                    "knowledge-test",
                    "",
                    "Proprietário de texto ausente",
                    related_id=identifier,
                )
            )
            continue
        folder = Path(relative).parent
        document = repo / "knowledge-test" / folder / "_content" / (locale + ".md")
        if not document.is_file() or document.is_symlink():
            errors.append(
                Diagnostic(
                    "corpus.document_missing",
                    str(folder),
                    "",
                    "Documento demonstrativo ausente",
                    related_id=identifier,
                )
            )
            continue
        content = document.read_text()
        if not all(text(paragraph) in content for paragraph in items(witness["paragraphs"])):
            errors.append(
                Diagnostic(
                    "corpus.document_content",
                    str(document.relative_to(repo)),
                    "",
                    "Texto demonstrativo não preservado",
                    related_id=identifier,
                )
            )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Gates dos acervos oficial e de teste")
    parser.add_argument("mode", choices=("corpus", "publication"))
    args = parser.parse_args()
    store = SchemaStore(REPO, include_tests=True)
    catalog = Catalog(store)
    errors: list[Diagnostic] = []
    reports: list[JSONValue] = []
    try:
        for name in ROOTS:
            report = validate(REPO / name, catalog)
            errors.extend(report.diagnostics)
            reports.append({"root": name, **report.to_dict()})
        labels = read_json(REPO, "authoring/field-labels.json")
        errors.extend(
            store.errors(
                "contracts/knowledge/field-labels.schema.json",
                labels,
                "authoring/field-labels.json",
            )
        )
        if not errors and args.mode == "corpus":
            errors.extend(audit_preservation(REPO, store))
        if not errors and args.mode == "publication":
            selection = obj(read_json(REPO, "tests/corpus/publication.json"))
            errors.extend(
                store.errors(
                    "tests/contracts/publication-selection.schema.json",
                    selection,
                    "tests/corpus/publication.json",
                )
            )
            if errors:
                raise InputError(errors[0])
            for name in ROOTS:
                identifiers = (
                    tuple(manifest_paths(REPO / name))
                    if name == "knowledge-test"
                    else tuple(text(identifier) for identifier in items(selection[name]))
                )
                for locale in LOCALES:
                    report = validate(
                        REPO / name, catalog, mode="publication", ids=identifiers, locale=locale
                    )
                    errors.extend(report.diagnostics)
                    reports.append({"root": name, "locale": locale, **report.to_dict()})
            all_ids = tuple(manifest_paths(REPO / "knowledge"))
            for locale in LOCALES:
                report = validate(
                    REPO / "knowledge", catalog, mode="publication", ids=all_ids, locale=locale
                )
                reports.append(
                    {
                        "root": "knowledge",
                        "locale": locale,
                        "selection": "whole-corpus-readiness",
                        **report.to_dict(),
                    }
                )
    except InputError as error:
        errors.append(error.diagnostic)
    result: dict[str, JSONValue] = {
        "mode": args.mode,
        "valid": not errors,
        "reports": reports,
        "diagnostics": [error.to_dict() for error in errors],
    }
    print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
