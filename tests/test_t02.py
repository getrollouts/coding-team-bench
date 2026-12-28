"""Tests for ticket T02: Member changes processing (R-10) and rejected changes (F-03).

Tests for rules R-01, R-02, R-03, R-10 from CLIENT_SPEC.md.
Each test uses small hand-made inputs derived only from the specification.
"""
import pandas as pd
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_r10_basic_status_change():
    """R-10: A status change for a known member with date <= today is applied."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "status",
        "new_value": "pensioner",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    # Check that status was changed
    assert updated.loc[0, "status"] == "pensioner", f"Expected 'pensioner', got '{updated.loc[0, 'status']}'"
    # Check no rejections
    assert len(rejected) == 0, f"Expected no rejections, got {len(rejected)}"


def test_r10_basic_field_change():
    """R-10: A field change (non-status) for a known member is applied."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "street",
        "new_value": "Neue Strasse 5",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert updated.loc[0, "street"] == "Neue Strasse 5", f"Expected 'Neue Strasse 5', got '{updated.loc[0, 'street']}'"
    assert len(rejected) == 0


def test_r10_empty_new_value_clears_field():
    """R-10: An empty new_value clears the field."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "email",
        "new_value": "",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert updated.loc[0, "email"] == "", f"Expected empty email, got '{updated.loc[0, 'email']}'"
    assert len(rejected) == 0


def test_r10_left_field():
    """R-10: field=left sets the leaving date."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-06-01",
        "member_id": "M0001",
        "field": "left",
        "new_value": "2026-06-01",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert updated.loc[0, "left"] == "2026-06-01", f"Expected '2026-06-01', got '{updated.loc[0, 'left']}'"
    assert len(rejected) == 0


def test_r10_unknown_member():
    """R-10: A change for an unknown member is rejected with reason 'unknown_member'."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M9999",
        "field": "status",
        "new_value": "regular",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert len(rejected) == 1, f"Expected 1 rejection, got {len(rejected)}"
    assert rejected.loc[0, "change_id"] == "C001"
    assert rejected.loc[0, "member_id"] == "M9999"
    assert rejected.loc[0, "field"] == "status"
    assert rejected.loc[0, "reason"] == "unknown_member"


def test_r10_unknown_field():
    """R-10: A change of an unknown field is rejected with reason 'unknown_field'."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "nonexistent_field",
        "new_value": "some_value",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert len(rejected) == 1
    assert rejected.loc[0, "change_id"] == "C001"
    assert rejected.loc[0, "reason"] == "unknown_field"


def test_r10_change_member_id_rejected():
    """R-10: A change of field 'member_id' is rejected with reason 'unknown_field'."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "member_id",
        "new_value": "M9999",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert len(rejected) == 1
    assert rejected.loc[0, "reason"] == "unknown_field"


def test_r10_future_change_ignored():
    """R-10: A change with date > today is ignored (not applied, not rejected)."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2027-02-01",
        "member_id": "M0001",
        "field": "status",
        "new_value": "pensioner",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    # Status should not be changed
    assert updated.loc[0, "status"] == "regular", f"Expected 'regular', got '{updated.loc[0, 'status']}'"
    # No rejections (future changes are simply ignored)
    assert len(rejected) == 0


def test_r10_order_by_date_then_change_id():
    """R-10: Changes are applied in order of date, then change_id."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    # Two changes on the same date for the same field
    changes = pd.DataFrame([{
        "change_id": "C002",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "status",
        "new_value": "student",
    }, {
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "status",
        "new_value": "pensioner",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    # C001 is applied first (change_id "C001" < "C002"), then C002
    # So the final status should be "student"
    assert updated.loc[0, "status"] == "student", f"Expected 'student', got '{updated.loc[0, 'status']}'"


def test_r10_multiple_changes_same_field():
    """R-10: For non-status fields, only the value after all changes counts."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-01-01",
        "member_id": "M0001",
        "field": "street",
        "new_value": "First Street",
    }, {
        "change_id": "C002",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "street",
        "new_value": "Second Street",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    # The final value should be "Second Street"
    assert updated.loc[0, "street"] == "Second Street", f"Expected 'Second Street', got '{updated.loc[0, 'street']}'"
    assert len(rejected) == 0


def test_r10_status_change_timeline():
    """R-10: field=status changes the status from date on. For the output, only the final status matters."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-01-01",
        "member_id": "M0001",
        "field": "status",
        "new_value": "student",
    }, {
        "change_id": "C002",
        "date": "2026-06-01",
        "member_id": "M0001",
        "field": "status",
        "new_value": "regular",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    # Final status should be "regular" (last change)
    assert updated.loc[0, "status"] == "regular", f"Expected 'regular', got '{updated.loc[0, 'status']}'"


def test_r10_empty_changes():
    """R-10: Empty changes DataFrame should return unchanged members."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame(columns=["change_id", "date", "member_id", "field", "new_value"])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert len(updated) == 1
    assert updated.loc[0, "status"] == "regular"
    assert len(rejected) == 0


def test_r10_multiple_members():
    """R-10: Changes can affect different members."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([
        {
            "member_id": "M0001",
            "first_name": "Alice",
            "last_name": "Schmid",
            "birth_date": "1990-05-15",
            "street": "Hauptstrasse 1",
            "zip": "4000",
            "city": "Basel",
            "email": "alice@example.ch",
            "iban": "CH9300762011623852957",
            "family_id": "F001",
            "status": "regular",
            "joined": "2020-01-01",
            "left": "",
        },
        {
            "member_id": "M0002",
            "first_name": "Bob",
            "last_name": "Meyer",
            "birth_date": "1985-08-20",
            "street": "Bahnhofstrasse 2",
            "zip": "4000",
            "city": "Basel",
            "email": "bob@example.ch",
            "iban": "CH9300762011623852958",
            "family_id": "F001",
            "status": "student",
            "joined": "2023-09-01",
            "left": "",
        },
    ])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "status",
        "new_value": "pensioner",
    }, {
        "change_id": "C002",
        "date": "2026-03-01",
        "member_id": "M0002",
        "field": "status",
        "new_value": "regular",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert updated.loc[0, "status"] == "pensioner"
    assert updated.loc[1, "status"] == "regular"
    assert len(rejected) == 0


def test_r10_mixed_valid_and_invalid():
    """R-10: Mix of valid and invalid changes."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([
        {
            "change_id": "C001",
            "date": "2026-02-01",
            "member_id": "M0001",
            "field": "status",
            "new_value": "pensioner",
        },
        {
            "change_id": "C002",
            "date": "2026-02-01",
            "member_id": "M9999",
            "field": "status",
            "new_value": "regular",
        },
        {
            "change_id": "C003",
            "date": "2026-02-01",
            "member_id": "M0001",
            "field": "invalid_field",
            "new_value": "value",
        },
    ])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert updated.loc[0, "status"] == "pensioner"
    assert len(rejected) == 2
    rejected_change_ids = sorted(rejected["change_id"].tolist())
    assert rejected_change_ids == ["C002", "C003"]


def test_r10_today_boundary():
    """R-10: A change with date == today is applied (date <= today)."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-12-15",
        "member_id": "M0001",
        "field": "status",
        "new_value": "pensioner",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert updated.loc[0, "status"] == "pensioner"
    assert len(rejected) == 0


def test_r10_rejected_change_id_order():
    """R-02: rejected_changes.csv sorted by change_id. Test that rejections preserve processing order."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    # Changes in order: C003, C001, C002 (all for unknown members)
    changes = pd.DataFrame([
        {
            "change_id": "C003",
            "date": "2026-02-01",
            "member_id": "M9999",
            "field": "status",
            "new_value": "regular",
        },
        {
            "change_id": "C001",
            "date": "2026-02-01",
            "member_id": "M9998",
            "field": "status",
            "new_value": "regular",
        },
        {
            "change_id": "C002",
            "date": "2026-02-01",
            "member_id": "M9997",
            "field": "status",
            "new_value": "regular",
        },
    ])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    # Rejections should be in processing order (date then change_id)
    # All on same date, so order is C001, C002, C003
    assert len(rejected) == 3
    rejected_ids = rejected["change_id"].tolist()
    assert rejected_ids == ["C001", "C002", "C003"], f"Expected ['C001', 'C002', 'C003'], got {rejected_ids}"


def test_r03_exact_member_id():
    """R-03: Member id comparisons are exact (M followed by 4 digits)."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    # These should all be rejected as unknown members (exact match required)
    changes = pd.DataFrame([
        {
            "change_id": "C001",
            "date": "2026-02-01",
            "member_id": "M1",
            "field": "status",
            "new_value": "regular",
        },
        {
            "change_id": "C002",
            "date": "2026-02-01",
            "member_id": "M00001",  # 5 digits
            "field": "status",
            "new_value": "regular",
        },
        {
            "change_id": "C003",
            "date": "2026-02-01",
            "member_id": "m0001",  # lowercase
            "field": "status",
            "new_value": "regular",
        },
    ])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    # None should match - all rejected as unknown_member
    assert len(rejected) == 3
    assert updated.loc[0, "status"] == "regular"


def test_r10_clear_field_with_empty_value():
    """R-10: An empty new_value clears the field."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M0001",
        "field": "zip",
        "new_value": "",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    assert updated.loc[0, "zip"] == "", f"Expected empty zip, got '{updated.loc[0, 'zip']}'"


def test_r10_rejected_columns():
    """R-02: rejected_changes has columns: change_id, member_id, field, reason."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame([{
        "change_id": "C001",
        "date": "2026-02-01",
        "member_id": "M9999",
        "field": "status",
        "new_value": "regular",
    }])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    updated, rejected = apply_changes(members, changes, "2026-12-15", config)
    
    expected_columns = {"change_id", "member_id", "field", "reason"}
    actual_columns = set(rejected.columns.tolist())
    assert actual_columns == expected_columns, f"Expected columns {expected_columns}, got {actual_columns}"


def test_r10_return_type():
    """R-10: apply_changes returns a tuple of (DataFrame, DataFrame)."""
    from clubadmin.members import apply_changes
    
    members = pd.DataFrame([{
        "member_id": "M0001",
        "first_name": "Alice",
        "last_name": "Schmid",
        "birth_date": "1990-05-15",
        "street": "Hauptstrasse 1",
        "zip": "4000",
        "city": "Basel",
        "email": "alice@example.ch",
        "iban": "CH9300762011623852957",
        "family_id": "F001",
        "status": "regular",
        "joined": "2020-01-01",
        "left": "",
    }])
    
    changes = pd.DataFrame(columns=["change_id", "date", "member_id", "field", "new_value"])
    
    config = {"year": 2026, "today": "2026-12-15"}
    
    result = apply_changes(members, changes, "2026-12-15", config)
    
    assert isinstance(result, tuple), f"Expected tuple, got {type(result)}"
    assert len(result) == 2, f"Expected 2 elements, got {len(result)}"
    updated, rejected = result
    assert isinstance(updated, pd.DataFrame), f"Expected DataFrame, got {type(updated)}"
    assert isinstance(rejected, pd.DataFrame), f"Expected DataFrame, got {type(rejected)}"
