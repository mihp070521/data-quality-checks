from .checks import CheckResult


class QualityReport:
    """Generate formatted data quality reports."""

    def text(self, results: list[CheckResult]) -> str:
        lines = ["=== Data Quality Report ===\n"]

        total = len(results)
        passed = sum(1 for r in results if r.passed)
        lines.append(f"Checks: {total} | Passed: {passed} | Failed: {total - passed}\n")

        for result in results:
            icon = "✅" if result.passed else "❌"
            lines.append(f"  {icon} [{result.check_name}] {result.message}")

        return "\n".join(lines)

    def markdown(self, results: list[CheckResult]) -> str:
        lines = ["# Data Quality Report\n"]
        lines.append("| Status | Check | Column | Details |")
        lines.append("|--------|-------|--------|---------|")

        for r in results:
            status = "✅" if r.passed else "❌"
            lines.append(f"| {status} | {r.check_name} | {r.column or '-'} | {r.message} |")

        return "\n".join(lines)
