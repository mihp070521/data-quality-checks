from typing import Any
from .checks import Check, CheckResult


class CheckRunner:
    """Run multiple data quality checks and collect results."""

    def __init__(self):
        self._checks: list[tuple[Check, str | None]] = []

    def add(self, check: Check, column: str | None = None) -> "CheckRunner":
        self._checks.append((check, column))
        return self

    def run(self, data: list[dict[str, Any]]) -> list[CheckResult]:
        results = []
        for check, column in self._checks:
            result = check.run(data, column)
            results.append(result)
        return results

    def run_and_report(self, data: list[dict[str, Any]]) -> dict[str, Any]:
        results = self.run(data)
        total = len(results)
        passed = sum(1 for r in results if r.passed)
        failed = total - passed

        return {
            "total_checks": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": passed / total if total > 0 else 0,
            "results": results,
        }
