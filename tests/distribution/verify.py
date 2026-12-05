from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from vet_knowledge.api import AuthoringRequest, PublicationRequest, validate
from vet_knowledge.identity import Identity
from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.schemas import LOCALES


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description="Conferir casos da entrega instalada")
    parser.add_argument("--descriptor", type=Path, required=True)
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    descriptor = obj(read_json(args.descriptor.parent, args.descriptor.name))
    identity = obj(descriptor["identity"])
    expected_identity = Identity.from_dict(identity)
    spec = obj(read_json(base, "cases.json"))
    cases = spec["cases"]
    assert isinstance(cases, list) and cases
    for raw in cases:
        case = obj(raw)
        root = base / str(case["root"])
        payload: dict[str, JSONValue] = {
            "protocolVersion": 1,
            "action": "validate",
            "root": str(root),
            "mode": case["mode"],
            "expectedIdentity": identity,
        }
        arguments = ["validate", "--root", str(root), "--mode", str(case["mode"])]
        request: AuthoringRequest | PublicationRequest = AuthoringRequest(root)
        if case["mode"] == "publication":
            ids = case["ids"]
            assert isinstance(ids, list) and all(isinstance(i, str) for i in ids)
            locale = next(language for language in LOCALES if language == case["locale"])
            payload.update(ids=ids, locale=locale)
            arguments.extend(["--locale", locale])
            for identifier in ids:
                arguments.extend(["--id", str(identifier)])
            request = PublicationRequest(root, tuple(map(str, ids)), locale)
        expected: dict[str, JSONValue] = {
            "protocolVersion": 1,
            "status": "valid" if case["exitCode"] == 0 else "invalid",
            "identity": identity,
            "report": case["report"],
        }
        actual = validate(request, expected_identity=expected_identity).to_dict()
        if actual != expected:
            raise ValueError("API divergente no caso " + str(case["name"]))
        for command, content in ((arguments, None), (["request"], json.dumps(payload))):
            result = subprocess.run(
                [sys.executable, "-I", "-B", "-m", "vet_knowledge", *command],
                input=content,
                capture_output=True,
                text=True,
                cwd=base,
                timeout=60,
                check=False,
            )
            actual_json: object = json.loads(result.stdout)
            if result.returncode != case["exitCode"] or actual_json != expected or result.stderr:
                raise ValueError("CLI divergente no caso " + str(case["name"]))
    print(json.dumps({"valid": True, "cases": len(cases), "interfaces": 3}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
