from __future__ import annotations

import argparse
import copy
import json
import os
import platform
import resource
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

from tools.reading import Reader
from tools.reading_source import canonical, obj, snapshot, string
from vet_knowledge.io import InputError, JSONValue, read_json
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import validate

REPO = Path(__file__).resolve().parents[1]
PROFILES = {
    "life.entry": "biomedical/life/editorial",
    "substance.definition": "biomedical/substance/editorial",
    "condition.monograph": "biomedical/conditions/editorial",
    "catalog.organization": "catalog/manufacturers/editorial",
    "catalog.product": "catalog/products/editorial",
    "clinical.protocol": "clinical/protocol/editorial",
    "geo.place": "geo/places/editorial",
}


def prepare(base: Path) -> dict[str, dict[str, JSONValue]]:
    templates: dict[str, dict[str, JSONValue]] = {}
    for name in ("knowledge-taxonomies", "knowledge-test"):
        shutil.copytree(REPO / name, base / name)
    for name in ("knowledge-taxonomies", "knowledge-test"):
        for path in sorted((base / name).rglob("_entity.json")):
            value = obj(json.loads(path.read_text()))
            templates.setdefault(string(value["profile"]), value)
    return templates


def write_entity(root: Path, domain: str, value: dict[str, JSONValue]) -> Path:
    identifier = string(value["id"])
    path = root / domain / "scale" / identifier / "_entity.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(canonical(value))
    return path.parent


def generate_metadata(base: Path, *, count: int) -> dict[str, JSONValue]:
    templates = prepare(base)
    for index in range(count):
        profile = tuple(PROFILES)[index % len(PROFILES)]
        value = copy.deepcopy(templates[profile])
        value["id"] = f"scale-{index:06d}"
        value.pop("identifiers", None)
        value.pop("editorial", None)
        if profile == "catalog.product":
            value["data"] = {
                "kind": "general",
                "organizations": [
                    {
                        "organizationId": templates["catalog.organization"]["id"],
                        "role": "manufacturer",
                        "sourceId": "scale",
                    }
                ],
                "applicableTaxa": [
                    {
                        "taxonId": obj(templates["life.breed-classification"]["data"])["taxonId"],
                        "sourceId": "scale",
                    }
                ],
                "targets": [
                    {
                        "target": {
                            "id": templates["condition.monograph"]["id"],
                            "profile": "condition.monograph",
                        },
                        "purpose": "controls",
                        "sourceId": "scale",
                    }
                ],
            }
            value["sources"] = [{"id": "scale", "title": "Synthetic structure/scale fixture"}]
        elif profile == "geo.place":
            value["data"] = {"kind": "region", "parentId": "br"}
        localized = obj(value["localizedContent"])
        localized["name"] = {"en-US": f"Synthetic scale object {index}"}
        localized["summary"] = {
            "en-US": ("Synthetic scale text. " * 500)[: 4000 + index % 3 * 1500],
            "pt-BR": ("Texto sintético de escala. " * 500)[: 4000 + index % 5 * 700],
        }
        write_entity(base / "knowledge-test", PROFILES[profile], value)
    image = snapshot(base / "knowledge-test")
    return {"entities": len(image.manifests), "jsonBytes": image.json_bytes}


def media_entity(index: int, filename: str, mime: str, kind: str) -> dict[str, JSONValue]:
    return {
        "id": f"scale-media-{index}",
        "profile": "catalog.organization",
        "schemaVersion": 1,
        "localizedContent": {"name": {"en-US": f"Synthetic media owner {index}"}},
        "data": {},
        "sources": [{"id": "scale", "title": "Synthetic media fixture"}],
        "editorial": {
            "resources": [
                {
                    "id": "sample",
                    "kind": kind,
                    "use": "informative",
                    "variants": [{"path": "_media/" + filename, "mimeType": mime}],
                    "creators": ["Veterinary Clinic scale fixture generator"],
                    "license": {"name": "Project test fixture"},
                    "sourceIds": ["scale"],
                    "localizedContent": {"alt": {"en-US": "Synthetic scale sample"}},
                }
            ]
        },
    }


def generate_media(base: Path, *, small_files: int, large_bytes: int) -> dict[str, JSONValue]:
    prepare(base)
    sample = next((base / "knowledge-test").rglob("_media/*.pdf")).read_bytes()
    for index in range(small_files + 1):
        large = index == small_files
        name, mime, kind = (
            ("large.wav", "audio/wav", "audio")
            if large
            else ("sample.pdf", "application/pdf", "document")
        )
        value = media_entity(index, name, mime, kind)
        folder = write_entity(base / "knowledge-test", PROFILES["catalog.organization"], value)
        (folder / "_media").mkdir()
        path = folder / "_media" / name
        if large:
            with wave.open(str(path), "wb") as stream:
                stream.setnchannels(1)
                stream.setsampwidth(1)
                stream.setframerate(8000)
                remaining = large_bytes
                block = bytes(1024**2)
                while remaining:
                    chunk = block[: min(remaining, len(block))]
                    stream.writeframesraw(chunk)
                    remaining -= len(chunk)
        else:
            path.write_bytes(sample)
    image = snapshot(base / "knowledge-test")
    return {
        "entities": len(image.manifests),
        "mediaBytes": image.media_bytes,
        "smallFiles": small_files,
    }


def io_counters() -> dict[str, int]:
    path = Path("/proc/self/io")
    result: dict[str, int] = {}
    for line in path.read_text().splitlines():
        key, value = line.split(":", 1)
        if key in ("rchar", "read_bytes"):
            result[key] = int(value)
    return result


def worker(stage: str, scenario: str, base: Path) -> int:
    budget = obj(read_json(REPO, "tests/scale/budget.json"))
    scenario_budget = obj(budget[scenario])
    start, counters = time.perf_counter(), io_counters()
    result: dict[str, JSONValue]
    try:
        if stage == "generation":
            if scenario == "metadata":
                result = generate_metadata(base, count=int(str(scenario_budget["minimumEntities"])))
            else:
                result = generate_media(
                    base,
                    small_files=int(str(scenario_budget["minimumSmallFiles"])),
                    large_bytes=int(str(scenario_budget["minimumBytes"])),
                )
        elif stage == "validation":
            report = validate(base / "knowledge-test", Catalog(SchemaStore()))
            result = report.to_dict()
            if not report.valid:
                print(json.dumps(result, ensure_ascii=False))
                return 1
        else:
            with Reader(base / "knowledge-test") as reader:
                proof = reader.prove()
                assert reader.before is not None
                small_media_files = sum(
                    1
                    for path, metadata in reader.before.files.items()
                    if "_media" in Path(path).parts and metadata[2] < 1024**2
                )
            result = {
                "entities": proof.entities,
                "jsonBytes": proof.json_bytes,
                "mediaBytes": proof.media_bytes,
                "references": proof.references,
                "profiles": dict(proof.profiles),
                "openedManifestCount": len(proof.inputs),
                "maxTemporaryBytesObserved": proof.temporary_bytes,
                "smallMediaFiles": small_media_files,
            }
    except (InputError, OSError, ValueError) as error:
        print(json.dumps({"valid": False, "error": str(error)}))
        return 1
    after = io_counters()
    result.update(
        {
            "valid": True,
            "stage": stage,
            "scenario": scenario,
            "seconds": round(time.perf_counter() - start, 3),
            "maxRssBytes": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024,
            "readSyscallBytes": after["rchar"] - counters["rchar"],
            "storageReadBytes": after["read_bytes"] - counters["read_bytes"],
        }
    )
    print(json.dumps(result, ensure_ascii=False))
    return 0


def run() -> int:
    budget = obj(read_json(REPO, "tests/scale/budget.json"))
    store = SchemaStore(fixture_root=REPO)
    errors = store.errors(
        "tests/contracts/scale-budget.schema.json", budget, "tests/scale/budget.json"
    )
    if errors:
        raise InputError(errors[0])
    work = REPO / ".work/scale"
    work.mkdir(parents=True, exist_ok=True)
    evidence: list[JSONValue] = []
    valid = True
    for scenario in ("metadata", "media"):
        limits = obj(budget[scenario])
        with tempfile.TemporaryDirectory(prefix=scenario + "-", dir=work) as folder:
            base = Path(folder)
            for stage in ("generation", "validation", "reading"):
                command = [
                    sys.executable,
                    "-m",
                    "tools.scale",
                    "--worker",
                    stage,
                    "--scenario",
                    scenario,
                    "--base",
                    str(base),
                ]
                print(f"START {scenario}/{stage}", flush=True)
                try:
                    process = subprocess.run(
                        command,
                        cwd=REPO,
                        capture_output=True,
                        text=True,
                        timeout=int(str(limits[stage + "TimeoutSeconds"])),
                    )
                except subprocess.TimeoutExpired:
                    evidence.append(
                        {
                            "scenario": scenario,
                            "stage": stage,
                            "valid": False,
                            "error": "Timeout do orçamento excedido",
                        }
                    )
                    valid = False
                    break
                try:
                    result = obj(json.loads(process.stdout))
                except json.JSONDecodeError:
                    result = {
                        "valid": False,
                        "error": process.stderr[-4000:] or process.stdout[-4000:],
                    }
                passed = process.returncode == 0 and result.get("valid") is True
                if passed:
                    passed = (
                        int(str(result["maxRssBytes"])) <= int(str(budget["maxRssMiB"])) * 1024**2
                    )
                if passed and stage == "reading":
                    passed = (
                        int(str(result["maxTemporaryBytesObserved"]))
                        <= int(str(budget["maxTemporaryMiB"])) * 1024**2
                    )
                    if scenario == "metadata":
                        passed = (
                            passed
                            and int(str(result["entities"])) >= int(str(limits["minimumEntities"]))
                            and int(str(result["jsonBytes"]))
                            >= int(str(limits["minimumJsonBytes"]))
                        )
                    else:
                        passed = (
                            passed
                            and int(str(result["mediaBytes"])) >= int(str(limits["minimumBytes"]))
                            and int(str(result["smallMediaFiles"]))
                            >= int(str(limits["minimumSmallFiles"]))
                        )
                result.update({"scenario": scenario, "stage": stage, "passedBudget": passed})
                evidence.append(result)
                print(
                    f"{'PASS' if passed else 'FAIL'} {scenario}/{stage}: " + json.dumps(result),
                    flush=True,
                )
                if not passed:
                    valid = False
                    break
    report: dict[str, JSONValue] = {
        "valid": valid,
        "hardware": {"platform": platform.platform(), "cpuCount": os.cpu_count()},
        "budget": budget,
        "measurements": evidence,
    }
    (work / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    return 0 if valid else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Ensaio integral de escala da fonte")
    parser.add_argument("--worker", choices=("generation", "validation", "reading"))
    parser.add_argument("--scenario", choices=("metadata", "media"))
    parser.add_argument("--base", type=Path)
    args = parser.parse_args()
    if args.worker:
        if args.scenario is None or args.base is None:
            parser.error("Worker exige cenário e diretório")
        return worker(args.worker, args.scenario, args.base)
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
