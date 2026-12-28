"""Tests for ticket T03: Audit log (R-13, F-04).

Tests for rules R-02, R-03, R-13.
Derived from CLIENT_SPEC.md only.
"""
import pandas as pd
from clubadmin.audit import write_audit


def test_r13_applied_change_produces_audit_line():
    """R-13: Every applied change produces one audit line."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "C001",
            "member_id": "M0001",
            "field": "status",
            "old_value": "regular",
            "new_value": "pensioner",
        }
    ]
    deleted_members = []
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    assert len(result) == 1
    row = result.iloc[0]
    assert row["date"] == "2026-02-01"
    assert row["change_id"] == "C001"
    assert row["member_id"] == "M0001"
    assert row["field"] == "status"
    assert row["old_value"] == "regular"
    assert row["new_value"] == "pensioner"


def test_r13_multiple_applied_changes():
    """R-13: Multiple applied changes each produce one audit line."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "C001",
            "member_id": "M0001",
            "field": "status",
            "old_value": "regular",
            "new_value": "pensioner",
        },
        {
            "date": "2026-03-01",
            "change_id": "C002",
            "member_id": "M0002",
            "field": "street",
            "old_value": "Old Street 1",
            "new_value": "New Street 2",
        },
    ]
    deleted_members = []
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    assert len(result) == 2


def test_r13_deletion_produces_audit_line():
    """R-13 / F-04: Deletion produces one audit line with date=request date,
    change_id=request_id, field='*', old_value empty, new_value='deleted'."""
    applied_changes = []
    deleted_members = [
        {
            "request_id": "R001",
            "member_id": "M0003",
            "date": "2026-04-01",
        }
    ]
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    assert len(result) == 1
    row = result.iloc[0]
    assert row["date"] == "2026-04-01"
    assert row["change_id"] == "R001"
    assert row["member_id"] == "M0003"
    assert row["field"] == "*"
    assert row["old_value"] == ""
    assert row["new_value"] == "deleted"


def test_r13_applied_changes_followed_by_deletions():
    """F-04: Applied changes come first, then deletions."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "C001",
            "member_id": "M0001",
            "field": "status",
            "old_value": "regular",
            "new_value": "pensioner",
        }
    ]
    deleted_members = [
        {
            "request_id": "R001",
            "member_id": "M0002",
            "date": "2026-03-01",
        }
    ]
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    assert len(result) == 2
    # First row should be the applied change
    assert result.iloc[0]["change_id"] == "C001"
    # Second row should be the deletion
    assert result.iloc[1]["change_id"] == "R001"


def test_r02_sorting_by_date_then_change_id():
    """R-02: audit.csv sorted by date, then change_id."""
    applied_changes = [
        {
            "date": "2026-03-01",
            "change_id": "C003",
            "member_id": "M0003",
            "field": "city",
            "old_value": "Zurich",
            "new_value": "Basel",
        },
        {
            "date": "2026-02-01",
            "change_id": "C001",
            "member_id": "M0001",
            "field": "status",
            "old_value": "regular",
            "new_value": "student",
        },
        {
            "date": "2026-02-01",
            "change_id": "C002",
            "member_id": "M0002",
            "field": "email",
            "old_value": "old@example.ch",
            "new_value": "new@example.ch",
        },
    ]
    deleted_members = []
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    # Should be sorted by date first, then change_id
    # C001 and C002 have same date 2026-02-01, C001 < C002
    # C003 has date 2026-03-01, comes after
    assert result.iloc[0]["change_id"] == "C001"
    assert result.iloc[1]["change_id"] == "C002"
    assert result.iloc[2]["change_id"] == "C003"


def test_r03_numeric_change_id_sorting():
    """R-03: change_id that consists only of digits is compared as a number."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "11",
            "member_id": "M0011",
            "field": "city",
            "old_value": "Bern",
            "new_value": "Zurich",
        },
        {
            "date": "2026-02-01",
            "change_id": "2",
            "member_id": "M0002",
            "field": "city",
            "old_value": "Geneva",
            "new_value": "Basel",
        },
        {
            "date": "2026-02-01",
            "change_id": "1",
            "member_id": "M0001",
            "field": "city",
            "old_value": "Lausanne",
            "new_value": "Bern",
        },
    ]
    deleted_members = []
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    # Numeric sorting: 1, 2, 11 (not 1, 11, 2 which would be lexicographic)
    assert result.iloc[0]["change_id"] == "1"
    assert result.iloc[1]["change_id"] == "2"
    assert result.iloc[2]["change_id"] == "11"


def test_r03_text_change_id_sorting():
    """R-03: change_id that is not only digits is compared as text."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "C010",
            "member_id": "M0010",
            "field": "city",
            "old_value": "Bern",
            "new_value": "Zurich",
        },
        {
            "date": "2026-02-01",
            "change_id": "C002",
            "member_id": "M0002",
            "field": "city",
            "old_value": "Geneva",
            "new_value": "Basel",
        },
        {
            "date": "2026-02-01",
            "change_id": "C001",
            "member_id": "M0001",
            "field": "city",
            "old_value": "Lausanne",
            "new_value": "Bern",
        },
    ]
    deleted_members = []
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    # Text sorting: C001, C002, C010
    assert result.iloc[0]["change_id"] == "C001"
    assert result.iloc[1]["change_id"] == "C002"
    assert result.iloc[2]["change_id"] == "C010"


def test_r02_multiple_deletions_sorted():
    """R-02: Deletions should be sorted by date, then change_id (request_id)."""
    applied_changes = []
    deleted_members = [
        {
            "request_id": "R002",
            "member_id": "M0002",
            "date": "2026-04-01",
        },
        {
            "request_id": "R001",
            "member_id": "M0001",
            "date": "2026-03-01",
        },
    ]
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    # R001 has date 2026-03-01, R002 has date 2026-04-01
    # Sorted by date first
    assert result.iloc[0]["request_id"] if "request_id" in result.columns else result.iloc[0]["change_id"] == "R001"
    assert result.iloc[1]["request_id"] if "request_id" in result.columns else result.iloc[1]["change_id"] == "R002"


def test_r13_empty_input():
    """R-13: Empty input produces empty audit."""
    applied_changes = []
    deleted_members = []
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    assert len(result) == 0


def test_r13_empty_new_value():
    """R-13: A change with empty new_value (clearing a field) produces audit line."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "C001",
            "member_id": "M0001",
            "field": "email",
            "old_value": "old@example.ch",
            "new_value": "",
        }
    ]
    deleted_members = []
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    assert len(result) == 1
    row = result.iloc[0]
    assert row["new_value"] == ""


def test_r13_audit_columns():
    """F-04: audit.csv has columns: date, change_id, member_id, field, old_value, new_value."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "C001",
            "member_id": "M0001",
            "field": "status",
            "old_value": "regular",
            "new_value": "pensioner",
        }
    ]
    deleted_members = []
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    expected_columns = ["date", "change_id", "member_id", "field", "old_value", "new_value"]
    assert list(result.columns) == expected_columns


def test_r13_multiple_deletions():
    """R-13: Multiple deletions each produce one audit line."""
    applied_changes = []
    deleted_members = [
        {
            "request_id": "R001",
            "member_id": "M0001",
            "date": "2026-03-01",
        },
        {
            "request_id": "R002",
            "member_id": "M0002",
            "date": "2026-04-01",
        },
        {
            "request_id": "R003",
            "member_id": "M0003",
            "date": "2026-04-01",
        },
    ]
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    assert len(result) == 3
    # All should be deletion lines
    for i, row in result.iterrows():
        assert row["field"] == "*"
        assert row["new_value"] == "deleted"
        assert row["old_value"] == ""


def test_r13_combined_applied_and_deletions():
    """R-13: Both applied changes and deletions produce correct audit lines."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "C001",
            "member_id": "M0001",
            "field": "status",
            "old_value": "regular",
            "new_value": "student",
        },
    ]
    deleted_members = [
        {
            "request_id": "R001",
            "member_id": "M0002",
            "date": "2026-03-01",
        },
    ]
    today = "2026-12-31"

    result = write_audit(applied_changes, deleted_members, today)

    assert len(result) == 2
    # First: applied change
    assert result.iloc[0]["change_id"] == "C001"
    assert result.iloc[0]["field"] == "status"
    # Second: deletion
    assert result.iloc[1]["change_id"] == "R001"
    assert result.iloc[1]["field"] == "*"
    assert result.iloc[1]["new_value"] == "deleted"
