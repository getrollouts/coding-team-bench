"""Development tests for audit module (T03).

These tests are written by the developer and are not part of the official test suite.
The QA engineer writes tests in tests/test_t03.py.
"""
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from clubadmin.audit import write_audit


def test_basic_applied_changes():
    """Test basic applied changes."""
    applied = [
        {"date": "2026-02-01", "change_id": "C001", "member_id": "M0001", "field": "status", "old_value": "regular", "new_value": "pensioner"},
        {"date": "2026-03-01", "change_id": "C002", "member_id": "M0002", "field": "street", "old_value": "A", "new_value": "B"},
    ]
    deleted = []
    result = write_audit(applied, deleted, "2026-02-01")
    assert result.shape == (2, 6)
    assert list(result.columns) == ["date", "change_id", "member_id", "field", "old_value", "new_value"]


def test_with_deletions():
    """Test with deletion entries (R-91)."""
    applied = [
        {"date": "2026-02-01", "change_id": "C001", "member_id": "M0001", "field": "status", "old_value": "regular", "new_value": "pensioner"},
    ]
    deleted = [
        {"request_id": "R001", "member_id": "M0003", "date": "2026-04-01"},
    ]
    result = write_audit(applied, deleted, "2026-02-01")
    assert result.shape == (2, 6)
    # Check deletion row
    last_row = result.iloc[-1]
    assert last_row["change_id"] == "R001"
    assert last_row["field"] == "*"
    assert last_row["new_value"] == "deleted"
    assert last_row["old_value"] == ""


def test_empty_inputs():
    """Test with empty inputs."""
    result = write_audit([], [], "2026-02-01")
    assert result.shape == (0, 6)
    assert list(result.columns) == ["date", "change_id", "member_id", "field", "old_value", "new_value"]


def test_sorting_by_date_and_change_id():
    """Test sorting by date then change_id numerically (R-02)."""
    applied = [
        {"date": "2026-02-01", "change_id": "10", "member_id": "M0001", "field": "status", "old_value": "regular", "new_value": "pensioner"},
        {"date": "2026-02-01", "change_id": "2", "member_id": "M0002", "field": "street", "old_value": "A", "new_value": "B"},
        {"date": "2026-02-01", "change_id": "1", "member_id": "M0003", "field": "email", "old_value": "a@b.com", "new_value": "c@d.com"},
    ]
    deleted = []
    result = write_audit(applied, deleted, "2026-02-01")
    change_ids = list(result["change_id"])
    assert change_ids == ["1", "2", "10"], "Sorting mismatch: expected [1, 2, 10], got %s" % change_ids


def test_sorting_across_dates():
    """Test sorting across multiple dates."""
    applied = [
        {"date": "2026-03-01", "change_id": "1", "member_id": "M0001", "field": "status", "old_value": "regular", "new_value": "pensioner"},
        {"date": "2026-02-01", "change_id": "10", "member_id": "M0002", "field": "street", "old_value": "A", "new_value": "B"},
        {"date": "2026-02-01", "change_id": "2", "member_id": "M0003", "field": "email", "old_value": "a@b.com", "new_value": "c@d.com"},
    ]
    deleted = []
    result = write_audit(applied, deleted, "2026-02-01")
    dates = list(result["date"])
    assert dates == ["2026-02-01", "2026-02-01", "2026-03-01"]


def test_exact_member_id_comparison():
    """Test that member_id comparisons are exact (R-03)."""
    applied = [
        {"date": "2026-02-01", "change_id": "C001", "member_id": "M0001", "field": "status", "old_value": "regular", "new_value": "pensioner"},
        {"date": "2026-02-01", "change_id": "C002", "member_id": "M00010", "field": "status", "old_value": "regular", "new_value": "pensioner"},
    ]
    deleted = []
    result = write_audit(applied, deleted, "2026-02-01")
    member_ids = list(result["member_id"])
    assert "M0001" in member_ids
    assert "M00010" in member_ids


if __name__ == "__main__":
    test_basic_applied_changes()
    print("test_basic_applied_changes: PASS")
    test_with_deletions()
    print("test_with_deletions: PASS")
    test_empty_inputs()
    print("test_empty_inputs: PASS")
    test_sorting_by_date_and_change_id()
    print("test_sorting_by_date_and_change_id: PASS")
    test_sorting_across_dates()
    print("test_sorting_across_dates: PASS")
    test_exact_member_id_comparison()
    print("test_exact_member_id_comparison: PASS")
    print("All tests passed!")
