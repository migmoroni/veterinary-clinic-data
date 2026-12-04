from __future__ import annotations

from pathlib import Path

from vet_knowledge.io import InputError
from vet_knowledge.schemas import Catalog, SchemaStore

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    try:
        with SchemaStore(fixture_root=ROOT) as store:
            Catalog(store)
            Catalog(store, ROOT / "tests/contracts/profiles.json")
            for name, schema in (("standards.lock.json", "standards-lock.schema.json"),):
                raw = store.read("contracts/knowledge/" + name)
                errors = store.errors("contracts/knowledge/" + schema, raw, name)
                if errors:
                    raise InputError(errors[0])
            raw = store.read("contracts/validation/protocol.json")
            errors = store.errors("contracts/validation/protocol.schema.json", raw, ".")
            if errors:
                raise InputError(errors[0])
            print(f"PASS: {len(store.documents)} schemas, referências locais e registros")
    except InputError as error:
        print(error.diagnostic.to_dict())
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
