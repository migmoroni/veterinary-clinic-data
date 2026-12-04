from __future__ import annotations

import base64
import copy
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from vet_knowledge.io import JSONValue, read_json
from vet_knowledge.model import Facts, Report
from vet_knowledge.schemas import LOCALES, Catalog, SchemaStore
from vet_knowledge.validation import INSPECTORS, validate

REPO = Path(__file__).resolve().parents[1]


def obj(value: JSONValue) -> dict[str, JSONValue]:
    assert isinstance(value, dict)
    return value


def items(value: JSONValue) -> list[JSONValue]:
    assert isinstance(value, list)
    return value


class EditorialTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "knowledge"
        shutil.copytree(REPO / "tests/fixtures/editorial", self.root.parent, dirs_exist_ok=True)
        self.folder = self.root / "example"
        self.catalog = Catalog(
            SchemaStore(fixture_root=REPO), REPO / "tests/contracts/profiles.json"
        )
        self.rules = {**INSPECTORS, "test.record": lambda _: Facts()}

    def value(self) -> dict[str, JSONValue]:
        return obj(read_json(self.root, "example/_entity.json"))

    def write(self, value: JSONValue) -> None:
        (self.folder / "_entity.json").write_text(json.dumps(value))

    def registry(self) -> dict[str, JSONValue]:
        return obj(read_json(self.root.parent, "knowledge-taxonomies/_standards/sections.json"))

    def registry_write(self, value: JSONValue) -> None:
        (self.root.parent / "knowledge-taxonomies/_standards/sections.json").write_text(
            json.dumps(value)
        )

    def document(self, content: str, locale: str = "pt-BR") -> None:
        (self.folder / "_content" / (locale + ".md")).write_text(content)

    def text(self, locale: str = "pt-BR") -> str:
        return (self.folder / "_content" / (locale + ".md")).read_text()

    def append(self, content: str, locale: str = "pt-BR") -> None:
        self.document(
            self.text(locale).replace("## [Sources]", content + "\n\n## [Sources]"), locale
        )

    def report(
        self, locale: str | None = None, ids: tuple[str, ...] = ("example-entity",)
    ) -> Report:
        return validate(
            self.root,
            self.catalog,
            inspectors=self.rules,
            mode="authoring" if locale is None else "publication",
            locale=locale,
            ids=() if locale is None else ids,
        )

    def error(self, code: str, report: Report | None = None) -> None:
        result = self.report() if report is None else report
        self.assertIn(code, [d.code for d in result.diagnostics], result.to_dict())

    def media(self, kind: str = "image", *, locale: str | None = None) -> dict[str, JSONValue]:
        if kind == "image":
            content = base64.b64decode(
                "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a3S8AAAAASUVORK5CYII="
            )
            extension, mime = "png", "image/png"
        elif kind == "audio":
            output = BytesIO()
            with wave.open(output, "wb") as audio:
                audio.setnchannels(1)
                audio.setsampwidth(2)
                audio.setframerate(8000)
                audio.writeframes(b"\x00\x00" * 8)
            content, extension, mime = output.getvalue(), "wav", "audio/wav"
        elif kind == "video":
            content = struct.pack(">I4s4sI4s", 20, b"ftyp", b"isom", 0, b"isom") + struct.pack(
                ">I4s", 8, b"mdat"
            )
            extension, mime = "mp4", "video/mp4"
        else:
            content, extension, mime = (
                b"%PDF-1.7\n1 0 obj\n<<>>\nendobj\n%%EOF\n",
                "pdf",
                "application/pdf",
            )
        path = "_media/" + kind + "." + extension
        target = self.folder / path
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(content)
        variant: dict[str, JSONValue] = {"path": path, "mimeType": mime}
        if locale is not None:
            variant["locale"] = locale
        resource: dict[str, JSONValue] = {
            "id": kind,
            "kind": kind,
            "use": "informative",
            "variants": [variant],
            "creators": ["Synthetic author"],
            "license": {"name": "Synthetic test permission"},
            "localizedContent": {
                "alt": {language: "Synthetic alt" for language in LOCALES},
                "caption": {language: "Synthetic caption" for language in LOCALES},
            },
            "sourceIds": ["reference-a"],
        }
        value = self.value()
        resources = obj(value["editorial"]).setdefault("resources", [])
        items(resources).append(resource)
        self.write(value)
        marker = "!" if kind == "image" else ""
        for language in LOCALES:
            self.append(marker + "[Synthetic](../" + path + ")", language)
        return resource

    def test_six_locales_publish_and_optional_section_absent(self) -> None:
        self.assertTrue(self.report().valid, self.report().to_dict())
        for locale in LOCALES:
            with self.subTest(locale=locale):
                self.assertTrue(self.report(locale).valid, self.report(locale).to_dict())

    def test_reorder_and_translate_heading_preserves_section(self) -> None:
        parts = self.text().split("## [Sources]")
        self.document(
            "## [Bibliografia](#references)\n\n[Base](source:reference-a)\n\n"
            + parts[0].replace("Synthetic pt-BR", "Título livre")
        )
        self.assertTrue(self.report("pt-BR").valid, self.report("pt-BR").to_dict())

    def test_unknown_section(self) -> None:
        self.document(self.text().replace("#description", "#unknown"))
        self.error("editorial.section_unknown")

    def test_duplicate_section(self) -> None:
        self.document(self.text() + "\n## [Again](#description)\n\nText\n")
        self.error("editorial.section_duplicate")

    def test_h2_requires_single_link(self) -> None:
        self.document(self.text().replace("## [Synthetic pt-BR](#description)", "## Descrição"))
        self.error("editorial.section_syntax")

    def test_content_before_first_section(self) -> None:
        self.document("Unassigned paragraph.\n\n" + self.text())
        self.error("editorial.section_missing")

    def test_required_section_empty_at_publication(self) -> None:
        self.document(self.text().replace("Synthetic content.", ""))
        self.assertTrue(self.report().valid)
        self.error("editorial.section_empty", self.report("pt-BR"))

    def test_optional_section_and_subheadings(self) -> None:
        self.append("### Subheading\n\nText\n\n## [Optional](#characteristics)\n\nText.")
        self.assertTrue(self.report("pt-BR").valid, self.report("pt-BR").to_dict())

    def test_no_document_translation_fallback(self) -> None:
        value = self.value()
        del obj(obj(value["editorial"])["documents"])["fr-FR"]
        self.write(value)
        (self.folder / "_content/fr-FR.md").unlink()
        self.assertTrue(self.report().valid)
        self.error("editorial.translation", self.report("fr-FR"))

    def test_document_path_matches_locale(self) -> None:
        value = self.value()
        obj(obj(obj(value["editorial"])["documents"])["fr-FR"])["path"] = "_content/en-US.md"
        self.write(value)
        self.error("editorial.document_path")

    def test_duplicate_document_id(self) -> None:
        value = self.value()
        obj(obj(obj(value["editorial"])["documents"])["fr-FR"])["id"] = "doc-en-US"
        self.write(value)
        self.error("editorial.document_duplicate")

    def test_draft_blocks_publication_only(self) -> None:
        value = self.value()
        obj(obj(obj(value["editorial"])["documents"])["pt-BR"])["status"] = "draft"
        self.write(value)
        self.assertTrue(self.report().valid)
        self.error("editorial.review", self.report("pt-BR"))

    def test_missing_document(self) -> None:
        (self.folder / "_content/pt-BR.md").unlink()
        self.error("io.read")

    def test_orphan_document(self) -> None:
        (self.folder / "_content/extra.md").write_text("Unexpected")
        self.error("path.unregistered")

    def test_registry_missing(self) -> None:
        (self.root.parent / "knowledge-taxonomies/_standards/sections.json").unlink()
        self.error("editorial.registry_missing")

    def test_registry_duplicate_key(self) -> None:
        registry = self.registry()
        entries = items(registry["sections"])
        entries.append({**obj(entries[0]), "titles": {"pt-BR": "Other"}})
        self.registry_write(registry)
        self.error("editorial.registry_duplicate")

    def test_registry_unknown_profile(self) -> None:
        registry = self.registry()
        obj(items(registry["profiles"])[0])["profile"] = "unknown.profile"
        self.registry_write(registry)
        self.error("editorial.registry_profile")

    def test_registry_cannot_weaken_condition_minimum(self) -> None:
        registry = self.registry()
        for rule in items(registry["profiles"]):
            if obj(rule)["profile"] == "condition.monograph":
                obj(rule)["requiredSections"] = []
        self.registry_write(registry)
        self.error("editorial.registry_minimum")

    def test_registry_missing_localized_title(self) -> None:
        registry = self.registry()
        del obj(obj(items(registry["sections"])[0])["titles"])["fr-FR"]
        self.registry_write(registry)
        self.assertTrue(self.report().valid)
        self.error("editorial.title_translation", self.report("fr-FR"))

    def test_source_reference_link_resolves(self) -> None:
        self.document(self.text().replace("source:reference-a", "source:missing"))
        self.error("reference.source")

    def test_section_sources_must_exist(self) -> None:
        value = self.value()
        obj(obj(obj(obj(value["editorial"])["documents"])["pt-BR"])["sectionSources"])[
            "missing"
        ] = ["absent"]
        self.write(value)
        self.error("editorial.source_section")
        self.error("reference.source")

    def test_source_used_in_section_requires_bibliography(self) -> None:
        self.document(self.text().split("## [Sources]")[0])
        self.assertTrue(self.report().valid)
        self.error("editorial.bibliography", self.report("pt-BR"))

    def test_reference_style_links_are_checked(self) -> None:
        self.append("[Unknown][ref]\n\n[ref]: source:missing")
        self.error("reference.source")

    def test_code_samples_do_not_create_links(self) -> None:
        self.append(
            "```markdown\n[Unknown](source:missing)\n## [Bad](#unknown)\n```\n\n"
            "`[Inline](file:/etc/passwd)`"
        )
        self.assertTrue(self.report().valid, self.report().to_dict())

    def test_html_is_literal_and_does_not_create_embedded_media(self) -> None:
        self.append('<script>alert(1)</script>\n\n<img src="https://example.org/a.png">')
        self.assertTrue(self.report().valid, self.report().to_dict())

    def test_forbidden_url_schemes_and_network_paths(self) -> None:
        original = self.text()
        for destination in (
            "javascript:alert(1)",
            "data:text/plain,abc",
            "file:/etc/passwd",
            "ftp://example.org/x",
            "//example.org/x",
            "/etc/passwd",
            "../_media/%2e%2e/%2e%2e/outside.png",
        ):
            with self.subTest(destination=destination):
                self.document(original)
                self.append("[Unsafe](" + destination + ")")
                self.assertFalse(self.report().valid)

    def test_http_and_autolinks_allowed_but_remote_images_rejected(self) -> None:
        self.append("<https://example.org/source>\n\n[External](http://example.org/source)")
        self.assertTrue(self.report().valid)
        self.append("![Image](https://example.org/image.png)")
        self.error("editorial.remote_media")

    def test_missing_local_media_and_fragment(self) -> None:
        self.append("[Missing](../_media/missing.png)\n\n[Fragment](#absent)")
        self.error("editorial.media_missing")
        self.error("editorial.fragment")

    def test_entity_link_requires_existing_and_selected_dependency(self) -> None:
        target = self.value()
        target["id"] = "target"
        target.pop("editorial")
        (self.root / "other").mkdir()
        (self.root / "other/_entity.json").write_text(json.dumps(target))
        self.append("[Related](entity:target)")
        self.assertTrue(self.report().valid)
        self.error("publication.dependency", self.report("pt-BR"))
        self.assertTrue(self.report("pt-BR", ("example-entity", "target")).valid)
        self.append("[Missing](entity:absent)")
        self.error("reference.missing")

    def test_four_media_kinds_shared_across_all_locales(self) -> None:
        for kind in ("image", "audio", "video", "document"):
            self.media(kind)
        self.assertTrue(self.report().valid, self.report().to_dict())
        for locale in LOCALES:
            self.assertTrue(self.report(locale).valid, self.report(locale).to_dict())

    def test_variant_locale_no_fallback(self) -> None:
        self.media(locale="pt-BR")
        self.assertTrue(self.report("pt-BR").valid)
        self.error("editorial.media_translation", self.report("en-US"))

    def test_duplicate_resource_id(self) -> None:
        resource = self.media()
        value = self.value()
        items(obj(value["editorial"])["resources"]).append({**resource, "creators": ["Other"]})
        self.write(value)
        self.error("editorial.media_duplicate")

    def test_shared_and_localized_variant_cannot_mix(self) -> None:
        self.media()
        value = self.value()
        variants = items(obj(items(obj(value["editorial"])["resources"])[0])["variants"])
        variants.append({**obj(variants[0]), "locale": "pt-BR"})
        self.write(value)
        self.error("editorial.variant_duplicate")

    def test_duplicate_variant_path_or_locale(self) -> None:
        self.media(locale="pt-BR")
        value = self.value()
        variants = items(obj(items(obj(value["editorial"])["resources"])[0])["variants"])
        variants.append({**obj(variants[0]), "locale": "en-US"})
        self.write(value)
        self.error("editorial.media_path_duplicate")

    def test_binary_signature_must_match_mime(self) -> None:
        self.media()
        (self.folder / "_media/image.png").write_bytes(b"not an image")
        self.error("media.signature")

    def test_mime_extension_and_kind_must_agree(self) -> None:
        self.media()
        value = self.value()
        resource = obj(items(obj(value["editorial"])["resources"])[0])
        resource["kind"] = "document"
        self.write(value)
        self.error("media.type")

    def test_executable_extension_rejected(self) -> None:
        self.media()
        value = self.value()
        obj(items(obj(items(obj(value["editorial"])["resources"])[0])["variants"])[0])["path"] = (
            "_media/program.exe"
        )
        self.write(value)
        self.error("media.type")

    def test_missing_media_file(self) -> None:
        self.media()
        (self.folder / "_media/image.png").unlink()
        self.error("io.read")

    def test_orphan_media_file(self) -> None:
        (self.folder / "_media").mkdir()
        (self.folder / "_media/unknown.png").write_bytes(b"unregistered")
        self.error("path.unregistered")

    def test_media_symlink_and_directory_symlink_rejected(self) -> None:
        self.media()
        target = self.folder / "_media/image.png"
        target.unlink()
        target.symlink_to("/etc/passwd")
        self.error("path.symlink")
        target.unlink()
        target.parent.rmdir()
        target.parent.symlink_to("/tmp", target_is_directory=True)
        self.error("path.symlink")

    def test_fifo_media_rejected_without_blocking(self) -> None:
        import os

        self.media()
        target = self.folder / "_media/image.png"
        target.unlink()
        os.mkfifo(target)
        self.error("path.file")

    def test_media_escape_absolute_and_cross_entity_paths(self) -> None:
        self.media()
        original = self.value()
        for path in (
            "_media/../../outside.png",
            "/tmp/a.png",
            "other/_media/a.png",
            "_media/a/../image.png",
        ):
            value = copy.deepcopy(original)
            resource = obj(items(obj(value["editorial"])["resources"])[0])
            obj(items(resource["variants"])[0])["path"] = path
            self.write(value)
            self.assertFalse(self.report().valid, path)

    def test_media_rights_alt_and_caption_conditional_on_publication(self) -> None:
        self.media()
        value = self.value()
        resource = obj(items(obj(value["editorial"])["resources"])[0])
        del resource["creators"]
        del resource["license"]
        obj(resource["localizedContent"])["alt"] = {}
        self.write(value)
        self.assertTrue(self.report().valid)
        report = self.report("pt-BR")
        self.error("editorial.media_rights", report)
        self.error("editorial.media_alt", report)

    def test_audio_caption_required_in_selected_locale(self) -> None:
        self.media("audio")
        value = self.value()
        obj(obj(items(obj(value["editorial"])["resources"])[0])["localizedContent"]).pop("caption")
        self.write(value)
        self.error("editorial.media_caption", self.report("pt-BR"))

    def test_decorative_image_requires_empty_use_alt(self) -> None:
        self.media()
        value = self.value()
        resource = obj(items(obj(value["editorial"])["resources"])[0])
        resource["use"] = "decorative"
        obj(resource["localizedContent"]).pop("alt")
        self.write(value)
        self.error("editorial.media_alt", self.report("pt-BR"))
        self.document(self.text().replace("![Synthetic]", "![]"))
        self.assertTrue(self.report("pt-BR").valid, self.report("pt-BR").to_dict())

    def test_image_markup_cannot_embed_audio(self) -> None:
        self.media("audio")
        self.document(
            self.text().replace("[Synthetic](../_media/audio", "![Synthetic](../_media/audio")
        )
        self.error("editorial.media_usage")

    def test_unused_resource_does_not_require_selected_locale(self) -> None:
        self.media(locale="pt-BR")
        self.document(self.text("en-US").replace("![Synthetic](../_media/image.png)", ""), "en-US")
        self.assertTrue(self.report("en-US").valid, self.report("en-US").to_dict())

    def test_diagnostic_has_document_section_line_and_related_id(self) -> None:
        self.append("[Broken](source:missing)")
        result = next(d for d in self.report().diagnostics if d.code == "reference.source")
        self.assertEqual(result.file, "knowledge/example/_content/pt-BR.md")
        self.assertEqual(result.pointer, "/sections/description")
        self.assertIsInstance(result.line, int)
        self.assertEqual(result.related_id, "missing")

    def test_limits_fail_explicitly(self) -> None:
        self.media()
        with patch("vet_knowledge.editorial.MAX_MARKDOWN_BYTES", 3):
            self.error("limit.markdown")
        with patch("vet_knowledge.media.MAX_MEDIA_BYTES", 3):
            self.error("limit.media")

    def test_condition_can_publish_with_editorial_and_provenance(self) -> None:
        value = self.value()
        value["profile"] = "condition.monograph"
        value["data"] = {"definitionSourceId": "reference-a"}
        self.write(value)
        destination = self.root / "biomedical/conditions/editorial/example"
        destination.parent.mkdir(parents=True)
        self.folder.rename(destination)
        self.folder = destination
        self.assertTrue(self.report("pt-BR").valid, self.report("pt-BR").to_dict())
        self.document(
            self.text().replace("## [Sources](#references)", "## [Optional](#clinicalSigns)")
        )
        self.error("editorial.required_section", self.report("pt-BR"))

    def test_inventory_hash_stream_and_no_source_writes(self) -> None:
        self.media()
        # CLI uses production profiles; a standalone organization has no dependencies.
        value = self.value()
        value["profile"] = "catalog.organization"
        value["data"] = {}
        self.write(value)
        destination = self.root / "catalog/manufacturers/editorial/example"
        destination.parent.mkdir(parents=True)
        self.folder.rename(destination)
        before = {
            p.relative_to(self.root.parent): p.read_bytes()
            for source in (self.root, self.root.parent / "knowledge-taxonomies")
            for p in source.rglob("*")
            if p.is_file()
        }
        output = Path(self.temp.name) / "inventory.jsonl"
        # The fixture registry also exercises test.record; remove that rule for the production CLI.
        registry = self.registry()
        registry["profiles"] = [
            p for p in items(registry["profiles"]) if obj(p)["profile"] != "test.record"
        ]
        self.registry_write(registry)
        before[Path("knowledge-taxonomies/_standards/sections.json")] = (
            self.root.parent / "knowledge-taxonomies/_standards/sections.json"
        ).read_bytes()
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "vet_knowledge",
                "validate",
                "--root",
                str(self.root),
                "--media-inventory",
                str(output),
            ],
            capture_output=True,
            text=True,
            check=False,
            cwd=REPO,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        record = json.loads(output.read_text())
        content = (destination / "_media/image.png").read_bytes()
        self.assertEqual(record["sha256"], hashlib.sha256(content).hexdigest())
        self.assertEqual(record["bytes"], len(content))
        self.assertEqual(record["resourceId"], "image")
        after = {
            p.relative_to(self.root.parent): p.read_bytes()
            for source in (self.root, self.root.parent / "knowledge-taxonomies")
            for p in source.rglob("*")
            if p.is_file()
        }
        self.assertEqual(before, after)

    def test_renaming_media_preserves_resource_id(self) -> None:
        self.media()
        value = self.value()
        obj(items(obj(items(obj(value["editorial"])["resources"])[0])["variants"])[0])["path"] = (
            "_media/renamed.png"
        )
        self.write(value)
        (self.folder / "_media/image.png").rename(self.folder / "_media/renamed.png")
        for locale in LOCALES:
            self.document(self.text(locale).replace("image.png", "renamed.png"), locale)
        self.assertTrue(self.report("pt-BR").valid, self.report("pt-BR").to_dict())

    def test_markdown_symlink_rejected(self) -> None:
        path = self.folder / "_content/pt-BR.md"
        path.unlink()
        path.symlink_to("/etc/passwd")
        self.error("path.symlink")

    def test_heading_links_are_checked(self) -> None:
        self.document("# [Unsafe](javascript:alert(1))\n\n" + self.text())
        self.error("editorial.url")

    def test_wrong_mime_with_valid_other_format_fails(self) -> None:
        self.media()
        (self.folder / "_media/image.png").write_bytes(b"%PDF-1.7\nSynthetic")
        self.error("media.signature")

    def test_media_source_must_resolve(self) -> None:
        self.media()
        value = self.value()
        obj(items(obj(value["editorial"])["resources"])[0])["sourceIds"] = ["missing"]
        self.write(value)
        self.error("reference.source")

    def test_variant_for_each_locale_can_publish(self) -> None:
        self.media()
        value = self.value()
        resource = obj(items(obj(value["editorial"])["resources"])[0])
        variants: list[JSONValue] = []
        content = (self.folder / "_media/image.png").read_bytes()
        for language in LOCALES:
            path = "_media/image-" + language + ".png"
            (self.folder / path).write_bytes(content)
            variants.append({"path": path, "mimeType": "image/png", "locale": language})
            self.document(
                self.text(language).replace("image.png", "image-" + language + ".png"), language
            )
        resource["variants"] = variants
        self.write(value)
        (self.folder / "_media/image.png").unlink()
        for language in LOCALES:
            self.assertTrue(self.report(language).valid, self.report(language).to_dict())

    def test_validation_does_not_open_network_connections(self) -> None:
        self.append("[Source](https://example.org/source)")
        with patch("socket.socket", side_effect=AssertionError("Network prohibited")):
            self.assertTrue(self.report("pt-BR").valid)

    def test_inventory_is_not_published_on_validation_failure(self) -> None:
        output = Path(self.temp.name) / "inventory.jsonl"
        output.write_text("prior technical result")
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "vet_knowledge",
                "validate",
                "--root",
                str(self.root),
                "--media-inventory",
                str(output),
            ],
            capture_output=True,
            text=True,
            check=False,
            cwd=REPO,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(output.read_text(), "prior technical result")
        self.assertFalse(list(output.parent.glob(".media-inventory-*")))

    def test_inventory_cannot_write_in_source(self) -> None:
        output = self.root / "inventory.jsonl"
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "vet_knowledge",
                "validate",
                "--root",
                str(self.root),
                "--media-inventory",
                str(output),
            ],
            capture_output=True,
            text=True,
            check=False,
            cwd=REPO,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("output.source", result.stdout)
        self.assertFalse(output.exists())

    def test_media_hash_over_multiple_blocks_and_detects_change(self) -> None:
        from vet_knowledge.io import InputError, open_regular
        from vet_knowledge.media import CHUNK_BYTES, inspect_media

        self.media()
        path = self.folder / "_media/image.png"
        with path.open("ab") as output:
            output.write(b"x" * (CHUNK_BYTES * 2 + 17))
        result = inspect_media(self.root, "example/_media/image.png", "image", "image/png")
        with path.open("rb") as source:
            self.assertEqual(result["sha256"], hashlib.file_digest(source, "sha256").hexdigest())
        with self.assertRaises(InputError) as caught:
            with open_regular(self.root, "example/_media/image.png") as source:
                source.read(8)
                with path.open("ab") as output:
                    output.write(b"changed")
        self.assertEqual(caught.exception.diagnostic.code, "source.changed")

    def test_additional_declared_format_headers(self) -> None:
        from vet_knowledge.media import signature

        jpeg = b"\xff\xd8\xff\xe0" + bytes(20)
        webp = b"RIFF" + (16).to_bytes(4, "little") + b"WEBPVP8 " + bytes(8)
        mp3 = b"\xff\xfb\x90\x00" + bytes(20)
        for mime, header in (("image/jpeg", jpeg), ("image/webp", webp), ("audio/mpeg", mp3)):
            with self.subTest(mime=mime):
                self.assertTrue(signature(mime, header, len(header)))
                self.assertFalse(signature(mime, b"wrong", 5))

    def test_authoring_example_passes_production_contract_in_six_locales(self) -> None:
        root = REPO / "authoring/examples/editorial/knowledge"
        catalog = Catalog(SchemaStore())
        self.assertTrue(validate(root, catalog).valid)
        for language in LOCALES:
            report = validate(
                root, catalog, mode="publication", ids=("example-entity",), locale=language
            )
            self.assertTrue(report.valid, report.to_dict())

    def test_section_not_allowed_for_profile_is_rejected(self) -> None:
        self.append("## [Diagnosis](#diagnosis)\n\nText.")
        self.error("editorial.section_unknown")

    def test_registry_rule_references_must_resolve(self) -> None:
        registry = self.registry()
        obj(items(registry["profiles"])[-1])["requiredSections"] = ["missing"]
        self.registry_write(registry)
        self.error("editorial.registry_sections")

    def test_registry_duplicate_profile_is_rejected(self) -> None:
        registry = self.registry()
        entries = items(registry["profiles"])
        entries.append({**obj(entries[-1]), "requiredSections": []})
        self.registry_write(registry)
        self.error("editorial.registry_duplicate")

    def test_media_size_is_checked_while_streaming(self) -> None:
        import os

        from vet_knowledge.io import InputError
        from vet_knowledge.media import inspect_media

        self.media()
        actual_stat = os.fstat

        def undersized(descriptor: int) -> os.stat_result:
            values = list(actual_stat(descriptor))
            values[6] = 1
            return os.stat_result(values)

        with (
            patch("vet_knowledge.media.MAX_MEDIA_BYTES", 3),
            patch("vet_knowledge.media.os.fstat", side_effect=undersized),
        ):
            with self.assertRaises(InputError) as caught:
                inspect_media(self.root, "example/_media/image.png", "image", "image/png")
        self.assertEqual(caught.exception.diagnostic.code, "limit.media")

    def test_heading_divider_and_empty_code_do_not_fill_required_section(self) -> None:
        original = self.text()
        for content in (
            "### Only a subtitle",
            "---",
            "```text\n```",
            "### [Subtitle](https://example.org)",
        ):
            with self.subTest(content=content):
                self.document(original.replace("Synthetic content.", content))
                self.assertTrue(self.report().valid)
                self.error("editorial.section_empty", self.report("pt-BR"))
