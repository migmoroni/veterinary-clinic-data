from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / ".work/package"
PACKAGE = "src/vet_knowledge/"
ROOT_INPUTS = ("pyproject.toml", "LICENSE.md", "requirements.txt", "requirements-build.txt")


def source_files(root: Path) -> dict[str, bytes]:
    result = {name: (root / name).read_bytes() for name in ROOT_INPUTS}
    for path in sorted((root / PACKAGE).rglob("*")):
        if (
            path.is_file()
            and path.name != "_build.json"
            and (path.suffix in (".py", ".json") or path.name == "py.typed")
        ):
            result[path.relative_to(root).as_posix()] = path.read_bytes()
    if PACKAGE + "__main__.py" not in result:
        raise ValueError("Entrypoint do pacote ausente")
    return result


def committed_files(commit: str) -> dict[str, bytes]:
    if re.fullmatch(r"[a-f0-9]{40}", commit) is None:
        raise ValueError("Commit deve ser um SHA-1 completo")
    content = subprocess.run(
        ["git", "archive", commit, "--", *ROOT_INPUTS, PACKAGE.rstrip("/")],
        cwd=ROOT,
        capture_output=True,
        check=True,
    ).stdout
    result: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(content)) as archive:
        for item in archive.getmembers():
            path = Path(item.name)
            included = item.name in ROOT_INPUTS or (
                item.name.startswith(PACKAGE)
                and path.name != "_build.json"
                and (path.suffix in (".py", ".json") or path.name == "py.typed")
            )
            if not included or item.isdir():
                continue
            if not item.isfile():
                raise ValueError("Entrada do código deve ser arquivo regular")
            stream = archive.extractfile(item)
            assert stream is not None
            result[item.name] = stream.read()
    if not set(ROOT_INPUTS) <= result.keys() or PACKAGE + "__main__.py" not in result:
        raise ValueError("Entradas do pacote ausentes no commit")
    return result


def fingerprint(prefix: bytes, values: dict[str, bytes]) -> str:
    value = hashlib.sha256(prefix)
    for name in sorted(values, key=lambda name: name.encode("utf-8")):
        value.update(
            name.encode("utf-8")
            + b"\0"
            + hashlib.sha256(values[name]).hexdigest().encode("ascii")
            + b"\n"
        )
    return value.hexdigest()


def package_version(values: dict[str, bytes]) -> str:
    project = tomllib.loads(values["pyproject.toml"].decode())
    value: object = project["project"]["version"]
    if not isinstance(value, str):
        raise ValueError("Versão do pacote inválida")
    return value


def identity(values: dict[str, bytes], commit: str | None = None) -> dict[str, object]:
    if commit is None:
        dirty = bool(
            subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=True,
            ).stdout
        )
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    else:
        dirty = False
    contracts = {
        name.removeprefix(PACKAGE): data
        for name, data in values.items()
        if name.startswith(PACKAGE + "contracts/") and name.endswith(".json")
    }
    return {
        "distribution": "vet-knowledge",
        "packageVersion": package_version(values),
        "protocolVersion": 1,
        "validationContractDigest": fingerprint(b"vet-knowledge.contracts.v1\n", contracts),
        "sourceTreeDigest": fingerprint(b"vet-knowledge.source.v1\n", values),
        "sourceState": "modified" if dirty else "clean",
        "sourceCommit": None if dirty else commit,
    }


def build(destination: Path, *, commit: str | None = None, record: bool = True) -> Path:
    if importlib.metadata.version("flit_core") != "4.2.0":
        raise ValueError("Preparar flit_core 4.2.0 no ambiente de build")
    if importlib.metadata.version("pip") != "26.3":
        raise ValueError("Build exige pip 26.3")
    values = source_files(ROOT) if commit is None else committed_files(commit)
    installed_identity = identity(values, commit)
    epoch = subprocess.run(
        ["git", "show", "-s", "--format=%ct", commit or "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="validator-build-", dir=OUTPUT) as folder:
        snapshot = Path(folder) / "snapshot"
        for name, content in values.items():
            target = snapshot / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        metadata = {
            "identity": installed_identity,
            "inputs": [
                {"path": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                for name, data in sorted(values.items())
            ],
        }
        (snapshot / PACKAGE / "_build.json").write_text(
            json.dumps(metadata, sort_keys=True, separators=(",", ":")) + "\n"
        )
        wheels = Path(folder) / "wheels"
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "--isolated",
                "wheel",
                "--no-index",
                "--no-deps",
                "--no-build-isolation",
                "--check-build-dependencies",
                "--no-cache-dir",
                "--wheel-dir",
                str(wheels),
                str(snapshot),
            ],
            cwd=snapshot,
            env={**os.environ, "SOURCE_DATE_EPOCH": epoch},
            check=True,
        )
        produced = list(wheels.glob("*.whl"))
        if len(produced) != 1:
            raise ValueError("Esperado um wheel do projeto")
        target = destination / produced[0].name
        shutil.copyfile(produced[0], target)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    wheel = {
        "path": target.relative_to(ROOT).as_posix(),
        "bytes": target.stat().st_size,
        "sha256": digest,
    }
    if record:
        (OUTPUT / "build.json").write_text(
            json.dumps(
                {"identity": installed_identity, "sourceDateEpoch": int(epoch), "wheel": wheel},
                indent=2,
            )
            + "\n"
        )
        (OUTPUT / "project.txt").write_text(str(target) + " --hash=sha256:" + digest + "\n")
    print(json.dumps({"identity": installed_identity, "wheel": wheel}, indent=2))
    return target


def reproduce(commit: str) -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    (OUTPUT / "reproduction.json").unlink(missing_ok=True)
    records: list[dict[str, object]] = []
    hashes: list[str] = []
    sizes: list[int] = []
    for name in ("repro-a", "repro-b"):
        path = build(OUTPUT / name, commit=commit, record=False)
        with zipfile.ZipFile(path) as archive:
            raw: object = json.loads(archive.read("vet_knowledge/_build.json"))
        if not isinstance(raw, dict):
            raise ValueError("Metadados internos ausentes")
        epoch = int(
            subprocess.run(
                ["git", "show", "-s", "--format=%ct", commit],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=True,
            ).stdout
        )
        hashes.append(hashlib.sha256(path.read_bytes()).hexdigest())
        sizes.append(path.stat().st_size)
        records.append(
            {
                "identity": raw["identity"],
                "sourceDateEpoch": epoch,
                "wheel": {
                    "path": path.relative_to(ROOT).as_posix(),
                    "bytes": path.stat().st_size,
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                },
            }
        )
    if (
        records[0]["identity"] != records[1]["identity"]
        or len(set(hashes)) != 1
        or len(set(sizes)) != 1
    ):
        raise ValueError("Builds não são reproduzíveis")
    (OUTPUT / "reproduction.json").write_text(
        json.dumps({"valid": True, "builds": records}, indent=2) + "\n"
    )
    print("PASS: dois builds do commit têm o mesmo SHA-256")


def check() -> None:
    raw: object = json.loads((OUTPUT / "build.json").read_bytes())
    if not isinstance(raw, dict):
        raise ValueError("Metadados de build inválidos")
    actual = fingerprint(b"vet-knowledge.source.v1\n", source_files(ROOT))
    expected = raw["identity"]
    wheel = raw["wheel"]
    if not isinstance(expected, dict) or not isinstance(wheel, dict):
        raise ValueError("Identidade de build inválida")
    if actual != expected.get("sourceTreeDigest"):
        raise ValueError("Wheel desatualizado; construir e preparar explicitamente a instalação")
    name, digest = wheel["path"], wheel["sha256"]
    if not isinstance(name, str) or not isinstance(digest, str):
        raise ValueError("Registro do wheel inválido")
    path = ROOT / name
    if not path.resolve().is_relative_to(OUTPUT.resolve()):
        raise ValueError("Artefato deve pertencer ao diretório operacional do pacote")
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("SHA-256 do wheel divergente")
    with zipfile.ZipFile(path) as archive:
        bundled: object = json.loads(archive.read("vet_knowledge/_build.json"))
    if not isinstance(bundled, dict) or bundled.get("identity") != expected:
        raise ValueError("Identidade do wheel divergente")
    for python in (ROOT / ".venv/bin/python", ROOT / ".work/validator-acceptance/bin/python"):
        if not python.is_file():
            raise ValueError("Preparar explicitamente o ambiente: " + str(python.parent.parent))
        with tempfile.TemporaryDirectory(prefix="validator-inspect-") as folder:
            process = subprocess.run(
                [str(python), "-I", "-B", "-m", "vet_knowledge", "describe"],
                cwd=folder,
                capture_output=True,
                text=True,
                check=False,
            )
        if process.returncode != 0 or json.loads(process.stdout).get("identity") != expected:
            raise ValueError("Instalação ausente ou desatualizada: " + str(python.parent.parent))
    print("PASS: wheel, código e duas instalações regulares correspondem")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Construir/conferir pacote sem instalar dependências"
    )
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true")
    action.add_argument("--reproduce", action="store_true")
    parser.add_argument("--commit")
    parser.add_argument("--destination", type=Path, default=OUTPUT / "dist")
    args = parser.parse_args()
    if args.reproduce and args.commit is None or args.check and args.commit is not None:
        parser.error("--reproduce exige --commit SHA; --check confere a instalação corrente")
    try:
        if args.check:
            check()
        elif args.reproduce:
            reproduce(args.commit)
        else:
            OUTPUT.mkdir(parents=True, exist_ok=True)
            build(args.destination.absolute(), commit=args.commit)
    except (
        OSError,
        ValueError,
        KeyError,
        importlib.metadata.PackageNotFoundError,
        subprocess.CalledProcessError,
    ) as error:
        print("FAIL: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
