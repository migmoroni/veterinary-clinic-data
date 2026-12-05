from __future__ import annotations

import argparse
import email.parser
import hashlib
import io
import json
import platform
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from tools.package_build import committed_files, fingerprint, source_files
from vet_knowledge.identity import installed_identity
from vet_knowledge.io import InputError, JSONValue, open_regular, read_json, safe_relative
from vet_knowledge.schemas import LOCALES, Catalog, SchemaStore

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".work/package"
DELIVERY = WORK / "delivery"
PYTHON = ROOT / ".work/validator-acceptance/bin/python"


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def artifact(path: Path, root: Path) -> dict[str, JSONValue]:
    return {
        "path": path.relative_to(root).as_posix(),
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def read_artifact(root: Path, raw: JSONValue) -> bytes:
    value = obj(raw)
    name = str(value["path"])
    size = int(str(value["bytes"]))
    if size > 64 * 1024**2:
        raise ValueError("Artefato de código/conformidade excede 64 MiB")
    with open_regular(root, name) as stream:
        content = stream.read(size + 1)
    if len(content) != size or hashlib.sha256(content).hexdigest() != value["sha256"]:
        raise ValueError("Integridade de artefato divergente: " + name)
    return content


def zip_files(content: bytes) -> dict[str, bytes]:
    result: dict[str, bytes] = {}
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        items = archive.infolist()
        if len(items) > 10000 or sum(i.file_size for i in items) > 64 * 1024**2:
            raise ValueError("Inventário ZIP excede os limites da entrega")
        for item in items:
            safe_relative(item.filename.rstrip("/"))
            if item.filename in result or stat.S_ISLNK(item.external_attr >> 16):
                raise ValueError("Entrada ZIP repetida ou symlink")
            if not item.is_dir():
                result[item.filename] = archive.read(item)
    return result


def metadata(content: bytes) -> tuple[str, str]:
    files = zip_files(content)
    names = [n for n in files if n.endswith(".dist-info/METADATA")]
    if len(names) != 1:
        raise ValueError("Wheel sem metadata única")
    parsed = email.parser.BytesParser().parsebytes(files[names[0]])
    name, version = parsed.get("Name"), parsed.get("Version")
    if not isinstance(name, str) or not isinstance(version, str):
        raise ValueError("Metadata do wheel inválida")
    return re.sub(r"[-_.]+", "-", name).lower(), version


def wheel_filename(content: bytes) -> str:
    files = zip_files(content)
    name, version = metadata(content)
    headers = [value for key, value in files.items() if key.endswith(".dist-info/WHEEL")]
    if len(headers) != 1:
        raise ValueError("Wheel sem cabeçalho único")
    parsed = email.parser.BytesParser().parsebytes(headers[0])
    raw_tags = parsed.get_all("Tag", [])
    tags = [tag.split("-") for tag in raw_tags]
    if not tags or any(len(tag) != 3 for tag in tags):
        raise ValueError("Tags do wheel inválidas")
    compressed = "-".join(".".join(dict.fromkeys(tag[i] for tag in tags)) for i in range(3))
    build = parsed.get("Build")
    suffix = "-" + str(build) if build is not None else ""
    return name.replace("-", "_") + "-" + version + suffix + "-" + compressed + ".whl"


def pins() -> dict[str, tuple[str, str]]:
    result: dict[str, tuple[str, str]] = {}
    for line in (ROOT / "requirements.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        match = re.fullmatch(r"([a-z0-9-]+)==([0-9.]+) --hash=sha256:([a-f0-9]{64})", line)
        if match is None or match[1] in result:
            raise ValueError("Lock de runtime inválido")
        result[match[1]] = match[2], match[3]
    return result


def member_records(content: bytes) -> list[JSONValue]:
    return [
        {"path": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        for name, data in sorted(zip_files(content).items())
    ]


def provenance(content: bytes, identity: dict[str, JSONValue]) -> None:
    if identity["sourceState"] != "clean" or not isinstance(identity["sourceCommit"], str):
        raise ValueError("Entrega exige proveniência limpa")
    values = committed_files(identity["sourceCommit"])
    if fingerprint(b"vet-knowledge.source.v1\n", values) != identity["sourceTreeDigest"]:
        raise ValueError("Código não corresponde ao commit declarado")
    raw = zip_files(content)["vet_knowledge/_build.json"]
    bundled: object = json.loads(raw)
    if not isinstance(bundled, dict) or bundled.get("identity") != identity:
        raise ValueError("Identidade interna do wheel divergente")


def conformance(destination: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="validator-conformance-") as folder:
        base = Path(folder)
        cases: list[JSONValue] = []
        seen: set[str] = set()
        fixtures = {
            "regulation": ROOT / "tests/fixtures/reading-regulation",
            "life": ROOT / "authoring/examples/life",
            "substances": ROOT / "authoring/examples/substances/enriched",
            "protocol": ROOT / "authoring/examples/protocols/minimal",
            "editorial": ROOT / "authoring/examples/editorial",
        }
        for name, source in fixtures.items():
            target = base / "sources" / name
            for part in ("knowledge", "knowledge-taxonomies"):
                original = source / part
                if original.absolute() != original.resolve():
                    raise ValueError("Fixture não pode atravessar symlinks")
                shutil.copytree(original, target / part, symlinks=True)
            paths = list(target.rglob("_entity.json"))
            for path in paths:
                seen.add(str(obj(read_json(path.parent, path.name))["profile"]))
            cases.append(
                {
                    "name": name,
                    "root": f"sources/{name}/knowledge",
                    "mode": "authoring",
                    "exitCode": 0,
                    "report": report("authoring", len(paths), 0, []),
                }
            )
        for locale in LOCALES:
            cases.append(
                {
                    "name": "editorial-" + locale.lower(),
                    "root": "sources/editorial/knowledge",
                    "mode": "publication",
                    "ids": ["example-entity"],
                    "locale": locale,
                    "exitCode": 0,
                    "report": report("publication", 1, 1, []),
                }
            )
        negative_cases(base, cases)
        profiles: list[JSONValue] = [profile for profile in sorted(seen)]
        specification: dict[str, JSONValue] = {
            "schemaVersion": 1,
            "profiles": profiles,
            "cases": cases,
        }
        with SchemaStore(fixture_root=ROOT) as store:
            errors = store.errors(
                "tests/contracts/validator-conformance.schema.json", specification, "."
            )
            if errors:
                raise InputError(errors[0])
            if seen != set(Catalog(store).bindings):
                raise ValueError("Conformidade não cobre os perfis instalados")
        (base / "cases.json").write_text(json.dumps(specification, indent=2) + "\n")
        shutil.copyfile(ROOT / "tests/distribution/verify.py", base / "verify.py")
        with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(base.rglob("*")):
                if path.is_symlink() or not (path.is_dir() or path.is_file()):
                    raise ValueError("Fixture deve conter arquivos/diretórios regulares")
                if path.is_file():
                    entry = zipfile.ZipInfo(
                        path.relative_to(base).as_posix(), (2026, 1, 1, 0, 0, 0)
                    )
                    entry.external_attr = 0o100644 << 16
                    entry.compress_type = zipfile.ZIP_DEFLATED
                    with open_regular(base, path.relative_to(base).as_posix()) as stream:
                        archive.writestr(entry, stream.read())


def report(
    mode: str, entities: int, selected: int, diagnostics: list[JSONValue]
) -> dict[str, JSONValue]:
    return {
        "mode": mode,
        "entities": entities,
        "selected": selected,
        "diagnostics": diagnostics,
        "truncated": False,
    }


def negative_cases(base: Path, cases: list[JSONValue]) -> None:
    for name in ("json", "version", "reference", "code"):
        root = base / "sources" / name
        (root / "knowledge-taxonomies").mkdir(parents=True)
        (root / "knowledge-taxonomies/README.md").write_text("Synthetic conformance fixture\n")
        relative = (
            "knowledge/biomedical/life/editorial/example/_entity.json"
            if name == "reference"
            else "knowledge/catalog/manufacturers/editorial/example/_entity.json"
        )
        path = root / relative
        path.parent.mkdir(parents=True)
        if name == "json":
            path.write_text('{\n"id":\n}')
            diagnostic: dict[str, JSONValue] = {
                "code": "json.syntax",
                "file": relative,
                "pointer": "",
                "message": "Expecting value",
                "line": 3,
                "column": 1,
            }
        else:
            value: dict[str, JSONValue] = {
                "id": name + "-entry",
                "profile": "catalog.organization",
                "schemaVersion": 999,
                "localizedContent": {"name": {}},
                "data": {},
            }
            diagnostic = {
                "code": "profile.version",
                "file": relative,
                "pointer": "/schemaVersion",
                "message": "Versão do perfil não registrada",
                "relatedId": name + "-entry",
            }
            if name == "reference":
                value.update(
                    profile="life.entry",
                    schemaVersion=1,
                    data={"classification": {"id": "missing", "profile": "life.taxon"}},
                )
                diagnostic = {
                    "code": "reference.missing",
                    "file": relative,
                    "pointer": "/data/classification/id",
                    "message": "Entidade de destino não encontrada",
                    "relatedId": "missing",
                }
            if name == "code":
                value["schemaVersion"] = 1
                (root / "knowledge/vet_knowledge.py").write_text(
                    "raise RuntimeError('Untrusted source code imported')\n"
                )
                diagnostic = {
                    "code": "path.file",
                    "file": "knowledge/vet_knowledge.py",
                    "pointer": "",
                    "message": "Arquivo não reconhecido na fonte",
                }
            path.write_text(json.dumps(value))
        cases.append(
            {
                "name": name,
                "root": f"sources/{name}/knowledge",
                "mode": "authoring",
                "exitCode": 1,
                "report": report(
                    "authoring", 1 if name in ("reference", "code") else 0, 0, [diagnostic]
                ),
            }
        )


def runtime_lock(identity: dict[str, JSONValue], wheel: dict[str, JSONValue]) -> str:
    lines = [
        name + "==" + version + " --hash=sha256:" + digest
        for name, (version, digest) in sorted(pins().items())
    ]
    lines.append(
        "vet-knowledge=="
        + str(identity["packageVersion"])
        + " --hash=sha256:"
        + str(wheel["sha256"])
    )
    return "\n".join(lines) + "\n"


def prepare(destination: Path) -> dict[str, JSONValue]:
    if (
        sys.version_info[:3] != (3, 14, 10)
        or sys.platform != "linux"
        or platform.machine() != "x86_64"
    ):
        raise ValueError("Entrega certificada para CPython 3.14.10 / Linux x86_64")
    if any(
        destination.resolve().is_relative_to((ROOT / name).resolve())
        for name in ("knowledge", "knowledge-test", "knowledge-taxonomies")
    ):
        raise ValueError("A entrega deve ficar fora das raízes da fonte")
    build = obj(read_json(WORK, "build.json"))
    identity = obj(build["identity"])
    if identity != installed_identity().to_dict():
        raise ValueError("Preparar a instalação correspondente ao build")
    if identity["sourceTreeDigest"] != fingerprint(
        b"vet-knowledge.source.v1\n", source_files(ROOT)
    ):
        raise ValueError("Build desatualizado")
    content = read_artifact(ROOT, build["wheel"])
    provenance(content, identity)
    destination.mkdir(parents=True, exist_ok=False)
    try:
        wheels = destination / "wheels"
        wheels.mkdir()
        own = wheels / Path(str(obj(build["wheel"])["path"])).name
        own.write_bytes(content)
        dependencies: list[JSONValue] = []
        available: dict[str, tuple[Path, str]] = {}
        approved = {digest for _, digest in pins().values()}
        for path in sorted((WORK / "dependencies").glob("*.whl")):
            if path.is_symlink() or path.stat().st_size > 64 * 1024**2:
                raise ValueError("Arquivo de dependência inválido")
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() not in approved:
                raise ValueError("Wheel não pertence ao lock aprovado")
            name, version = metadata(data)
            if name in available or path.name != wheel_filename(data):
                raise ValueError("Nome/tag de dependência divergente ou repetido")
            available[name] = path, version
        for name, (version, digest) in sorted(pins().items()):
            path, actual_version = available[name]
            if actual_version != version or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError("Wheel de terceiro diverge do lock: " + name)
            target = wheels / path.name
            shutil.copyfile(path, target)
            dependencies.append(
                {"distribution": name, "version": version, "wheel": artifact(target, destination)}
            )
        (destination / "runtime.txt").write_text(runtime_lock(identity, artifact(own, destination)))
        conformance(destination / "conformance.zip")
        result: dict[str, JSONValue] = {
            "schemaVersion": 1,
            "identity": identity,
            "sourceDateEpoch": build["sourceDateEpoch"],
            "environment": {
                "implementation": "cpython",
                "python": "3.14.10",
                "platform": "linux_x86_64",
                "backend": "flit_core==4.2.0",
                "pip": "26.3",
            },
            "wheel": artifact(own, destination),
            "wheelFiles": member_records(content),
            "dependencies": dependencies,
            "runtimeLock": artifact(destination / "runtime.txt", destination),
            "conformance": artifact(destination / "conformance.zip", destination),
        }
        (destination / "delivery.json").write_text(json.dumps(result, indent=2) + "\n")
        verify(destination)
        return result
    except BaseException:
        shutil.rmtree(destination)
        raise


def verify(destination: Path) -> dict[str, JSONValue]:
    result = obj(read_json(destination, "delivery.json"))
    with SchemaStore() as store:
        errors = store.errors("contracts/validation/delivery.schema.json", result, ".")
        if errors:
            raise InputError(errors[0])
    build = obj(read_json(WORK, "build.json"))
    identity = obj(result["identity"])
    if identity != build["identity"] or identity != installed_identity().to_dict():
        raise ValueError("Identidade da entrega não é a aprovada")
    if identity["sourceTreeDigest"] != fingerprint(
        b"vet-knowledge.source.v1\n", source_files(ROOT)
    ):
        raise ValueError("Build desatualizado")
    own = obj(result["wheel"])
    expected = obj(build["wheel"])
    if (own["sha256"], own["bytes"]) != (expected["sha256"], expected["bytes"]):
        raise ValueError("Wheel diverge do artefato aprovado")
    content = read_artifact(destination, own)
    provenance(content, identity)
    epoch = int(
        subprocess.run(
            ["git", "show", "-s", "--format=%ct", str(identity["sourceCommit"])],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
    )
    if result["sourceDateEpoch"] != epoch or build["sourceDateEpoch"] != epoch:
        raise ValueError("Timestamp da entrega diverge do commit declarado")
    expected_name = "vet_knowledge-" + str(identity["packageVersion"]) + "-py3-none-any.whl"
    if Path(str(own["path"])).name != expected_name or metadata(content) != (
        "vet-knowledge",
        identity["packageVersion"],
    ):
        raise ValueError("Nome/metadata do wheel do projeto divergente")
    if (
        zip_files(content)["vet_knowledge-" + str(identity["packageVersion"]) + ".dist-info/WHEEL"]
        .decode()
        .count("Tag: py3-none-any")
        != 1
    ):
        raise ValueError("Tag do wheel do projeto divergente")
    verify_reproduction(identity, own, epoch)
    if result["wheelFiles"] != member_records(content):
        raise ValueError("Inventário de membros divergente")
    locked = read_artifact(destination, result["runtimeLock"]).decode("utf-8")
    if locked != runtime_lock(identity, own):
        raise ValueError("Lock não corresponde aos wheels aprovados")
    dependencies = result["dependencies"]
    assert isinstance(dependencies, list)
    found: set[str] = set()
    for raw in dependencies:
        entry = obj(raw)
        name, version = str(entry["distribution"]), str(entry["version"])
        pin = pins().get(name)
        data = read_artifact(destination, entry["wheel"])
        if name in found or pin is None or pin != (version, str(obj(entry["wheel"])["sha256"])):
            raise ValueError("Dependência não aprovada")
        if metadata(data) != (name, version) or Path(
            str(obj(entry["wheel"])["path"])
        ).name != wheel_filename(data):
            raise ValueError("Metadata/nome/tag de dependência divergente")
        found.add(name)
    if found != set(pins()):
        raise ValueError("Conjunto de dependências incompleto")
    actual_conformance = read_artifact(destination, result["conformance"])
    zip_files(actual_conformance)
    with tempfile.TemporaryDirectory(prefix="validator-conformance-check-") as folder:
        expected_conformance = Path(folder) / "conformance.zip"
        conformance(expected_conformance)
        if expected_conformance.read_bytes() != actual_conformance:
            raise ValueError("Conformidade desatualizada em relação aos materiais revisados")
    return result


def verify_reproduction(
    identity: dict[str, JSONValue], own: dict[str, JSONValue], epoch: int
) -> None:
    raw = obj(read_json(WORK, "reproduction.json"))
    builds = raw.get("builds")
    if raw.get("valid") is not True or not isinstance(builds, list) or len(builds) < 2:
        raise ValueError("Reprodução exige pelo menos dois builds")
    paths: set[str] = set()
    for item in builds:
        build = obj(item)
        wheel = obj(build["wheel"])
        path = str(wheel["path"])
        if path in paths or not safe_relative(path).is_relative_to(".work/package"):
            raise ValueError("Reprodução exige artefatos distintos na pasta operacional")
        paths.add(path)
        if (
            build["identity"] != identity
            or wheel["sha256"] != own["sha256"]
            or build["sourceDateEpoch"] != epoch
        ):
            raise ValueError("Reprodução diverge da entrega")
        read_artifact(ROOT, wheel)


def verify_installation(destination: Path, python: Path) -> None:
    manifest = verify(destination)
    if not python.is_file():
        raise ValueError(
            "Preparar explicitamente o ambiente de entrega: " + str(python.parent.parent)
        )
    with tempfile.TemporaryDirectory(prefix="validator-delivery-acceptance-") as folder:
        base = Path(folder)
        probe = subprocess.run(
            [
                str(python),
                "-I",
                "-B",
                "-c",
                "import importlib.metadata as m,json,re,sys,sysconfig,vet_knowledge as v; "
                "print(json.dumps({'python':list(sys.version_info[:3]),'module':v.__file__,"
                "'siteRoot':sysconfig.get_path('purelib'),"
                "'distributions':{re.sub(r'[-_.]+','-',d.metadata['Name']).lower():d.version "
                "for d in m.distributions()}}))",
            ],
            cwd=base,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        if probe.returncode != 0:
            raise ValueError("Ambiente não consegue importar o pacote instalado")
        details = obj(json.loads(probe.stdout))
        expected: dict[str, JSONValue] = {name: version for name, (version, _) in pins().items()}
        expected.update(
            pip="26.3", **{"vet-knowledge": obj(manifest["identity"])["packageVersion"]}
        )
        location = Path(str(details.get("module", "")))
        if (
            details.get("python") != [3, 14, 10]
            or details.get("distributions") != expected
            or location.absolute() != location.resolve()
            or not location.resolve().is_relative_to(python.parent.parent.resolve())
        ):
            raise ValueError("Ambiente diverge da instalação regular e das dependências aprovadas")
        site_root = Path(str(details.get("siteRoot", "")))
        if not site_root.resolve().is_relative_to(python.parent.parent.resolve()):
            raise ValueError("Ambiente resolve bibliotecas fora da instalação regular")
        wheels: list[JSONValue] = [manifest["wheel"]]
        dependencies = manifest["dependencies"]
        assert isinstance(dependencies, list)
        wheels.extend(obj(entry)["wheel"] for entry in dependencies)
        for wheel in wheels:
            for name, content in zip_files(read_artifact(destination, wheel)).items():
                if name.endswith(".dist-info/RECORD"):
                    continue
                if ".data/" in name:
                    raise ValueError("Wheel exige mapeamento explícito de dados de instalação")
                with open_regular(site_root, name) as stream:
                    actual_bytes = stream.read(len(content) + 1)
                if actual_bytes != content:
                    raise ValueError("Ambiente diverge dos arquivos dos wheels aprovados")
        (base / "delivery.json").write_text(json.dumps(manifest))
        files = zip_files(read_artifact(destination, manifest["conformance"]))
        for name, data in files.items():
            target = base / safe_relative(name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        result = subprocess.run(
            [
                str(python),
                "-I",
                "-B",
                str(base / "verify.py"),
                "--descriptor",
                str(base / "delivery.json"),
            ],
            cwd=base,
            capture_output=True,
            text=True,
            timeout=180,
            check=False,
        )
        if result.returncode:
            raise ValueError("Conformidade instalada falhou: " + result.stderr[-4000:])
        response = obj(json.loads(result.stdout))
        if response.get("valid") is not True:
            raise ValueError("Conformidade não comprovada")
        print(json.dumps(response))


def main() -> int:
    parser = argparse.ArgumentParser(description="Preparar/conferir a entrega sem instalar")
    parser.add_argument("action", choices=("prepare", "check"))
    parser.add_argument("--destination", type=Path, default=DELIVERY)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            prepare(args.destination.absolute())
        else:
            verify_installation(args.destination.absolute(), PYTHON)
    except (OSError, ValueError, InputError, KeyError, subprocess.CalledProcessError) as error:
        print("FAIL: " + str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
