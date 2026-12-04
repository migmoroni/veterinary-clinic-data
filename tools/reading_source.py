from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path

from vet_knowledge.io import Diagnostic, InputError, JSONValue, open_regular, read_json
from vet_knowledge.sources import REGISTRY, Sources
from vet_knowledge.validation import discover


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def array(value: JSONValue) -> list[JSONValue]:
    assert isinstance(value, list)
    return value


def string(value: JSONValue) -> str:
    assert isinstance(value, str)
    return value


def canonical(value: JSONValue) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def stamp(path: Path) -> tuple[int, ...]:
    status = path.lstat()
    return status.st_dev, status.st_ino, status.st_size, status.st_mtime_ns, status.st_ctime_ns


@dataclass(frozen=True)
class Manifest:
    identifier: str
    profile: str
    size: int


@dataclass(frozen=True)
class Snapshot:
    manifests: dict[str, Manifest]
    files: dict[str, tuple[int, ...]]
    content: dict[str, str]
    json_bytes: int
    media_bytes: int

    def changes(self, other: Snapshot) -> list[str]:
        return sorted(
            key
            for key in self.content.keys() | other.content.keys()
            if self.content.get(key) != other.content.get(key)
        )


def inventory(root: Path) -> dict[str, tuple[int, ...]]:
    sources = Sources(root.absolute())
    errors: list[Diagnostic] = []
    members: list[str] = []
    manifests = discover(sources, errors, members)
    if errors:
        raise InputError(errors[0])
    return {path: stamp(sources.base / path) for path in (*manifests, *members)}


def snapshot(root: Path) -> Snapshot:
    sources = Sources(root.absolute())
    errors: list[Diagnostic] = []
    members: list[str] = []
    paths = discover(sources, errors, members)
    if errors:
        raise InputError(errors[0])
    manifests: dict[str, Manifest] = {}
    files: dict[str, tuple[int, ...]] = {}
    content: dict[str, str] = {}
    names: dict[str, str] = {}
    json_bytes = media_bytes = 0
    for filename in paths:
        before = stamp(sources.base / filename)
        value = obj(read_json(sources.base, filename))
        identifier, profile = string(value["id"]), string(value["profile"])
        key = identifier + ":manifest"
        if key in content:
            raise InputError(Diagnostic("id.duplicate", filename, "/id", "ID repetido"))
        content[key] = hashlib.sha256(canonical(value).encode()).hexdigest()
        if before != stamp(sources.base / filename):
            raise InputError(Diagnostic("source.changed", filename, "", "Arquivo mudou"))
        files[filename] = before
        manifests[filename] = Manifest(identifier, profile, before[2])
        json_bytes += before[2]
        owner = Path(filename).parent
        editorial = obj(value.get("editorial", {}))
        for locale, raw in obj(editorial.get("documents", {})).items():
            item = obj(raw)
            names[(owner / string(item["path"])).as_posix()] = identifier + ":document:" + locale
        for raw in array(editorial.get("resources", [])):
            resource = obj(raw)
            for variant in array(resource["variants"]):
                item = obj(variant)
                locale = string(item.get("locale", "und"))
                path = (owner / string(item["path"])).as_posix()
                name = identifier + ":resource:" + string(resource["id"]) + ":" + locale
                name += ":" + string(item["path"])
                names[path] = name
    for filename in sorted(set(members)):
        with open_regular(sources.base, filename) as stream:
            file_status = os.fstat(stream.fileno())
            hasher = hashlib.sha256()
            while block := stream.read(1024**2):
                hasher.update(block)
            digest = hasher.hexdigest()
        files[filename] = stamp(sources.base / filename)
        if file_status.st_ino != files[filename][1] or file_status.st_size != files[filename][2]:
            raise InputError(Diagnostic("source.changed", filename, "", "Arquivo mudou"))
        key = names.get(filename, "registry" if filename == REGISTRY else "file:" + filename)
        content[key] = digest
        if "_media" in Path(filename).parts:
            media_bytes += file_status.st_size
    return Snapshot(manifests, files, content, json_bytes, media_bytes)
