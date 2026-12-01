from collections import deque

class SchemaError(Exception): ...

class ValidationError(Exception):
    absolute_path: deque[str | int]
    validator: str | None
    message: str
