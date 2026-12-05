from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import package_build
from tools.distribution import prepare, verify, verify_installation
from vet_knowledge.identity import installed_identity
from vet_knowledge.io import InputError
from vet_knowledge.schemas import SchemaStore

REPO = Path(__file__).resolve().parents[1]
PYTHON = REPO / ".work/validator-acceptance/bin/python"


class DistributionFixture(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory(prefix="validator-distribution-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.delivery = self.base / "delivery"
        self.manifest = prepare(self.delivery)


class DistributionTests(DistributionFixture):
    def test_descriptor_and_all_artifacts_are_verifiable(self) -> None:
        self.assertEqual(verify(self.delivery), self.manifest)
        self.assertEqual(self.manifest["identity"], installed_identity().to_dict())
        dependencies = self.manifest["dependencies"]
        assert isinstance(dependencies, list)
        self.assertEqual(len(dependencies), 8)
        self.assertNotIn("duckdb", str(dependencies))

    def test_changed_wheel_fails_before_installation(self) -> None:
        value = self.manifest["wheel"]
        assert isinstance(value, dict) and isinstance(value["path"], str)
        path = self.delivery / value["path"]
        path.write_bytes(path.read_bytes() + b"changed")
        with self.assertRaisesRegex(ValueError, "Integridade"):
            verify(self.delivery)

    def test_changed_runtime_lock_is_rejected(self) -> None:
        (self.delivery / "runtime.txt").write_text("vet-knowledge\n")
        with self.assertRaisesRegex(ValueError, "Integridade"):
            verify(self.delivery)

    def test_duplicate_wheel_member_declaration_is_rejected(self) -> None:
        value = self.manifest["wheelFiles"]
        assert isinstance(value, list)
        value.append(value[0])
        (self.delivery / "delivery.json").write_text(json.dumps(self.manifest))
        with self.assertRaises((ValueError, InputError)):
            verify(self.delivery)

    def test_dependency_wheel_filename_cannot_claim_a_different_tag(self) -> None:
        dependencies = self.manifest["dependencies"]
        assert isinstance(dependencies, list) and isinstance(dependencies[0], dict)
        wheel = dependencies[0]["wheel"]
        assert isinstance(wheel, dict) and isinstance(wheel["path"], str)
        source = self.delivery / wheel["path"]
        target = source.with_name("attrs-26.1.0-cp39-none-any.whl")
        source.rename(target)
        wheel["path"] = target.relative_to(self.delivery).as_posix()
        (self.delivery / "delivery.json").write_text(json.dumps(self.manifest))
        with self.assertRaisesRegex(ValueError, "tag"):
            verify(self.delivery)

    def test_epoch_must_match_the_declared_source_commit(self) -> None:
        epoch = self.manifest["sourceDateEpoch"]
        assert isinstance(epoch, int)
        self.manifest["sourceDateEpoch"] = epoch + 1
        (self.delivery / "delivery.json").write_text(json.dumps(self.manifest))
        with self.assertRaisesRegex(ValueError, "Timestamp"):
            verify(self.delivery)

    def test_reproduction_epoch_cannot_be_redeclared(self) -> None:
        work = self.base / "epoch-work"
        work.mkdir()
        shutil.copyfile(REPO / ".work/package/build.json", work / "build.json")
        reproduction = json.loads((REPO / ".work/package/reproduction.json").read_text())
        reproduction["builds"][0]["sourceDateEpoch"] += 1
        (work / "reproduction.json").write_text(json.dumps(reproduction))
        with (
            patch("tools.distribution.WORK", work),
            self.assertRaisesRegex(ValueError, "Reprodução"),
        ):
            verify(self.delivery)

    def test_unapproved_identity_is_rejected(self) -> None:
        value = self.manifest["identity"]
        assert isinstance(value, dict)
        value["validationContractDigest"] = "0" * 64
        (self.delivery / "delivery.json").write_text(json.dumps(self.manifest))
        with self.assertRaisesRegex(ValueError, "Identidade"):
            verify(self.delivery)

    def test_artifact_cannot_escape_or_be_a_symlink(self) -> None:
        value = self.manifest["conformance"]
        assert isinstance(value, dict) and isinstance(value["path"], str)
        path = self.delivery / value["path"]
        outside = self.base / "outside.zip"
        path.rename(outside)
        path.symlink_to(outside)
        with self.assertRaises((ValueError, InputError)):
            verify(self.delivery)

    def test_package_absence_never_reports_source_valid(self) -> None:
        python = REPO / ".work/validator-build/bin/python"
        process = subprocess.run(
            [str(python), "-I", "-B", "-m", "vet_knowledge", "describe"],
            cwd=self.base,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(process.returncode, 0)
        self.assertEqual(process.stdout, "")

    def test_recorded_release_is_reproducible_without_changing_checkout(self) -> None:
        identity = installed_identity()
        assert identity.source_commit is not None
        before = (REPO / ".work/package/build.json").read_bytes()
        result = subprocess.run(
            [
                str(REPO / ".work/validator-build/bin/python"),
                "-m",
                "tools.package_build",
                "--reproduce",
                "--commit",
                identity.source_commit,
            ],
            cwd=REPO,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((REPO / ".work/package/build.json").read_bytes(), before)
        self.assertEqual(verify(self.delivery), self.manifest)

    def test_changed_rule_requires_a_new_artifact_without_schema_change(self) -> None:
        clone = self.base / "source"
        original = package_build.source_files(REPO)
        for name, content in original.items():
            target = clone / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        target = clone / "src/vet_knowledge/validation.py"
        rule_text = target.read_text()
        self.assertIn("MAX_ENTITIES = 100_000", rule_text)
        target.write_text(rule_text.replace("MAX_ENTITIES = 100_000", "MAX_ENTITIES = 99_999"))
        current = package_build.source_files(clone)
        self.assertEqual(
            {k: v for k, v in original.items() if k.endswith(".json")},
            {k: v for k, v in current.items() if k.endswith(".json")},
        )
        output = clone / ".work/package"
        output.mkdir(parents=True)
        shutil.copyfile(REPO / ".work/package/build.json", output / "build.json")
        with (
            patch.object(package_build, "ROOT", clone),
            patch.object(package_build, "OUTPUT", output),
        ):
            with self.assertRaisesRegex(ValueError, "desatualizado"):
                package_build.check()

    def test_delivery_cannot_write_inside_authoring_roots(self) -> None:
        with patch("tools.distribution.ROOT", self.base):
            for name in ("knowledge", "knowledge-test", "knowledge-taxonomies"):
                with self.subTest(root=name), self.assertRaisesRegex(ValueError, "fonte"):
                    prepare(self.base / name / "delivery")
                self.assertFalse((self.base / name).exists())

    def test_reproduction_cannot_reuse_one_artifact_as_two_builds(self) -> None:
        work = self.base / "work"
        work.mkdir()
        shutil.copyfile(REPO / ".work/package/build.json", work / "build.json")
        reproduction = json.loads((REPO / ".work/package/reproduction.json").read_text())
        reproduction["builds"][1] = reproduction["builds"][0]
        (work / "reproduction.json").write_text(json.dumps(reproduction))
        with (
            patch("tools.distribution.WORK", work),
            self.assertRaisesRegex(ValueError, "Reprodução"),
        ):
            verify(self.delivery)


class RuntimeDeliveryTests(DistributionFixture):
    def test_relocated_delivery_runs_without_checkout_on_python_path(self) -> None:
        self.assertTrue(PYTHON.is_file(), "Preparar explicitamente o ambiente de aceitação")
        moved = self.base / "relocated"
        self.delivery.rename(moved)
        verify_installation(moved, PYTHON)

    def test_runtime_rejects_incompatible_digest_before_reading_source(self) -> None:
        self.assertTrue(PYTHON.is_file(), "Preparar explicitamente o ambiente de aceitação")
        identity = installed_identity().to_dict()
        changed = {**identity, "validationContractDigest": "0" * 64}
        request = {
            "protocolVersion": 1,
            "action": "validate",
            "root": "/missing/knowledge",
            "mode": "authoring",
            "expectedIdentity": changed,
        }
        process = subprocess.run(
            [str(PYTHON), "-I", "-B", "-m", "vet_knowledge", "request"],
            input=json.dumps(request),
            cwd=self.base,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        self.assertEqual(process.returncode, 4, process.stdout + process.stderr)
        value = json.loads(process.stdout)
        self.assertEqual(value["status"], "identity_mismatch")
        self.assertEqual(value["identity"], identity)

    def test_acceptance_environment_cannot_contain_unreviewed_distributions(self) -> None:
        self.assertTrue(PYTHON.is_file(), "Preparar explicitamente o ambiente de aceitação")
        environment = self.base / "environment-extra"
        shutil.copytree(PYTHON.parent.parent, environment, symlinks=True)
        locations = list(environment.glob("lib/python*/site-packages"))
        self.assertEqual(len(locations), 1)
        metadata = locations[0] / "unreviewed-1.0.0.dist-info"
        metadata.mkdir()
        (metadata / "METADATA").write_text("Name: unreviewed\nVersion: 1.0.0\n")
        with self.assertRaisesRegex(ValueError, "Ambiente"):
            verify_installation(self.delivery, environment / "bin/python")

    def test_missing_installed_contract_is_internal_failure(self) -> None:
        self.assertTrue(PYTHON.is_file(), "Preparar explicitamente o ambiente de aceitação")
        environment = self.base / "environment"
        shutil.copytree(PYTHON.parent.parent, environment, symlinks=True)
        paths = list(
            environment.glob(
                "lib/python*/site-packages/vet_knowledge/contracts/knowledge/common/id.schema.json"
            )
        )
        self.assertEqual(len(paths), 1)
        paths[0].unlink()
        result = subprocess.run(
            [str(environment / "bin/python"), "-I", "-B", "-m", "vet_knowledge", "describe"],
            cwd=self.base,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "internal_error")


class ConformanceContractTests(unittest.TestCase):
    def test_cases_require_expected_reports_and_explicit_publication_options(self) -> None:
        with SchemaStore(fixture_root=REPO) as store:
            name = "tests/contracts/validator-conformance.schema.json"
            self.assertTrue(
                store.errors(name, {"schemaVersion": 1, "profiles": [], "cases": []}, ".")
            )


if __name__ == "__main__":
    unittest.main()
