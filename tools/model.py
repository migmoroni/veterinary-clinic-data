from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from tools.io import Diagnostic, JSONValue


@dataclass(frozen=True)
class Reference:
    pointer: str
    target_id: str
    profile: str


@dataclass(frozen=True)
class Selection:
    pointer: str
    vocabulary_id: str
    concept_ids: tuple[str, ...]


@dataclass(frozen=True)
class Facts:
    references: tuple[Reference, ...] = ()
    errors: tuple[tuple[str, str, str], ...] = ()
    selections: tuple[Selection, ...] = ()


type Inspector = Callable[[dict[str, JSONValue]], Facts]


@dataclass(frozen=True)
class Entity:
    id: str
    profile: str
    file: str
    locales: frozenset[str]
    references: tuple[Reference, ...]
    selections: tuple[Selection, ...] = ()


@dataclass(frozen=True)
class Report:
    mode: str
    entities: int
    selected: int
    diagnostics: tuple[Diagnostic, ...]

    @property
    def valid(self) -> bool:
        return not self.diagnostics

    def to_dict(self) -> dict[str, JSONValue]:
        return {
            "schemaVersion": 1,
            "mode": self.mode,
            "valid": self.valid,
            "entities": self.entities,
            "selected": self.selected,
            "diagnostics": [item.to_dict() for item in self.diagnostics],
        }
