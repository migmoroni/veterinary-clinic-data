from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from markdown_it import MarkdownIt

from tools.reading_source import obj
from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.schemas import Catalog, SchemaStore

REPO = Path(__file__).resolve().parents[1]
LOCK = "tests/reading/source.lock.json"


def contract() -> dict[str, JSONValue]:
    paths = sorted((REPO / "src/vet_knowledge/contracts/knowledge").rglob("*.json"))
    paths.extend(
        REPO / p
        for p in (
            "tests/reading/types.json",
            "tests/reading/project.sql",
            "tests/reading/witnesses.sql",
            "tests/scale/budget.json",
            "knowledge-taxonomies/_standards/sections.json",
            "authoring/field-labels.json",
        )
    )
    files: dict[str, JSONValue] = {
        p.relative_to(REPO).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths
    }
    catalog = Catalog(SchemaStore())
    profiles: dict[str, JSONValue] = {
        name: {"schemaVersion": binding.version, "schema": "src/vet_knowledge/" + binding.schema}
        for name, binding in sorted(catalog.bindings.items())
    }
    return {"schemaVersion": 1, "files": files, "profiles": profiles}


def fingerprint() -> str:
    return hashlib.sha256(json.dumps(contract(), sort_keys=True).encode()).hexdigest()


def check() -> list[str]:
    errors: list[str] = []
    if read_json(REPO, LOCK) != contract():
        errors.append("Lock do contrato diverge dos schemas/projeções atuais")
    types = obj(obj(read_json(REPO, "tests/reading/types.json"))["profiles"])
    catalog = Catalog(SchemaStore())
    for profile, binding in catalog.bindings.items():
        raw = obj(catalog.store.read(binding.schema))
        clauses = raw["allOf"]
        assert isinstance(clauses, list)
        fields = obj(obj(obj(obj(clauses[1])["properties"])["data"])["properties"])
        if set(fields) != set(obj(obj(types[profile])["data"])):
            errors.append("Campos da projeção divergentes: " + profile)
    report_path = REPO / ".work/evidence/phase10/reading.json"
    if not report_path.is_file():
        errors.append("Evidência de leitura direta ausente; execute check:duckdb")
    else:
        report = obj(read_json(REPO, ".work/evidence/phase10/reading.json"))
        if report.get("valid") is not True or report.get("contractDigest") != fingerprint():
            errors.append("Evidência de leitura ausente, inválida ou desatualizada")
        reports = report["reports"]
        assert isinstance(reports, list)
        witnesses = [obj(item) for item in reports if obj(item).get("root") == "knowledge-test"]
        if len(witnesses) != 1 or not all(obj(witnesses[0]["witnesses"]).values()):
            errors.append("Testemunhos SQL da composição de teste ausentes")
        seen = obj(report["fields"])
        for profile in catalog.bindings:
            actual = seen.get(profile, [])
            assert isinstance(actual, list)
            if set(obj(obj(types[profile])["data"])) - set(map(str, actual)):
                errors.append("Campo de domínio sem testemunho: " + profile)
    document = REPO / "docs/knowledge-source-contract.md"
    if not document.is_file():
        errors.append("Contrato de handoff ausente")
    else:
        for token in MarkdownIt("commonmark").parse(document.read_text()):
            for child in token.children or []:
                if child.type != "link_open":
                    continue
                href = child.attrGet("href")
                if isinstance(href, str) and href and ":" not in href and not href.startswith("#"):
                    if not (document.parent / href.split("#", 1)[0]).exists():
                        errors.append("Link local ausente: " + href)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Conferir a entrega do contrato de autoria")
    parser.add_argument("--write-lock", action="store_true")
    args = parser.parse_args()
    if args.write_lock:
        (REPO / LOCK).write_text(json.dumps(contract(), ensure_ascii=False, indent=2) + "\n")
        return 0
    errors = check()
    print(json.dumps({"valid": not errors, "errors": errors}, ensure_ascii=False))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
