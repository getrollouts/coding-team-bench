"""Developer tests for T02: Member changes processing (R-10) and rejected changes (F-03)."""
import pandas as pd
from clubadmin.members import apply_changes


def test_apply_changes_basic():
    """Test basic change application."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "4000",
        "city": "Basel", "email": "alice@example.ch", "iban": "CH9300762011623852957",
        "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    changes = pd.DataFrame([{
        "change_id": "C001", "date": "2026-02-01", "member_id": "M0001",
        "field": "status", "new_value": "pensioner"
    }])
    updated, rejected = apply_changes(members, changes, "2026-03-01", {})
    assert updated.loc[0, "status"] == "pensioner"
    assert len(rejected) == 0


def test_apply_changes_left():
    """Test setting left date."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "4000",
        "city": "Basel", "email": "alice@example.ch", "iban": "CH9300762011623852957",
        "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    changes = pd.DataFrame([{
        "change_id": "C001", "date": "2026-02-01", "member_id": "M0001",
        "field": "left", "new_value": "2026-02-01"
    }])
    updated, rejected = apply_changes(members, changes, "2026-03-01", {})
    assert updated.loc[0, "left"] == "2026-02-01"
    assert len(rejected) == 0


def test_apply_changes_clear_field():
    """Test clearing a field with empty new_value."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "4000",
        "city": "Basel", "email": "alice@example.ch", "iban": "CH9300762011623852957",
        "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    changes = pd.DataFrame([{
        "change_id": "C001", "date": "2026-02-01", "member_id": "M0001",
        "field": "email", "new_value": ""
    }])
    updated, rejected = apply_changes(members, changes, "2026-03-01", {})
    assert updated.loc[0, "email"] == ""
    assert len(rejected) == 0


def test_reject_unknown_member():
    """Test rejecting changes for unknown member."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "4000",
        "city": "Basel", "email": "alice@example.ch", "iban": "CH9300762011623852957",
        "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    changes = pd.DataFrame([{
        "change_id": "C001", "date": "2026-02-01", "member_id": "M9999",
        "field": "status", "new_value": "pensioner"
    }])
    updated, rejected = apply_changes(members, changes, "2026-03-01", {})
    assert len(rejected) == 1
    assert rejected.iloc[0]["reason"] == "unknown_member"
    assert rejected.iloc[0]["member_id"] == "M9999"


def test_reject_unknown_field():
    """Test rejecting changes for unknown field."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "4000",
        "city": "Basel", "email": "alice@example.ch", "iban": "CH9300762011623852957",
        "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    changes = pd.DataFrame([{
        "change_id": "C001", "date": "2026-02-01", "member_id": "M0001",
        "field": "unknown_field", "new_value": "value"
    }])
    updated, rejected = apply_changes(members, changes, "2026-03-01", {})
    assert len(rejected) == 1
    assert rejected.iloc[0]["reason"] == "unknown_field"


def test_reject_invalid_member_id():
    """Test rejecting changes for invalid member_id format."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "4000",
        "city": "Basel", "email": "alice@example.ch", "iban": "CH9300762011623852957",
        "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    changes = pd.DataFrame([{
        "change_id": "C001", "date": "2026-02-01", "member_id": "INVALID",
        "field": "status", "new_value": "pensioner"
    }])
    updated, rejected = apply_changes(members, changes, "2026-03-01", {})
    assert len(rejected) == 1
    assert rejected.iloc[0]["reason"] == "unknown_member"


def test_future_change_ignored():
    """Test that changes with date > today are ignored."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "4000",
        "city": "Basel", "email": "alice@example.ch", "iban": "CH9300762011623852957",
        "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    changes = pd.DataFrame([{
        "change_id": "C001", "date": "2027-02-01", "member_id": "M0001",
        "field": "status", "new_value": "pensioner"
    }])
    updated, rejected = apply_changes(members, changes, "2026-03-01", {})
    assert updated.loc[0, "status"] == "regular"  # unchanged
    assert len(rejected) == 0  # future change is ignored, not rejected


def test_order_by_date_then_change_id():
    """Test that changes are processed in order of date, then change_id."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "4000",
        "city": "Basel", "email": "alice@example.ch", "iban": "CH9300762011623852957",
        "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    # Two changes on same date, different change_ids
    changes = pd.DataFrame([{
        "change_id": "C002", "date": "2026-02-01", "member_id": "M0001",
        "field": "street", "new_value": "Second"
    }, {
        "change_id": "C001", "date": "2026-02-01", "member_id": "M0001",
        "field": "street", "new_value": "First"
    }])
    updated, rejected = apply_changes(members, changes, "2026-03-01", {})
    # C001 processed first, then C002, so final value should be "Second"
    assert updated.loc[0, "street"] == "Second"


def test_rejected_changes_schema():
    """Test that rejected_changes.csv has correct schema (F-03)."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "4000",
        "city": "Basel", "email": "alice@example.ch", "iban": "CH9300762011623852957",
        "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    changes = pd.DataFrame([{
        "change_id": "C001", "date": "2026-02-01", "member_id": "M9999",
        "field": "status", "new_value": "pensioner"
    }])
    updated, rejected = apply_changes(members, changes, "2026-03-01", {})
    expected_columns = ["change_id", "member_id", "field", "reason"]
    assert list(rejected.columns) == expected_columns


def test_no_changes():
    """Test with empty changes DataFrame."""
    members = pd.DataFrame([{
        "member_id": "M0001", "first_name": "Alice", "last_name": "Schmid",
        "birth_date": "1990-05-15", "street": "Hauptstrasse 1", "zip": "4000",
        "city": "Basel", "email": "alice@example.ch", "iban": "CH9300762011623852957",
        "family_id": "F001", "status": "regular", "joined": "2020-01-01", "left": ""
    }])
    changes = pd.DataFrame(columns=["change_id", "date", "member_id", "field", "new_value"])
    updated, rejected = apply_changes(members, changes, "2026-03-01", {})
    assert len(updated) == 1
    assert len(rejected) == 0
