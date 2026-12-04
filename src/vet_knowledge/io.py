from __future__ import annotations

import json
import math
import os
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import BinaryIO

MAX_JSON_BYTES = 2 * 1024 * 1024
MAX_JSON_DEPTH = 64

type JSONValue = None | bool | int | float | str | list[JSONValue] | dict[str, JSONValue]


def pointer_part(value: str | int) -> str:
    return str(value).replace("~", "~0").replace("/", "~1")


@dataclass(frozen=True)
class Diagnostic:
    code: str
    file: str
    pointer: str
    message: str
    line: int | None = None
    column: int | None = None
    related_id: str | None = None

    def to_dict(self) -> dict[str, JSONValue]:
        result: dict[str, JSONValue] = {
            "code": self.code,
            "file": self.file,
            "pointer": self.pointer,
            "message": self.message,
        }
        if self.line is not None:
            result["line"] = self.line
        if self.column is not None:
            result["column"] = self.column
        if self.related_id is not None:
            result["relatedId"] = self.related_id
        return result


class InputError(Exception):
    def __init__(self, diagnostic: Diagnostic) -> None:
        self.diagnostic = diagnostic
        super().__init__(diagnostic.message)


def safe_relative(value: str) -> Path:
    parts = PurePosixPath(value).parts
    if not value or "\\" in value or ":" in value or value.startswith("/") or ".." in parts:
        raise InputError(
            Diagnostic("path.escape", value or ".", "", "Caminho deve ser local e relativo")
        )
    if not parts or any(part in (".", "") for part in value.split("/")):
        raise InputError(Diagnostic("path.escape", value, "", "Caminho deve ser normalizado"))
    return Path(*parts)


class ObjectPairs:
    def __init__(self, pairs: list[tuple[str, object]]) -> None:
        self.pairs = pairs


def _normalize(
    value: object, filename: str, pointer: str = "", depth: int = 0, max_depth: int = MAX_JSON_DEPTH
) -> JSONValue:
    if depth > max_depth:
        raise InputError(Diagnostic("limit.depth", filename, pointer, "Profundidade JSON excedida"))
    if isinstance(value, ObjectPairs):
        result: dict[str, JSONValue] = {}
        for key, item in value.pairs:
            try:
                key.encode("utf-8")
            except UnicodeEncodeError as error:
                raise InputError(
                    Diagnostic("json.encoding", filename, pointer, "Chave contém Unicode inválido")
                ) from error
            position = pointer + "/" + pointer_part(key)
            if key in result:
                raise InputError(
                    Diagnostic("json.duplicate_key", filename, position, "Chave JSON repetida")
                )
            result[key] = _normalize(item, filename, position, depth + 1, max_depth)
        return result
    if isinstance(value, list):
        return [
            _normalize(item, filename, pointer + "/" + str(index), depth + 1, max_depth)
            for index, item in enumerate(value)
        ]
    if isinstance(value, float) and not math.isfinite(value):
        raise InputError(Diagnostic("json.nonfinite", filename, pointer, "Número deve ser finito"))
    if isinstance(value, str):
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as error:
            raise InputError(
                Diagnostic("json.encoding", filename, pointer, "Texto contém Unicode inválido")
            ) from error
        return value
    if value is None or isinstance(value, (bool, int, float)):
        return value
    raise InputError(Diagnostic("json.value", filename, pointer, "Tipo JSON inválido"))


def decode_json(content: bytes, filename: str, *, max_depth: int = MAX_JSON_DEPTH) -> JSONValue:
    try:
        raw: object = json.loads(content.decode("utf-8"), object_pairs_hook=ObjectPairs)
        return _normalize(raw, filename, max_depth=max_depth)
    except UnicodeDecodeError as error:
        raise InputError(Diagnostic("json.encoding", filename, "", "Esperado UTF-8")) from error
    except json.JSONDecodeError as error:
        raise InputError(
            Diagnostic("json.syntax", filename, "", error.msg, error.lineno, error.colno)
        ) from error
    except RecursionError as error:
        raise InputError(
            Diagnostic("limit.depth", filename, "", "Profundidade JSON excedida")
        ) from error
    except ValueError as error:
        raise InputError(Diagnostic("json.value", filename, "", "Valor JSON inválido")) from error


def _open_directory(path: Path) -> int:
    absolute = path.absolute()
    descriptor = os.open(absolute.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in absolute.parts[1:]:
            following = os.open(
                part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor
            )
            os.close(descriptor)
            descriptor = following
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


def read_json(root: Path, relative: str) -> JSONValue:
    local = safe_relative(relative)
    directory: int | None = None
    try:
        directory = _open_directory(root)
        for part in local.parts[:-1]:
            following = os.open(
                part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory
            )
            os.close(directory)
            directory = following
        descriptor = os.open(
            local.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory
        )
        with os.fdopen(descriptor, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode):
                raise InputError(Diagnostic("path.file", relative, "", "Esperado arquivo regular"))
            if before.st_size > MAX_JSON_BYTES:
                raise InputError(Diagnostic("limit.bytes", relative, "", "Tamanho JSON excedido"))
            content = stream.read(MAX_JSON_BYTES + 1)
            after = os.fstat(stream.fileno())
            current = os.stat(local.name, dir_fd=directory, follow_symlinks=False)
        if len(content) > MAX_JSON_BYTES:
            raise InputError(Diagnostic("limit.bytes", relative, "", "Tamanho JSON excedido"))
        stamps = [
            (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
            for s in (before, after, current)
        ]
        if stamps[0] != stamps[1] or stamps[0] != stamps[2]:
            raise InputError(
                Diagnostic("source.changed", relative, "", "Arquivo mudou durante a leitura")
            )
        return decode_json(content, relative)
    except OSError as error:
        raise InputError(
            Diagnostic(
                "io.read",
                relative,
                "",
                "Leitura segura falhou: " + error.strerror
                if error.strerror
                else "Leitura segura falhou",
            )
        ) from error
    finally:
        if directory is not None:
            os.close(directory)


@contextmanager
def open_regular(root: Path, relative: str) -> Iterator[BinaryIO]:
    """Open beneath root without following links; detect replacement while reading."""
    local = safe_relative(relative)
    directory: int | None = None
    try:
        directory = _open_directory(root)
        for part in local.parts[:-1]:
            following = os.open(
                part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory
            )
            os.close(directory)
            directory = following
        descriptor = os.open(
            local.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory
        )
        with os.fdopen(descriptor, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode):
                raise InputError(Diagnostic("path.file", relative, "", "Esperado arquivo regular"))
            yield stream
            after = os.fstat(stream.fileno())
            current = os.stat(local.name, dir_fd=directory, follow_symlinks=False)
            stamps = [
                (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
                for s in (before, after, current)
            ]
            if stamps[0] != stamps[1] or stamps[0] != stamps[2]:
                raise InputError(
                    Diagnostic("source.changed", relative, "", "Arquivo mudou durante a leitura")
                )
    except OSError as error:
        raise InputError(
            Diagnostic("io.read", relative, "", "Leitura segura falhou: " + str(error.strerror))
        ) from error
    finally:
        if directory is not None:
            os.close(directory)
