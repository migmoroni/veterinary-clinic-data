from __future__ import annotations

import argparse
import json
import sys
from contextlib import ExitStack
from pathlib import Path
from typing import Never

from vet_knowledge.api import (
    AuthoringRequest,
    IdentityMismatch,
    InvocationError,
    PublicationRequest,
    validate,
)
from vet_knowledge.identity import Identity, describe, installed_identity
from vet_knowledge.inventory import MediaInventory
from vet_knowledge.io import Diagnostic, InputError, JSONValue, decode_json, open_regular
from vet_knowledge.schemas import LOCALES, SchemaStore


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> Never:
        raise InvocationError(Diagnostic("invocation.options", ".", "", message))


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def configuration() -> dict[str, JSONValue]:
    with SchemaStore() as store:
        raw = store.read("contracts/validation/protocol.json")
        errors = store.errors("contracts/validation/protocol.schema.json", raw, ".")
        if errors:
            raise RuntimeError("Configuração instalada inválida")
        return obj(raw)


def read_limited(limit: int) -> bytes:
    content = sys.stdin.buffer.read(limit + 1)
    if len(content) > limit:
        raise InvocationError(
            Diagnostic("invocation.bytes", ".", "", "Pedido excede limite de bytes")
        )
    return content


def process(limits: dict[str, JSONValue]) -> tuple[dict[str, JSONValue], int]:
    parser = Parser(description="Validar a fonte de conhecimento")
    sub = parser.add_subparsers(dest="command", required=True, parser_class=Parser)
    authoring = sub.add_parser("validate")
    authoring.add_argument("--root", type=Path, default=Path("knowledge"))
    authoring.add_argument("--mode", choices=("authoring", "publication"), default="authoring")
    selection = authoring.add_mutually_exclusive_group()
    selection.add_argument("--id", action="append", default=[], dest="ids")
    selection.add_argument("--ids-file", type=Path)
    authoring.add_argument("--locale", choices=LOCALES)
    authoring.add_argument("--media-inventory", type=Path)
    machine = sub.add_parser("request")
    machine.add_argument("--output-root", type=Path)
    sub.add_parser("describe")
    args = parser.parse_args()
    if args.command == "describe":
        return describe().to_dict(), 0
    if args.command == "request":
        raw = decode_json(
            read_limited(int(str(limits["stdinBytes"]))),
            ".",
            max_depth=int(str(limits["stdinDepth"])),
        )
        with SchemaStore() as store:
            errors = store.errors("contracts/validation/request.schema.json", raw, ".")
            if errors:
                raise InvocationError(errors[0])
        payload = obj(raw)
        if payload["action"] == "describe":
            return describe().to_dict(), 0
        expected = Identity.from_dict(obj(payload["expectedIdentity"]))
        if expected != installed_identity():
            raise IdentityMismatch(installed_identity())
        raw_root = payload["root"]
        assert isinstance(raw_root, str)
        root = Path(raw_root)
        inventory_name = payload.get("mediaInventory")
        if inventory_name is not None and args.output_root is None:
            raise InvocationError(
                Diagnostic(
                    "output.root", ".", "", "Inventário exige diretório operacional configurado"
                )
            )
        assert inventory_name is None or isinstance(inventory_name, str)
        destination = args.output_root / inventory_name if inventory_name is not None else None
    else:
        root = args.root.absolute()
        ids: JSONValue = list(args.ids)
        if args.ids_file is not None:
            with open_regular(args.ids_file.absolute().parent, args.ids_file.name) as stream:
                content = stream.read(int(str(limits["stdinBytes"])) + 1)
            if len(content) > int(str(limits["stdinBytes"])):
                raise InvocationError(
                    Diagnostic("invocation.bytes", ".", "", "Seleção excede limite de bytes")
                )
            ids = decode_json(content, ".", max_depth=int(str(limits["stdinDepth"])))
        payload = {
            "protocolVersion": 1,
            "action": "validate",
            "root": str(root),
            "mode": args.mode,
            "expectedIdentity": installed_identity().to_dict(),
        }
        if args.ids or args.ids_file is not None:
            payload["ids"] = ids
        if args.locale is not None:
            payload["locale"] = args.locale
        with SchemaStore() as store:
            errors = store.errors("contracts/validation/request.schema.json", payload, ".")
            if errors:
                raise InvocationError(errors[0])
        expected = None
        destination = args.media_inventory
    request: AuthoringRequest | PublicationRequest = AuthoringRequest(root)
    if payload["mode"] == "publication":
        ids_value = payload["ids"]
        assert isinstance(ids_value, list) and all(isinstance(item, str) for item in ids_value)
        ids_tuple = tuple(str(item) for item in ids_value)
        locale = next(item for item in LOCALES if item == payload["locale"])
        request = PublicationRequest(root, ids_tuple, locale)
    with ExitStack() as outputs:
        inventory = (
            outputs.enter_context(MediaInventory(destination, root, limits))
            if destination is not None
            else None
        )
        result = validate(
            request, expected_identity=expected, media_sink=inventory.emit if inventory else None
        )
        if inventory is not None and result.report.valid:
            inventory.commit()
    return result.to_dict(), 0 if result.report.valid else 1


def failure(status: str, diagnostic: Diagnostic, identity: Identity | None) -> dict[str, JSONValue]:
    return {
        "protocolVersion": 1,
        "status": status,
        "identity": identity.to_dict() if identity is not None else None,
        "error": diagnostic.to_dict(),
    }


def main() -> int:
    identity: Identity | None = None
    limit = 64 * 1024**2
    try:
        identity = installed_identity()
        config = configuration()
        limits = obj(config["limits"])
        limit = int(str(limits["stdoutBytes"]))
        try:
            result, code = process(limits)
        except InputError as error:
            raise InvocationError(error.diagnostic) from error
    except IdentityMismatch as error:
        result, code = failure("identity_mismatch", error.diagnostic, error.identity), 4
    except InvocationError as error:
        diagnostic = error.diagnostic
        # Request values may be hostile; keep error envelopes within the same field limits.
        from vet_knowledge.model import Report

        bounded = Report("authoring", 0, 0, (diagnostic,)).diagnostics[0]
        result, code = failure("invocation_error", bounded, identity), 2
    except Exception:
        result, code = (
            failure(
                "internal_error",
                Diagnostic("process.internal", ".", "", "Falha interna ao executar validador"),
                identity,
            ),
            3,
        )
    output = (
        json.dumps(result, ensure_ascii=True, allow_nan=False, separators=(",", ":")).encode(
            "ascii"
        )
        + b"\n"
    )
    if len(output) > limit:
        output = (
            json.dumps(
                failure(
                    "internal_error",
                    Diagnostic("process.output", ".", "", "Resultado excede limite de saída"),
                    identity,
                ),
                ensure_ascii=True,
            ).encode("ascii")
            + b"\n"
        )
        code = 3
    sys.stdout.buffer.write(output)
    sys.stdout.buffer.flush()
    return code
