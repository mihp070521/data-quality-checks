from typing import Any, Callable
from .checks import Check, CheckResult


class CustomCheck(Check):
    """Check based on a custom function."""
    def __init__(self, name: str, fn: Callable[[list[dict[str, Any]], str | None], CheckResult]):
        self.name = name
        self._fn = fn

    def run(self, data: list[dict[str, Any]], column: str | None = None) -> CheckResult:
        return self._fn(data, column)


def check(name: str):
    """Decorator to create a custom check from a function."""
    def decorator(fn: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            return CustomCheck(name, fn)
        return wrapper
    return decorator
