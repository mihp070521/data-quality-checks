from dataclasses import dataclass
from typing import Any, Callable
import re


@dataclass
class CheckResult:
    check_name: str
    passed: bool
    column: str | None
    failed_count: int
    total_count: int
    message: str


class Check:
    """Base check class."""
    name: str = "base"

    def run(self, data: list[dict[str, Any]], column: str | None = None) -> CheckResult:
        raise NotImplementedError


class NullCheck(Check):
    """Check for null/empty values in a column."""
    name = "null-check"

    def __init__(self, max_null_pct: float = 0.0):
        self.max_null_pct = max_null_pct

    def run(self, data: list[dict[str, Any]], column: str | None = None) -> CheckResult:
        if not column:
            return CheckResult(self.name, True, None, 0, len(data), "No column specified")

        total = len(data)
        null_count = sum(1 for row in data if not row.get(column))
        null_pct = null_count / total if total > 0 else 0
        passed = null_pct <= self.max_null_pct

        return CheckResult(
            check_name=self.name,
            passed=passed,
            column=column,
            failed_count=null_count,
            total_count=total,
            message=f"{null_pct:.1%} null in '{column}' (max: {self.max_null_pct:.1%})",
        )


class UniqueCheck(Check):
    """Check for duplicate values in a column."""
    name = "unique-check"

    def run(self, data: list[dict[str, Any]], column: str | None = None) -> CheckResult:
        if not column:
            return CheckResult(self.name, True, None, 0, len(data), "No column specified")

        values = [row.get(column) for row in data]
        duplicates = len(values) - len(set(values))
        passed = duplicates == 0

        return CheckResult(
            check_name=self.name,
            passed=passed,
            column=column,
            failed_count=duplicates,
            total_count=len(data),
            message=f"{duplicates} duplicates in '{column}'",
        )


class RangeCheck(Check):
    """Check values are within a specified range."""
    name = "range-check"

    def __init__(self, min_val: float | None = None, max_val: float | None = None):
        self.min_val = min_val
        self.max_val = max_val

    def run(self, data: list[dict[str, Any]], column: str | None = None) -> CheckResult:
        if not column:
            return CheckResult(self.name, True, None, 0, len(data), "No column specified")

        failed = 0
        for row in data:
            val = row.get(column)
            if val is None:
                continue
            try:
                num = float(val)
                if (self.min_val is not None and num < self.min_val) or \
                   (self.max_val is not None and num > self.max_val):
                    failed += 1
            except (ValueError, TypeError):
                failed += 1

        passed = failed == 0
        return CheckResult(
            check_name=self.name,
            passed=passed,
            column=column,
            failed_count=failed,
            total_count=len(data),
            message=f"{failed} out of range in '{column}' ({self.min_val}–{self.max_val})",
        )


class RegexCheck(Check):
    """Check values match a regex pattern."""
    name = "regex-check"

    def __init__(self, pattern: str):
        self.pattern = re.compile(pattern)

    def run(self, data: list[dict[str, Any]], column: str | None = None) -> CheckResult:
        if not column:
            return CheckResult(self.name, True, None, 0, len(data), "No column specified")

        failed = 0
        for row in data:
            val = str(row.get(column, ""))
            if val and not self.pattern.match(val):
                failed += 1

        passed = failed == 0
        return CheckResult(
            check_name=self.name,
            passed=passed,
            column=column,
            failed_count=failed,
            total_count=len(data),
            message=f"{failed} don't match pattern in '{column}'",
        )


class ForeignKeyCheck(Check):
    """Check referential integrity against a reference dataset."""
    name = "foreign-key-check"

    def __init__(self, reference: list[dict[str, Any]], ref_column: str):
        self.reference_set = {row.get(ref_column) for row in reference}
        self.ref_column = ref_column

    def run(self, data: list[dict[str, Any]], column: str | None = None) -> CheckResult:
        if not column:
            return CheckResult(self.name, True, None, 0, len(data), "No column specified")

        missing = sum(1 for row in data if row.get(column) not in self.reference_set)
        passed = missing == 0

        return CheckResult(
            check_name=self.name,
            passed=passed,
            column=column,
            failed_count=missing,
            total_count=len(data),
            message=f"{missing} orphaned references in '{column}' → '{self.ref_column}'",
        )
