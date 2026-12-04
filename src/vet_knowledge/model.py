from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Literal

from vet_knowledge.io import Diagnostic, JSONValue

type Locale = Literal["pt-BR", "pt-PT", "gn-PY", "en-US", "es-ES", "fr-FR"]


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
class ProductItemReference:
    pointer: str
    product_id: str
    kind: Literal["presentation", "component"]
    item_id: str


@dataclass(frozen=True)
class Facts:
    references: tuple[Reference, ...] = ()
    errors: tuple[tuple[str, str, str], ...] = ()
    selections: tuple[Selection, ...] = ()
    product_items: tuple[ProductItemReference, ...] = ()


type Inspector = Callable[[dict[str, JSONValue]], Facts]


@dataclass(frozen=True)
class Entity:
    id: str
    profile: str
    file: str
    locales: frozenset[str]
    references: tuple[Reference, ...]
    selections: tuple[Selection, ...] = ()
    product_items: tuple[ProductItemReference, ...] = ()


def bounded_diagnostics(values: tuple[Diagnostic, ...]) -> tuple[Diagnostic, ...]:
    result: list[Diagnostic] = []
    truncated = False
    for item in values:
        if item.code == "limit.diagnostics":
            truncated = True
            continue
        if len(result) >= 1000:
            truncated = True
            break
        file_valid = (
            len(item.file) <= 4096
            and bool(item.file)
            and (
                item.file == "."
                or not re.search(r"^/|\\|(?:^|/)\.{1,2}(?:/|$)|//|/$|[\x00-\x1f\x7f]", item.file)
            )
        )
        valid = (
            file_valid
            and len(item.pointer) <= 4096
            and re.fullmatch(r"(?:/(?:[^~/]|~[01])*)*", item.pointer) is not None
            and 0 < len(item.message) <= 1000
            and bool(item.message.strip())
            and len(item.code) <= 128
            and re.fullmatch(r"[a-z]+(?:[._][a-z]+)+", item.code) is not None
            and (
                item.related_id is None
                or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,199}", item.related_id) is not None
            )
            and (item.line is None or item.line >= 1)
            and (item.column is None or item.column >= 1 and item.line is not None)
        )
        if not valid:
            truncated = True
            item = Diagnostic(
                "limit.diagnostic",
                item.file if file_valid else ".",
                "",
                "Diagnóstico excede os limites de representação",
            )
        result.append(item)
    if truncated:
        result.append(Diagnostic("limit.diagnostics", ".", "", "Limite de diagnósticos excedido"))
    return tuple(result)


@dataclass(frozen=True)
class Report:
    mode: str
    entities: int
    selected: int
    diagnostics: tuple[Diagnostic, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "diagnostics", bounded_diagnostics(self.diagnostics))

    @property
    def valid(self) -> bool:
        return not self.diagnostics

    @property
    def truncated(self) -> bool:
        return bool(self.diagnostics) and self.diagnostics[-1].code == "limit.diagnostics"

    def to_dict(self) -> dict[str, JSONValue]:
        return {
            "mode": self.mode,
            "entities": self.entities,
            "selected": self.selected,
            "diagnostics": [item.to_dict() for item in self.diagnostics],
            "truncated": self.truncated,
        }
