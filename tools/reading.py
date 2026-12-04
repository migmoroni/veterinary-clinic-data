from __future__ import annotations

import argparse
import json
import tempfile
from collections import Counter
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from types import TracebackType
from typing import Self

import duckdb

from tools.reading_source import Snapshot, inventory, obj, snapshot
from vet_knowledge.io import Diagnostic, InputError, JSONValue, read_json
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]


def compact(value: object) -> object:
    if isinstance(value, dict):
        return {key: compact(item) for key, item in value.items() if item is not None}
    if isinstance(value, list):
        return [compact(item) for item in value]
    return value


@dataclass(frozen=True)
class Proof:
    entities: int
    profiles: dict[str, int]
    references: int
    inputs: tuple[str, ...]
    json_bytes: int
    media_bytes: int
    content: dict[str, str]
    temporary_bytes: int
    fields: dict[str, list[str]]
    witnesses: dict[str, int]

    def to_dict(self) -> dict[str, JSONValue]:
        fields: dict[str, JSONValue] = {}
        for profile, keys in self.fields.items():
            fields[profile] = [key for key in keys]
        return {
            "valid": True,
            "entities": self.entities,
            "profiles": dict(self.profiles),
            "references": self.references,
            "inputs": list(self.inputs),
            "jsonBytes": self.json_bytes,
            "mediaBytes": self.media_bytes,
            "content": dict(self.content),
            "duckdbVersion": duckdb.__version__,
            "maxTemporaryBytesObserved": self.temporary_bytes,
            "fields": fields,
            "witnesses": dict(self.witnesses),
        }


class Reader:
    def __init__(self, root: Path) -> None:
        self.root = root.absolute()
        self.before: Snapshot | None = None
        self.connection: duckdb.DuckDBPyConnection | None = None
        self.temporary: tempfile.TemporaryDirectory[str] | None = None

    def __enter__(self) -> Self:
        try:
            return self._open()
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def _open(self) -> Self:
        if duckdb.__version__ != "2.0.1":
            raise InputError(Diagnostic("reading.version", ".", "", "DuckDB 2.0.1 obrigatório"))
        initial_files = inventory(self.root)
        report = validate(self.root, Catalog(SchemaStore()))
        if not report.valid:
            diagnostic = next(
                (d for d in report.diagnostics if d.code.startswith("schema.")),
                report.diagnostics[0],
            )
            raise InputError(diagnostic)
        self.before = snapshot(self.root)
        if initial_files != self.before.files:
            raise InputError(
                Diagnostic("source.changed", ".", "", "Fonte mudou durante a validação")
            )
        budget = obj(read_json(REPO, "tests/scale/budget.json"))
        temporary_root = self.root.parent / ".work/reading-tmp"
        temporary_root.mkdir(parents=True, exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix="reading-", dir=temporary_root)
        self.connection = duckdb.connect(
            config={
                "memory_limit": str(budget["duckdbMemoryMiB"]) + "MiB",
                "threads": int(str(budget["threads"])),
                "max_temp_directory_size": str(budget["maxTemporaryMiB"]) + "MiB",
                "temp_directory": self.temporary.name,
                "autoinstall_known_extensions": False,
                "autoload_known_extensions": False,
                "allow_community_extensions": False,
            }
        )
        c = self.connection
        c.execute("SET enable_progress_bar = false")
        c.execute(
            "SET allowed_paths = ?", [[str(self.root.parent / f) for f in self.before.manifests]]
        )
        c.execute("SET allowed_directories = ?", [[self.temporary.name]])
        c.execute("SET enable_external_access = false")
        c.execute("SET lock_configuration = true")
        c.execute(
            "CREATE TEMP TABLE entities(id VARCHAR PRIMARY KEY, profile VARCHAR, file VARCHAR)"
        )
        c.execute(
            "CREATE TEMP TABLE references_found(owner VARCHAR, pointer VARCHAR, target VARCHAR)"
        )
        c.execute("CREATE TEMP TABLE local_items(owner VARCHAR, space VARCHAR, id VARCHAR)")
        c.execute("CREATE TEMP TABLE local_refs(owner VARCHAR, space VARCHAR, id VARCHAR)")
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        try:
            if self.connection is not None:
                self.connection.close()
        finally:
            if self.temporary is not None:
                self.temporary.cleanup()

    def prove(self) -> Proof:
        assert self.connection is not None and self.before is not None
        c, before = self.connection, self.before
        types = obj(obj(read_json(REPO, "tests/reading/types.json"))["profiles"])
        sql = (REPO / "tests/reading/project.sql").read_text()
        budget = obj(read_json(REPO, "tests/scale/budget.json"))
        batch_size = int(str(budget["batchSize"]))
        paths = sorted(before.manifests)
        profiles: Counter[str] = Counter()
        fields: dict[str, set[str]] = {}
        inputs: list[str] = []
        temporary_bytes = 0
        for start in range(0, len(paths), batch_size):
            batch = paths[start : start + batch_size]
            absolute = [str(self.root.parent / f) for f in batch]
            c.execute(
                "CREATE OR REPLACE TEMP TABLE input AS SELECT filename, json AS raw, "
                "json_extract_string(json, '$.profile') AS profile "
                "FROM read_json_objects(?, format='unstructured', ignore_errors=false, "
                "maximum_object_size=2097152, filename=true)",
                [absolute],
            )
            rows = c.execute("SELECT filename FROM input").fetchall()
            actual = [Path(str(row[0])).relative_to(self.root.parent).as_posix() for row in rows]
            if sorted(actual) != batch:
                raise InputError(Diagnostic("reading.inputs", ".", "", "Entradas divergentes"))
            inputs.extend(actual)
            for profile_name, key in c.execute(
                "SELECT profile, unnest(json_keys(raw -> '$.data')) FROM input"
            ).fetchall():
                fields.setdefault(str(profile_name), set()).add(str(key))
            batch_profiles = sorted({before.manifests[f].profile for f in batch})
            for profile in batch_profiles:
                c.execute(
                    "CREATE OR REPLACE TEMP TABLE projection AS "
                    "SELECT filename, raw, json_transform(raw, ?) AS entity "
                    "FROM input WHERE profile = ?",
                    [json.dumps(types[profile]), profile],
                )
                for raw, projected in c.execute(
                    "SELECT raw, to_json(entity) FROM projection"
                ).fetchall():
                    original: object = json.loads(str(raw), parse_float=Decimal, parse_int=Decimal)
                    typed: object = json.loads(
                        str(projected), parse_float=Decimal, parse_int=Decimal
                    )
                    if original != compact(typed):
                        raise InputError(
                            Diagnostic("reading.loss", profile, "", "Projeção alterou um campo")
                        )
                    profiles[profile] += 1
                c.execute(sql)
                assert self.temporary is not None
                temporary_bytes = max(
                    temporary_bytes,
                    sum(
                        p.stat().st_size
                        for p in Path(self.temporary.name).rglob("*")
                        if p.is_file()
                    ),
                )
        missing = c.execute(
            "SELECT r.owner, r.pointer, r.target FROM references_found r "
            "LEFT JOIN entities e ON e.id=r.target WHERE e.id IS NULL LIMIT 1"
        ).fetchall()
        local_missing = c.execute(
            "SELECT r.owner, r.space, r.id FROM local_refs r LEFT JOIN local_items i "
            "ON (r.owner=i.owner AND r.space=i.space AND r.id=i.id) WHERE i.id IS NULL LIMIT 1"
        ).fetchall()
        if missing or local_missing:
            raise InputError(
                Diagnostic("reading.reference", ".", "", str(missing or local_missing))
            )
        count = c.execute("SELECT count(*) FROM references_found").fetchall()
        witnesses = {
            str(key): int(str(value))
            for key, value in c.execute(
                (REPO / "tests/reading/witnesses.sql").read_text()
            ).fetchall()
        }
        proof = Proof(
            sum(profiles.values()),
            dict(sorted(profiles.items())),
            int(str(count[0][0])),
            tuple(sorted(inputs)),
            before.json_bytes,
            before.media_bytes,
            before.content,
            temporary_bytes,
            {p: sorted(keys) for p, keys in fields.items()},
            witnesses,
        )
        self.confirm(proof)
        return proof

    def confirm(self, proof: Proof) -> None:
        assert self.before is not None
        after = snapshot(self.root)
        if self.before.files != after.files or self.before.content != after.content:
            raise InputError(Diagnostic("source.changed", ".", "", "Fonte mudou durante o ensaio"))
        if proof.entities != len(after.manifests):
            raise InputError(Diagnostic("reading.entities", ".", "", "Contagem divergente"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Prova direta dos arquivos autorais no DuckDB")
    parser.add_argument("--root", type=Path, default=REPO / "knowledge-test")
    args = parser.parse_args()
    try:
        with Reader(args.root) as reader:
            result = reader.prove().to_dict()
    except (InputError, duckdb.Error) as error:
        print(json.dumps({"valid": False, "error": str(error)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
