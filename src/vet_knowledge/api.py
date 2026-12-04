from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from vet_knowledge.identity import Identity, installed_identity
from vet_knowledge.io import Diagnostic, JSONValue
from vet_knowledge.model import Locale, Report
from vet_knowledge.schemas import Catalog, SchemaStore
from vet_knowledge.validation import validate as validate_catalog


class InvocationError(Exception):
    def __init__(self, diagnostic: Diagnostic) -> None:
        self.diagnostic = diagnostic
        super().__init__(diagnostic.message)


class IdentityMismatch(Exception):
    def __init__(self, identity: Identity) -> None:
        self.identity = identity
        self.diagnostic = Diagnostic(
            "identity.mismatch", ".", "", "Motor instalado difere da identidade esperada"
        )
        super().__init__(self.diagnostic.message)


@dataclass(frozen=True)
class AuthoringRequest:
    root: Path


@dataclass(frozen=True)
class PublicationRequest:
    root: Path
    ids: tuple[str, ...]
    locale: Locale


type ValidationRequest = AuthoringRequest | PublicationRequest


@dataclass(frozen=True)
class MediaFact:
    entity_id: str
    resource_id: str
    path: str
    mime_type: str
    bytes: int
    sha256: str
    locale: Locale | None

    def to_dict(self) -> dict[str, JSONValue]:
        return {
            "entityId": self.entity_id,
            "resourceId": self.resource_id,
            "path": self.path,
            "mimeType": self.mime_type,
            "bytes": self.bytes,
            "sha256": self.sha256,
            "locale": self.locale,
        }


type MediaSink = Callable[[MediaFact], None]


@dataclass(frozen=True)
class ValidationResult:
    identity: Identity
    report: Report

    def to_dict(self) -> dict[str, JSONValue]:
        return {
            "protocolVersion": 1,
            "status": "valid" if self.report.valid else "invalid",
            "identity": self.identity.to_dict(),
            "report": self.report.to_dict(),
        }


def validate(
    request: ValidationRequest,
    *,
    expected_identity: Identity | None = None,
    media_sink: MediaSink | None = None,
) -> ValidationResult:
    identity = installed_identity()
    if expected_identity is not None and expected_identity != identity:
        raise IdentityMismatch(identity)
    if not isinstance(request, (AuthoringRequest, PublicationRequest)) or not isinstance(
        request.root, Path
    ):
        raise InvocationError(Diagnostic("invocation.invalid", ".", "", "Pedido Python inválido"))
    mode = "authoring" if isinstance(request, AuthoringRequest) else "publication"
    payload: dict[str, JSONValue] = {
        "protocolVersion": 1,
        "action": "validate",
        "root": str(request.root.absolute()),
        "mode": mode,
        "expectedIdentity": identity.to_dict(),
    }
    if isinstance(request, PublicationRequest):
        payload.update(ids=list(request.ids), locale=request.locale)
    with SchemaStore() as store:
        errors = store.errors("contracts/validation/request.schema.json", payload, ".")
        if errors:
            raise InvocationError(errors[0])

        def emit(raw: dict[str, JSONValue]) -> None:
            assert media_sink is not None
            entity, resource, path = raw["entityId"], raw["resourceId"], raw["path"]
            mime, size, sha, locale = raw["mimeType"], raw["bytes"], raw["sha256"], raw["locale"]
            assert isinstance(entity, str) and isinstance(resource, str) and isinstance(path, str)
            assert isinstance(mime, str) and isinstance(size, int) and isinstance(sha, str)
            from vet_knowledge.schemas import LOCALES

            language = next((item for item in LOCALES if item == locale), None)
            media_sink(MediaFact(entity, resource, path, mime, size, sha, language))

        report = validate_catalog(
            request.root.absolute(),
            Catalog(store),
            mode=mode,
            ids=request.ids if isinstance(request, PublicationRequest) else (),
            locale=request.locale if isinstance(request, PublicationRequest) else None,
            media_sink=emit if media_sink is not None else None,
        )
        return ValidationResult(identity, report)
