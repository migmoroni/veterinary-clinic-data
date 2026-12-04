from __future__ import annotations

import hashlib
from dataclasses import dataclass
from importlib.metadata import version
from importlib.resources import as_file, files

from vet_knowledge.io import InputError, JSONValue, open_regular, read_json, safe_relative
from vet_knowledge.schemas import Catalog, SchemaStore


class InstalledPackageError(RuntimeError):
    pass


def digest_inventory(prefix: bytes, rows: dict[str, str]) -> str:
    value = hashlib.sha256(prefix)
    for name in sorted(rows, key=lambda name: name.encode("utf-8")):
        value.update(name.encode("utf-8") + b"\0" + rows[name].encode("ascii") + b"\n")
    return value.hexdigest()


@dataclass(frozen=True)
class Identity:
    distribution: str
    package_version: str
    protocol_version: int
    validation_contract_digest: str
    source_tree_digest: str
    source_state: str
    source_commit: str | None

    def to_dict(self) -> dict[str, JSONValue]:
        return {
            "distribution": self.distribution,
            "packageVersion": self.package_version,
            "protocolVersion": self.protocol_version,
            "validationContractDigest": self.validation_contract_digest,
            "sourceTreeDigest": self.source_tree_digest,
            "sourceState": self.source_state,
            "sourceCommit": self.source_commit,
        }

    @classmethod
    def from_dict(cls, value: dict[str, JSONValue]) -> Identity:
        with SchemaStore() as store:
            errors = store.errors("contracts/validation/identity.schema.json", value, ".")
            if errors:
                raise InputError(errors[0])
        distribution, package_version = value["distribution"], value["packageVersion"]
        protocol_version, normative = value["protocolVersion"], value["validationContractDigest"]
        tree, state, commit = value["sourceTreeDigest"], value["sourceState"], value["sourceCommit"]
        assert isinstance(distribution, str) and isinstance(package_version, str)
        assert isinstance(protocol_version, (int, float)) and isinstance(normative, str)
        assert isinstance(tree, str) and isinstance(state, str)
        assert commit is None or isinstance(commit, str)
        return cls(
            distribution, package_version, int(protocol_version), normative, tree, state, commit
        )


@dataclass(frozen=True)
class ProfileVersion:
    profile: str
    schema_version: int


@dataclass(frozen=True)
class Description:
    identity: Identity
    profiles: tuple[ProfileVersion, ...]

    def to_dict(self) -> dict[str, JSONValue]:
        return {
            "protocolVersion": 1,
            "status": "described",
            "identity": self.identity.to_dict(),
            "profiles": [
                {"profile": p.profile, "schemaVersion": p.schema_version} for p in self.profiles
            ],
        }


def installed_identity() -> Identity:
    try:
        with as_file(files("vet_knowledge")) as root:
            raw = read_json(root, "_build.json")
            if not isinstance(raw, dict) or set(raw) != {"identity", "inputs"}:
                raise InstalledPackageError("Metadados do pacote inválidos")
            value, inputs = raw["identity"], raw["inputs"]
            if (
                not isinstance(value, dict)
                or not isinstance(inputs, list)
                or not 1 <= len(inputs) <= 1024
            ):
                raise InstalledPackageError("Inventário do pacote inválido")
            identity = Identity.from_dict(value)
            if version("vet-knowledge") != identity.package_version:
                raise InstalledPackageError("Versão instalada divergente")
            rows: dict[str, str] = {}
            normative: dict[str, str] = {}
            members: set[str] = set()
            for item in inputs:
                if not isinstance(item, dict) or set(item) != {"path", "sha256", "bytes"}:
                    raise InstalledPackageError("Entrada de inventário inválida")
                name, expected, size = item["path"], item["sha256"], item["bytes"]
                if (
                    not isinstance(name, str)
                    or not isinstance(expected, str)
                    or not isinstance(size, int)
                ):
                    raise InstalledPackageError("Tipo de inventário inválido")
                safe_relative(name)
                if name in rows:
                    raise InstalledPackageError("Entrada de inventário repetida")
                rows[name] = expected
                if name.startswith("src/vet_knowledge/"):
                    relative = name.removeprefix("src/vet_knowledge/")
                    with open_regular(root, relative) as stream:
                        hasher = hashlib.sha256()
                        while block := stream.read(1024**2):
                            hasher.update(block)
                        actual = hasher.hexdigest()
                    if actual != expected or (root / relative).stat().st_size != size:
                        raise InstalledPackageError("Integridade do pacote divergente")
                    members.add(relative)
                    if relative.startswith("contracts/") and relative.endswith(".json"):
                        normative[relative] = actual
                elif name not in {
                    "pyproject.toml",
                    "LICENSE.md",
                    "requirements.txt",
                    "requirements-build.txt",
                }:
                    raise InstalledPackageError("Entrada externa inesperada")
            actual_members = {
                p.relative_to(root).as_posix()
                for p in root.rglob("*")
                if p.is_file()
                and (p.suffix in (".py", ".json") or p.name == "py.typed")
                and p.name != "_build.json"
            }
            if members != actual_members:
                raise InstalledPackageError("Inventário de recursos divergente")
            if digest_inventory(b"vet-knowledge.source.v1\n", rows) != identity.source_tree_digest:
                raise InstalledPackageError("Digest do código divergente")
            if (
                digest_inventory(b"vet-knowledge.contracts.v1\n", normative)
                != identity.validation_contract_digest
            ):
                raise InstalledPackageError("Digest normativo divergente")
            return identity
    except (InputError, KeyError, ValueError, OSError) as error:
        raise InstalledPackageError("Não foi possível verificar o pacote instalado") from error


def describe() -> Description:
    identity = installed_identity()
    with SchemaStore() as store:
        catalog = Catalog(store)
        profiles = tuple(
            ProfileVersion(b.profile, b.version) for _, b in sorted(catalog.bindings.items())
        )
    return Description(identity, profiles)
