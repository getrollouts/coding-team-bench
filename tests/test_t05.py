"""Tests for ticket T05: Audit log (R-13) and produce audit.csv (F-04).

Every rule R-13 is tested with small hand-made inputs and expected results
derived only from CLIENT_SPEC.md.
"""

from clubadmin.audit import generate_audit


def test_t05_r13_single_applied_change():
    """R-13: A single applied change produces one audit line."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "1",
            "member_id": "M0001",
            "field": "street",
            "old_value": "Hauptstrasse 1",
            "new_value": "Neue Strasse 10"
        }
    ]
    deletions = []
    result = generate_audit(applied_changes, deletions)

    assert len(result) == 1
    row = result[0]
    assert row["date"] == "2026-02-01"
    assert row["change_id"] == "1"
    assert row["member_id"] == "M0001"
    assert row["field"] == "street"
    assert row["old_value"] == "Hauptstrasse 1"
    assert row["new_value"] == "Neue Strasse 10"


def test_t05_r13_multiple_applied_changes_ordered():
    """R-13: Multiple applied changes are in the order they were applied."""
    applied_changes = [
        {
            "date": "2026-03-01",
            "change_id": "2",
            "member_id": "M0002",
            "field": "status",
            "old_value": "regular",
            "new_value": "student"
        },
        {
            "date": "2026-02-01",
            "change_id": "1",
            "member_id": "M0001",
            "field": "street",
            "old_value": "Hauptstrasse 1",
            "new_value": "Neue Strasse 10"
        },
        {
            "date": "2026-04-01",
            "change_id": "3",
            "member_id": "M0003",
            "field": "city",
            "old_value": "Zürich",
            "new_value": "Bern"
        }
    ]
    deletions = []
    result = generate_audit(applied_changes, deletions)

    # Changes should be in the order they were applied (as given in applied_changes)
    assert len(result) == 3
    assert result[0]["change_id"] == "2"
    assert result[1]["change_id"] == "1"
    assert result[2]["change_id"] == "3"


def test_t05_r13_empty_changes_no_deletions():
    """R-13: Empty applied changes and empty deletions produce empty output."""
    applied_changes = []
    deletions = []
    result = generate_audit(applied_changes, deletions)
    assert result == []


def test_t05_r13_single_deletion():
    """R-13: A deletion produces an audit line with date=request date,
    change_id=request_id, field='*', old_value='', new_value='deleted'."""
    applied_changes = []
    deletions = [
        {
            "date": "2026-05-01",
            "request_id": "REQ001",
            "member_id": "M0001"
        }
    ]
    result = generate_audit(applied_changes, deletions)

    assert len(result) == 1
    row = result[0]
    assert row["date"] == "2026-05-01"
    assert row["change_id"] == "REQ001"
    assert row["member_id"] == "M0001"
    assert row["field"] == "*"
    assert row["old_value"] == ""
    assert row["new_value"] == "deleted"


def test_t05_r13_multiple_deletions():
    """R-13: Multiple deletions each produce an audit line."""
    applied_changes = []
    deletions = [
        {
            "date": "2026-05-01",
            "request_id": "REQ001",
            "member_id": "M0001"
        },
        {
            "date": "2026-05-02",
            "request_id": "REQ002",
            "member_id": "M0002"
        }
    ]
    result = generate_audit(applied_changes, deletions)

    assert len(result) == 2
    assert result[0]["change_id"] == "REQ001"
    assert result[0]["member_id"] == "M0001"
    assert result[0]["field"] == "*"
    assert result[0]["new_value"] == "deleted"
    assert result[1]["change_id"] == "REQ002"
    assert result[1]["member_id"] == "M0002"
    assert result[1]["field"] == "*"
    assert result[1]["new_value"] == "deleted"


def test_t05_r13_applied_changes_before_deletions():
    """R-13: Applied changes come first, followed by deletions."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "1",
            "member_id": "M0001",
            "field": "street",
            "old_value": "Hauptstrasse 1",
            "new_value": "Neue Strasse 10"
        }
    ]
    deletions = [
        {
            "date": "2026-05-01",
            "request_id": "REQ001",
            "member_id": "M0002"
        }
    ]
    result = generate_audit(applied_changes, deletions)

    assert len(result) == 2
    # First row should be the applied change
    assert result[0]["change_id"] == "1"
    assert result[0]["field"] == "street"
    # Second row should be the deletion
    assert result[1]["change_id"] == "REQ001"
    assert result[1]["field"] == "*"
    assert result[1]["new_value"] == "deleted"


def test_t05_r13_status_change():
    """R-13: A status change is recorded with old and new status."""
    applied_changes = [
        {
            "date": "2026-03-28",
            "change_id": "12",
            "member_id": "M0438",
            "field": "status",
            "old_value": "regular",
            "new_value": "pensioner"
        }
    ]
    deletions = []
    result = generate_audit(applied_changes, deletions)

    assert len(result) == 1
    row = result[0]
    assert row["field"] == "status"
    assert row["old_value"] == "regular"
    assert row["new_value"] == "pensioner"


def test_t05_r13_clearing_field():
    """R-13: Clearing a field (empty new_value) is recorded."""
    applied_changes = [
        {
            "date": "2026-02-08",
            "change_id": "11",
            "member_id": "M0917",
            "field": "email",
            "old_value": "chloe.boesch69@example.ch",
            "new_value": ""
        }
    ]
    deletions = []
    result = generate_audit(applied_changes, deletions)

    assert len(result) == 1
    row = result[0]
    assert row["field"] == "email"
    assert row["new_value"] == ""


def test_t05_r13_left_field_change():
    """R-13: A 'left' field change is recorded like any other field."""
    applied_changes = [
        {
            "date": "2026-07-01",
            "change_id": "8",
            "member_id": "M9141",
            "field": "left",
            "old_value": "",
            "new_value": "2026-07-01"
        }
    ]
    deletions = []
    result = generate_audit(applied_changes, deletions)

    assert len(result) == 1
    row = result[0]
    assert row["field"] == "left"
    assert row["new_value"] == "2026-07-01"


def test_t05_r13_mixed_applied_and_deletions():
    """R-13: Mixed applied changes and deletions: all applied first, then all deletions."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "1",
            "member_id": "M0001",
            "field": "street",
            "old_value": "Hauptstrasse 1",
            "new_value": "Neue Strasse 10"
        },
        {
            "date": "2026-03-01",
            "change_id": "2",
            "member_id": "M0002",
            "field": "status",
            "old_value": "regular",
            "new_value": "student"
        }
    ]
    deletions = [
        {
            "date": "2026-05-01",
            "request_id": "REQ001",
            "member_id": "M0003"
        },
        {
            "date": "2026-06-01",
            "request_id": "REQ002",
            "member_id": "M0004"
        }
    ]
    result = generate_audit(applied_changes, deletions)

    assert len(result) == 4
    # Applied changes come first (in order)
    assert result[0]["change_id"] == "1"
    assert result[0]["field"] == "street"
    assert result[1]["change_id"] == "2"
    assert result[1]["field"] == "status"
    # Deletions come after (in order)
    assert result[2]["change_id"] == "REQ001"
    assert result[2]["field"] == "*"
    assert result[2]["new_value"] == "deleted"
    assert result[3]["change_id"] == "REQ002"
    assert result[3]["field"] == "*"
    assert result[3]["new_value"] == "deleted"


def test_t05_r13_all_columns_present():
    """R-13: Each audit row has all required columns: date, change_id, member_id, field, old_value, new_value."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "1",
            "member_id": "M0001",
            "field": "street",
            "old_value": "Hauptstrasse 1",
            "new_value": "Neue Strasse 10"
        }
    ]
    deletions = []
    result = generate_audit(applied_changes, deletions)

    row = result[0]
    required_keys = {"date", "change_id", "member_id", "field", "old_value", "new_value"}
    assert set(row.keys()) == required_keys


def test_t05_r13_deletion_all_columns():
    """R-13: Deletion audit row has all required columns."""
    applied_changes = []
    deletions = [
        {
            "date": "2026-05-01",
            "request_id": "REQ001",
            "member_id": "M0001"
        }
    ]
    result = generate_audit(applied_changes, deletions)

    row = result[0]
    required_keys = {"date", "change_id", "member_id", "field", "old_value", "new_value"}
    assert set(row.keys()) == required_keys


def test_t05_r13_change_id_as_string():
    """R-13: change_id is preserved as given (string)."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "42",
            "member_id": "M0001",
            "field": "city",
            "old_value": "Zürich",
            "new_value": "Bern"
        }
    ]
    deletions = []
    result = generate_audit(applied_changes, deletions)

    assert result[0]["change_id"] == "42"


def test_t05_r13_numeric_change_id():
    """R-13: Numeric change_ids are preserved."""
    applied_changes = [
        {
            "date": "2026-02-01",
            "change_id": "1",
            "member_id": "M0001",
            "field": "street",
            "old_value": "Hauptstrasse 1",
            "new_value": "Neue Strasse 10"
        }
    ]
    deletions = []
    result = generate_audit(applied_changes, deletions)

    assert result[0]["change_id"] == "1"


def test_t05_r13_request_id_as_change_id_for_deletion():
    """R-13: For deletions, change_id = request_id."""
    applied_changes = []
    deletions = [
        {
            "date": "2026-05-01",
            "request_id": "DEL-2026-001",
            "member_id": "M0001"
        }
    ]
    result = generate_audit(applied_changes, deletions)

    assert result[0]["change_id"] == "DEL-2026-001"
