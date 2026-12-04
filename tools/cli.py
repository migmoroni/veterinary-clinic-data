from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path
from typing import TextIO

from tools.io import Diagnostic, InputError, JSONValue
from tools.model import Report
from tools.schemas import Catalog, SchemaStore
from tools.sources import Sources
from tools.validation import validate


def main() -> int:
    parser = argparse.ArgumentParser(description="Verificar a fonte de conhecimento local")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path("knowledge"),
        help="Editorial knowledge ou knowledge-test; usa knowledge-taxonomies irmã",
    )
    parser.add_argument("--mode", choices=("authoring", "publication"), default="authoring")
    parser.add_argument("--id", action="append", default=[], dest="ids")
    parser.add_argument("--locale")
    parser.add_argument("--media-inventory", type=Path)
    arguments = parser.parse_args()
    inventory: TextIO | None = None
    temporary: Path | None = None
    destination: Path | None = None

    def emit(fact: dict[str, JSONValue]) -> None:
        assert inventory is not None
        inventory.write(json.dumps(fact, ensure_ascii=True, allow_nan=False) + "\n")

    try:
        if arguments.media_inventory is not None:
            destination = arguments.media_inventory.resolve()
            if any(
                destination.is_relative_to(root.resolve())
                for root in Sources(arguments.root).protected_roots
            ):
                raise InputError(
                    Diagnostic(
                        "output.source",
                        str(arguments.media_inventory),
                        "",
                        "Inventário deve ficar fora da fonte",
                    )
                )
            descriptor, name = tempfile.mkstemp(prefix=".media-inventory-", dir=destination.parent)
            temporary = Path(name)
            inventory = os.fdopen(descriptor, "w", encoding="utf-8")
        catalog = Catalog(SchemaStore(Path(__file__).resolve().parents[1]))
        report = validate(
            arguments.root,
            catalog,
            mode=arguments.mode,
            ids=tuple(arguments.ids),
            locale=arguments.locale,
            media_sink=emit if inventory is not None else None,
        )
        if inventory is not None:
            inventory.flush()
            os.fsync(inventory.fileno())
            inventory.close()
            if report.valid:
                assert temporary is not None and destination is not None
                os.replace(temporary, destination)
    except InputError as error:
        report = Report(arguments.mode, 0, 0, (error.diagnostic,))
    except OSError:
        report = Report(
            arguments.mode,
            0,
            0,
            (Diagnostic("output.write", ".", "", "Falha ao gravar inventário técnico"),),
        )
    finally:
        if inventory is not None and not inventory.closed:
            inventory.close()
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(json.dumps(report.to_dict(), ensure_ascii=True, allow_nan=False))
    return 0 if report.valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
