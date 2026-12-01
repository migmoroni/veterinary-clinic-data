from collections.abc import Callable, Iterator, Mapping

from referencing import Registry

from .exceptions import ValidationError

class FormatChecker:
    def __init__(self, formats: list[str] | None = ...) -> None: ...
    def checks(
        self, format: str, raises: type[Exception] | tuple[type[Exception], ...] = ...
    ) -> Callable[[Callable[[object], bool]], Callable[[object], bool]]: ...

class Draft202012Validator:
    def __init__(
        self,
        schema: bool | Mapping[str, object],
        *,
        registry: Registry[bool | Mapping[str, object]],
        format_checker: FormatChecker | None = ...,
    ) -> None: ...
    @classmethod
    def check_schema(cls, schema: bool | Mapping[str, object]) -> None: ...
    def validate(self, instance: object) -> None: ...
    def iter_errors(self, instance: object) -> Iterator[ValidationError]: ...
