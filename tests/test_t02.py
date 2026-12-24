"""Tests for T02: Member changes and current members (F-01, F-03, F-04)."""
import csv
import os
import tempfile
import shutil

from clubadmin.data_types import Member, MemberChange, Config, AuditEntry, RejectedChange
from clubadmin.members import apply_member_changes, write_members_current, write_rejected_changes, write_audit


def create_config(today="2026-12-15", year=2026):
    return Config(
        year=year,
        today=today,
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=260,
        due_date="2026-03-31",
        collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH9300762011623852957", "creditor_id": "CH12ZZZ00000012345"},
        return_fee=5,
        reminder_fees={"1": 0, "2": 10, "3": 20},
    )


def create_member(member_id, first_name, last_name, status="regular"):
    return Member(
        member_id=member_id,
        first_name=first_name,
        last_name=last_name,
        birth_date="1990-01-01",
        street="Test St 1",
        zip="4000",
        city="Basel",
        email="test@example.ch",
        iban="",
        family_id="",
        status=status,
        joined="2020-01-01",
        left="",
    )


def test_apply_member_changes_basic():
    """Test basic member change application."""
    members = [create_member("M0001", "Alice", "Test")]
    changes = [
        MemberChange(change_id="1", date="2026-01-01", member_id="M0001", field="email", new_value="new@example.ch"),
    ]
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    assert len(members_current) == 1
    assert members_current[0].email == "new@example.ch"
    assert len(rejected) == 0
    assert len(audit) == 1
    assert audit[0].field == "email"
    assert audit[0].old_value == "test@example.ch"
    assert audit[0].new_value == "new@example.ch"


def test_apply_member_changes_unknown_member():
    """Test rejection of changes for unknown members."""
    members = [create_member("M0001", "Alice", "Test")]
    changes = [
        MemberChange(change_id="1", date="2026-01-01", member_id="M9999", field="email", new_value="new@example.ch"),
    ]
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_member"
    assert len(audit) == 0


def test_apply_member_changes_unknown_field():
    """Test rejection of changes for unknown fields."""
    members = [create_member("M0001", "Alice", "Test")]
    changes = [
        MemberChange(change_id="1", date="2026-01-01", member_id="M0001", field="nonexistent", new_value="value"),
    ]
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_field"
    assert len(audit) == 0


def test_apply_member_changes_future_date():
    """Test that changes with date > today are ignored."""
    members = [create_member("M0001", "Alice", "Test")]
    changes = [
        MemberChange(change_id="1", date="2027-01-01", member_id="M0001", field="email", new_value="future@example.ch"),
    ]
    config = create_config()  # today = 2026-12-15
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    assert members_current[0].email == "test@example.ch"  # unchanged
    assert len(rejected) == 0
    assert len(audit) == 0


def test_apply_member_changes_status():
    """Test status changes."""
    members = [create_member("M0001", "Alice", "Test", status="regular")]
    changes = [
        MemberChange(change_id="1", date="2026-06-01", member_id="M0001", field="status", new_value="pensioner"),
    ]
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    assert members_current[0].status == "pensioner"
    assert len(audit) == 1
    assert audit[0].field == "status"


def test_apply_member_changes_left():
    """Test left field changes."""
    members = [create_member("M0001", "Alice", "Test")]
    changes = [
        MemberChange(change_id="1", date="2026-06-01", member_id="M0001", field="left", new_value="2026-06-01"),
    ]
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    assert members_current[0].left == "2026-06-01"
    assert len(audit) == 1


def test_apply_member_changes_empty_value():
    """Test that empty new_value clears the field."""
    members = [create_member("M0001", "Alice", "Test")]
    changes = [
        MemberChange(change_id="1", date="2026-01-01", member_id="M0001", field="email", new_value=""),
    ]
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    assert members_current[0].email == ""
    assert len(audit) == 1
    assert audit[0].new_value == ""


def test_apply_member_changes_ordering():
    """Test that changes are applied in order of date, then change_id."""
    members = [create_member("M0001", "Alice", "Test")]
    changes = [
        MemberChange(change_id="2", date="2026-01-02", member_id="M0001", field="email", new_value="second@example.ch"),
        MemberChange(change_id="1", date="2026-01-01", member_id="M0001", field="email", new_value="first@example.ch"),
    ]
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    # Final value should be from change_id "2" (later date)
    assert members_current[0].email == "second@example.ch"
    assert len(audit) == 2
    # First audit entry should be from change_id "1"
    assert audit[0].change_id == "1"
    # Second audit entry should be from change_id "2"
    assert audit[1].change_id == "2"


def test_apply_member_changes_multiple_fields():
    """Test changes to multiple fields."""
    members = [create_member("M0001", "Alice", "Test")]
    changes = [
        MemberChange(change_id="1", date="2026-01-01", member_id="M0001", field="email", new_value="email@example.ch"),
        MemberChange(change_id="2", date="2026-01-02", member_id="M0001", field="street", new_value="New St 2"),
        MemberChange(change_id="3", date="2026-01-03", member_id="M0001", field="city", new_value="Zurich"),
    ]
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    assert members_current[0].email == "email@example.ch"
    assert members_current[0].street == "New St 2"
    assert members_current[0].city == "Zurich"
    assert len(audit) == 3


def test_write_members_current():
    """Test writing members_current.csv."""
    members = [create_member("M0001", "Alice", "Test")]
    with tempfile.TemporaryDirectory() as tmpdir:
        write_members_current(members, tmpdir)
        
        path = os.path.join(tmpdir, "members_current.csv")
        assert os.path.exists(path)
        
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 1
        assert rows[0]["member_id"] == "M0001"
        assert rows[0]["first_name"] == "Alice"


def test_write_rejected_changes():
    """Test writing rejected_changes.csv."""
    rejected = [
        RejectedChange(change_id="1", member_id="M9999", field="email", reason="unknown_member"),
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        write_rejected_changes(rejected, tmpdir)
        
        path = os.path.join(tmpdir, "rejected_changes.csv")
        assert os.path.exists(path)
        
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 1
        assert rows[0]["change_id"] == "1"
        assert rows[0]["reason"] == "unknown_member"


def test_write_audit():
    """Test writing audit.csv."""
    audit = [
        AuditEntry(date="2026-01-01", change_id="1", member_id="M0001", field="email", old_value="old@example.ch", new_value="new@example.ch"),
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        write_audit(audit, tmpdir)
        
        path = os.path.join(tmpdir, "audit.csv")
        assert os.path.exists(path)
        
        with open(path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
        
        assert len(rows) == 1
        assert rows[0]["change_id"] == "1"
        assert rows[0]["old_value"] == "old@example.ch"
        assert rows[0]["new_value"] == "new@example.ch"


def test_apply_member_changes_member_id_not_changed():
    """Test that member_id field is rejected (R-10)."""
    members = [create_member("M0001", "Alice", "Test")]
    changes = [
        MemberChange(change_id="1", date="2026-01-01", member_id="M0001", field="member_id", new_value="M0002"),
    ]
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_field"


def test_apply_member_changes_no_changes():
    """Test with no changes."""
    members = [create_member("M0001", "Alice", "Test")]
    changes = []
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    assert len(members_current) == 1
    assert members_current[0].first_name == "Alice"
    assert len(rejected) == 0
    assert len(audit) == 0


def test_apply_member_changes_preserves_all_fields():
    """Test that all fields are preserved when applying changes."""
    members = [Member(
        member_id="M0001", first_name="Alice", last_name="Test",
        birth_date="1990-05-15", street="Old St 1", zip="4000",
        city="Basel", email="old@example.ch", iban="CH1234",
        family_id="F001", status="regular", joined="2020-01-01", left="",
    )]
    changes = [
        MemberChange(change_id="1", date="2026-01-01", member_id="M0001", field="email", new_value="new@example.ch"),
    ]
    config = create_config()
    
    members_current, rejected, audit = apply_member_changes(members, changes, config)
    
    m = members_current[0]
    assert m.member_id == "M0001"
    assert m.first_name == "Alice"
    assert m.last_name == "Test"
    assert m.birth_date == "1990-05-15"
    assert m.street == "Old St 1"  # unchanged
    assert m.zip == "4000"  # unchanged
    assert m.city == "Basel"  # unchanged
    assert m.email == "new@example.ch"  # changed
    assert m.iban == "CH1234"  # unchanged
    assert m.family_id == "F001"  # unchanged
    assert m.status == "regular"  # unchanged
    assert m.joined == "2020-01-01"  # unchanged
    assert m.left == ""  # unchanged


def run_test():
    """Run all tests for T02."""
    test_apply_member_changes_basic()
    test_apply_member_changes_unknown_member()
    test_apply_member_changes_unknown_field()
    test_apply_member_changes_future_date()
    test_apply_member_changes_status()
    test_apply_member_changes_left()
    test_apply_member_changes_empty_value()
    test_apply_member_changes_ordering()
    test_apply_member_changes_multiple_fields()
    test_write_members_current()
    test_write_rejected_changes()
    test_write_audit()
    test_apply_member_changes_member_id_not_changed()
    test_apply_member_changes_no_changes()
    test_apply_member_changes_preserves_all_fields()
    print("All T02 tests passed.")


if __name__ == "__main__":
    run_test()
