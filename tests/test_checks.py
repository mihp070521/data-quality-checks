import pytest
from dqc import NullCheck, UniqueCheck, RangeCheck, RegexCheck, CheckRunner


@pytest.fixture
def sample_data():
    return [
        {"id": 1, "name": "Alice", "age": 30, "email": "alice@test.com"},
        {"id": 2, "name": "Bob", "age": 25, "email": "bob@test.com"},
        {"id": 3, "name": None, "age": 35, "email": "invalid"},
        {"id": 4, "name": "Charlie", "age": None, "email": "charlie@test.com"},
    ]


def test_null_check(sample_data):
    check = NullCheck()
    result = check.run(sample_data, "name")
    assert not result.passed
    assert result.failed_count == 1


def test_unique_check(sample_data):
    check = UniqueCheck()
    result = check.run(sample_data, "id")
    assert result.passed

    # Add duplicate
    data = sample_data + [{"id": 1, "name": "Dup", "age": 20, "email": "dup@test.com"}]
    result = check.run(data, "id")
    assert not result.passed


def test_range_check(sample_data):
    check = RangeCheck(min_val=20, max_val=32)
    result = check.run(sample_data, "age")
    assert not result.passed  # age 35 is out of range
    assert result.failed_count == 1


def test_regex_check(sample_data):
    check = RegexCheck(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    result = check.run(sample_data, "email")
    assert not result.passed  # "invalid" doesn't match
    assert result.failed_count == 1


def test_check_runner(sample_data):
    runner = CheckRunner()
    runner.add(NullCheck(), "name")
    runner.add(UniqueCheck(), "id")
    runner.add(RangeCheck(min_val=0, max_val=150), "age")

    results = runner.run(sample_data)
    assert len(results) == 3

    report = runner.run_and_report(sample_data)
    assert report["total_checks"] == 3
    assert report["passed"] == 2  # null check fails
    assert report["failed"] == 1
