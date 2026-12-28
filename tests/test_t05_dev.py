"""Development tests for T05: Audit log (F-04)."""

from clubadmin.audit import generate_audit


def test_audit_applied_changes_only():
    """Test that applied changes are correctly output."""
    applied = [
        {"date": "2026-02-05", "change_id": "6", "member_id": "M4587",
         "field": "iban", "old_value": "CH0865749336302439342",
         "new_value": "CH6941055994467897811"},
        {"date": "2026-02-08", "change_id": "11", "member_id": "M0917",
         "field": "email", "old_value": "chloe.boesch69@example.ch",
         "new_value": ""},
    ]
    deletions = []
    result = generate_audit(applied, deletions)
    assert len(result) == 2
    assert result[0] == {
        "date": "2026-02-05", "change_id": "6", "member_id": "M4587",
        "field": "iban", "old_value": "CH0865749336302439342",
        "new_value": "CH6941055994467897811"
    }
    assert result[1] == {
        "date": "2026-02-08", "change_id": "11", "member_id": "M0917",
        "field": "email", "old_value": "chloe.boesch69@example.ch",
        "new_value": ""
    }


def test_audit_with_deletions():
    """Test that deletions are appended after applied changes."""
    applied = [
        {"date": "2026-02-05", "change_id": "6", "member_id": "M4587",
         "field": "iban", "old_value": "CH0865749336302439342",
         "new_value": "CH6941055994467897811"},
    ]
    deletions = [
        {"date": "2026-07-01", "request_id": "DEL001", "member_id": "M9141"},
    ]
    result = generate_audit(applied, deletions)
    assert len(result) == 2
    # First row is the applied change
    assert result[0]["change_id"] == "6"
    # Second row is the deletion with correct format
    assert result[1] == {
        "date": "2026-07-01", "change_id": "DEL001", "member_id": "M9141",
        "field": "*", "old_value": "", "new_value": "deleted"
    }


def test_audit_empty():
    """Test with empty inputs."""
    result = generate_audit([], [])
    assert result == []


def test_audit_multiple_deletions():
    """Test with multiple deletions."""
    applied = []
    deletions = [
        {"date": "2026-07-01", "request_id": "DEL001", "member_id": "M9141"},
        {"date": "2026-07-02", "request_id": "DEL002", "member_id": "M9142"},
    ]
    result = generate_audit(applied, deletions)
    assert len(result) == 2
    assert result[0]["member_id"] == "M9141"
    assert result[1]["member_id"] == "M9142"
    # All deletions should have field='*', old_value='', new_value='deleted'
    for row in result:
        assert row["field"] == "*"
        assert row["old_value"] == ""
        assert row["new_value"] == "deleted"


def test_audit_order_preserved():
    """Test that the order of applied changes is preserved."""
    applied = [
        {"date": "2026-01-01", "change_id": "1", "member_id": "M0001",
         "field": "street", "old_value": "A", "new_value": "B"},
        {"date": "2026-01-02", "change_id": "2", "member_id": "M0002",
         "field": "city", "old_value": "X", "new_value": "Y"},
        {"date": "2026-01-03", "change_id": "3", "member_id": "M0003",
         "field": "email", "old_value": "", "new_value": "test@example.com"},
    ]
    deletions = []
    result = generate_audit(applied, deletions)
    assert len(result) == 3
    assert result[0]["change_id"] == "1"
    assert result[1]["change_id"] == "2"
    assert result[2]["change_id"] == "3"


def test_audit_mixed():
    """Test with both applied changes and deletions."""
    applied = [
        {"date": "2026-02-05", "change_id": "6", "member_id": "M4587",
         "field": "iban", "old_value": "OLD", "new_value": "NEW"},
        {"date": "2026-03-10", "change_id": "12", "member_id": "M0438",
         "field": "status", "old_value": "regular", "new_value": "pensioner"},
    ]
    deletions = [
        {"date": "2026-07-01", "request_id": "DEL001", "member_id": "M9141"},
        {"date": "2026-08-15", "request_id": "DEL002", "member_id": "M9142"},
    ]
    result = generate_audit(applied, deletions)
    assert len(result) == 4
    # First two are applied changes
    assert result[0]["change_id"] == "6"
    assert result[1]["change_id"] == "12"
    # Last two are deletions
    assert result[2]["change_id"] == "DEL001"
    assert result[3]["change_id"] == "DEL002"
    assert result[2]["field"] == "*"
    assert result[3]["field"] == "*"
