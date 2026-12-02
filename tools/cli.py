from __future__ import annotations

import argparse
import json
from pathlib import Path

from tools.io import InputError
from tools.model import Report
from tools.schemas import Catalog, SchemaStore
from tools.validation import validate


def main() -> int:
    parser = argparse.ArgumentParser(description="Verificar a fonte de conhecimento local")
    parser.add_argument("--root", type=Path, default=Path("knowledge"))
    parser.add_argument("--mode", choices=("authoring", "publication"), default="authoring")
    parser.add_argument("--id", action="append", default=[], dest="ids")
    parser.add_argument("--locale")
    arguments = parser.parse_args()
    try:
        catalog = Catalog(SchemaStore(Path(__file__).resolve().parents[1]))
        report = validate(
            arguments.root,
            catalog,
            mode=arguments.mode,
            ids=tuple(arguments.ids),
            locale=arguments.locale,
        )
    except InputError as error:
        report = Report(arguments.mode, 0, 0, (error.diagnostic,))
    print(json.dumps(report.to_dict(), ensure_ascii=True, allow_nan=False))
    return 0 if report.valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
