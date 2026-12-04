from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from tools.handoff import fingerprint
from tools.reading import Reader
from vet_knowledge.io import Diagnostic, InputError, JSONValue

REPO = Path(__file__).resolve().parents[1]


def main() -> int:
    roots = [REPO / "knowledge", REPO / "knowledge-test"]
    roots.extend(p for p in sorted((REPO / "authoring/examples").glob("**/knowledge")))
    roots.append(REPO / "tests/fixtures/reading-regulation/knowledge")
    reports: list[JSONValue] = []
    seen: dict[str, set[str]] = defaultdict(set)
    for root in roots:
        print("START " + str(root.relative_to(REPO)), flush=True)
        with Reader(root) as reader:
            proof = reader.prove()
        if root == REPO / "knowledge-test" and not all(proof.witnesses.values()):
            raise InputError(
                Diagnostic("reading.witness", ".", "", "Testemunho de relação ausente")
            )
        for profile, fields in proof.fields.items():
            seen[profile].update(fields)
        reports.append(
            {
                "root": root.relative_to(REPO).as_posix(),
                "entities": proof.entities,
                "profiles": dict(proof.profiles),
                "references": proof.references,
                "jsonBytes": proof.json_bytes,
                "mediaBytes": proof.media_bytes,
                "openedManifestCount": len(proof.inputs),
                "maxTemporaryBytesObserved": proof.temporary_bytes,
                "witnesses": dict(proof.witnesses),
            }
        )
    fields_result: dict[str, JSONValue] = {}
    for profile, keys in sorted(seen.items()):
        fields_result[profile] = [key for key in sorted(keys)]
    result: dict[str, JSONValue] = {
        "valid": True,
        "contractDigest": fingerprint(),
        "reports": reports,
        "fields": fields_result,
    }
    destination = REPO / ".work/evidence/phase10/reading.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print("PASS: fontes originais, projeções e relações conferidas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
