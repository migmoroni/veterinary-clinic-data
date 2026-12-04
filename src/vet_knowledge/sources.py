from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from vet_knowledge.io import Diagnostic

SHARED = "knowledge-taxonomies"
EDITORIAL_ROOTS = ("knowledge", "knowledge-test")
REGISTRY = SHARED + "/_standards/sections.json"
TAXONOMY_PROFILES = frozenset(
    {
        "knowledge.vocabulary",
        "life.taxon",
        "life.breed-classification",
        "knowledge.mesh-concept",
        "substance.chebi-class",
        "catalog.regulatory-concept",
    }
)


@dataclass(frozen=True)
class Sources:
    editorial: Path

    @property
    def base(self) -> Path:
        return self.editorial.parent

    @property
    def roots(self) -> tuple[Path, Path]:
        return self.base / SHARED, self.editorial

    @property
    def protected_roots(self) -> tuple[Path, ...]:
        return tuple(self.base / name for name in (SHARED, *EDITORIAL_ROOTS))


def domain_path(filename: str) -> PurePosixPath:
    """Caminho de domínio de um arquivo qualificado pela fonte."""
    return PurePosixPath(*PurePosixPath(filename).parts[1:])


def role_errors(filename: str, profile: str) -> list[Diagnostic]:
    parts = PurePosixPath(filename).parts
    shared = parts[0] == SHARED
    taxonomy = profile in TAXONOMY_PROFILES
    if shared != taxonomy or (not shared and "taxonomies" in parts[1:-1]):
        return [
            Diagnostic(
                "source.role",
                filename,
                "/profile",
                "Classificações pertencem à fonte compartilhada; objetos ao editorial selecionado",
            )
        ]
    return []
