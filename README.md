# data-quality-checks

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

Data quality validation library for Python. Check nulls, uniqueness, ranges, patterns, and referential integrity.

## Quick Start

```python
from dqc import NullCheck, UniqueCheck, RangeCheck, CheckRunner

data = [
    {"id": 1, "name": "Alice", "age": 30},
    {"id": 2, "name": None, "age": 25},
]

runner = CheckRunner()
runner.add(NullCheck(), "name")
runner.add(UniqueCheck(), "id")
runner.add(RangeCheck(min_val=0, max_val=150), "age")

report = runner.run_and_report(data)
print(f"Passed: {report['passed']}/{report['total_checks']}")
```

## Checks

| Check | Description |
|-------|-------------|
| `NullCheck(max_null_pct)` | Null/empty value detection |
| `UniqueCheck()` | Duplicate value detection |
| `RangeCheck(min, max)` | Value range validation |
| `RegexCheck(pattern)` | Pattern matching |
| `ForeignKeyCheck(ref_data, col)` | Referential integrity |

## License

[MIT](LICENSE)
