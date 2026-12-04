from __future__ import annotations

from collections.abc import Mapping

from vet_knowledge.io import JSONValue


def interval_errors(
    value: Mapping[str, JSONValue], pointer: str
) -> tuple[tuple[str, str, str], ...]:
    lower, upper = value.get("min"), value.get("max")
    if isinstance(lower, (int, float)) and isinstance(upper, (int, float)) and lower > upper:
        return (("value.interval", pointer, "min deve ser menor ou igual a max"),)
    return ()
