from __future__ import annotations

import json
import os
import secrets
import stat
from pathlib import Path
from types import TracebackType
from typing import Self, TextIO

from vet_knowledge.api import InvocationError, MediaFact
from vet_knowledge.io import Diagnostic, JSONValue, _open_directory
from vet_knowledge.sources import Sources


class MediaInventory:
    def __init__(self, destination: Path, source: Path, limits: dict[str, JSONValue]) -> None:
        self.destination = destination.absolute()
        if any(
            self.destination.resolve().is_relative_to(p.resolve())
            for p in Sources(source).protected_roots
        ):
            raise InvocationError(
                Diagnostic("output.source", ".", "", "Inventário deve ficar fora da fonte")
            )
        self.limits = limits
        self.rows = 0
        self.bytes = 0
        self.stream: TextIO | None = None
        self.directory: int | None = None
        self.temporary: str | None = None
        self.committed = False

    def __enter__(self) -> Self:
        try:
            self.directory = _open_directory(self.destination.parent)
            self._check_destination()
            name = ".media-inventory-" + secrets.token_hex(16)
            descriptor = os.open(
                name,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                0o600,
                dir_fd=self.directory,
            )
            self.temporary = name
            try:
                self.stream = os.fdopen(descriptor, "w", encoding="ascii")
            except BaseException:
                os.close(descriptor)
                raise
            return self
        except BaseException:
            self.close()
            raise

    def _check_destination(self) -> None:
        try:
            mode = os.stat(
                self.destination.name, dir_fd=self.directory, follow_symlinks=False
            ).st_mode
        except FileNotFoundError:
            return
        if not stat.S_ISREG(mode):
            raise InvocationError(
                Diagnostic("output.path", ".", "", "Destino técnico deve ser arquivo regular")
            )

    def emit(self, fact: MediaFact) -> None:
        assert self.stream is not None
        line = (
            json.dumps(fact.to_dict(), ensure_ascii=True, allow_nan=False, separators=(",", ":"))
            + "\n"
        )
        size = len(line)
        self.rows += 1
        self.bytes += size
        if (
            size > int(str(self.limits["inventoryLineBytes"]))
            or self.bytes > int(str(self.limits["inventoryBytes"]))
            or self.rows > int(str(self.limits["inventoryRows"]))
        ):
            raise OSError("Inventário excede limite operacional")
        self.stream.write(line)

    def commit(self) -> None:
        assert self.stream is not None and self.directory is not None and self.temporary is not None
        self.stream.flush()
        os.fsync(self.stream.fileno())
        self.stream.close()
        self._check_destination()
        os.replace(
            self.temporary,
            self.destination.name,
            src_dir_fd=self.directory,
            dst_dir_fd=self.directory,
        )
        self.committed = True
        os.fsync(self.directory)

    def close(self) -> None:
        if self.stream is not None and not self.stream.closed:
            self.stream.close()
        if self.directory is not None:
            if self.temporary is not None and not self.committed:
                os.unlink(self.temporary, dir_fd=self.directory)
            os.close(self.directory)
            self.directory = None

    def __exit__(
        self,
        kind: type[BaseException] | None,
        value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()
