"""Tests for T02: Apply member changes and produce audit/rejected_changes."""
import os
import sys
import tempfile

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club.data import Member, Change, RejectedChange, AuditEntry
from club.members import apply_changes, normalize_name, levenshtein_distance


def test_normalize_name():
    """Test name normalization (R-11)."""
    # Basic lowercase
    assert normalize_name("Hans") == "hans"
    
    # German umlauts: u-umlaut -> ue
    assert normalize_name("Müller") == "mueller"
    assert normalize_name("Schmid") == "schmid"
    
    # u-umlaut and eszett
    assert normalize_name("Gr\u00dc\u00df") == "gruess"
    
    # \u00df -> ss
    assert normalize_name("Stra\u00dfe") == "strasse"
    
    # Accents removed
    assert normalize_name("Chlo\u00e9") == "chloe"
    
    # Non-alphanumeric replaced by space
    assert normalize_name("O'Brien") == "o brien"
    
    # Spaces collapsed
    assert normalize_name("  Hans  M\u00fcller  ") == "hans mueller"
    
    # Empty
    assert normalize_name("") == ""


def test_levenshtein_distance():
    """Test Levenshtein distance calculation."""
    assert levenshtein_distance("", "") == 0
    assert levenshtein_distance("abc", "") == 3
    assert levenshtein_distance("", "abc") == 3
    assert levenshtein_distance("abc", "abc") == 0
    assert levenshtein_distance("kitten", "sitting") == 3
    assert levenshtein_distance("Hans", "Hans") == 0


def test_apply_changes_basic():
    """Test basic change application."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        )
    ]
    changes = [
        Change(
            change_id="C001",
            date="2026-01-01",
            member_id="M0001",
            field="status",
            new_value="student"
        )
    ]
    today = "2026-12-31"
    
    updated_members, audit_entries, rejected = apply_changes(members, changes, today)
    
    assert len(updated_members) == 1
    assert updated_members[0].status == "student"
    assert len(audit_entries) == 1
    assert audit_entries[0].field == "status"
    assert audit_entries[0].old_value == "regular"
    assert audit_entries[0].new_value == "student"
    assert len(rejected) == 0


def test_apply_changes_unknown_member():
    """Test rejection for unknown member."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        )
    ]
    changes = [
        Change(
            change_id="C001",
            date="2026-01-01",
            member_id="M9999",
            field="status",
            new_value="student"
        )
    ]
    today = "2026-12-31"
    
    updated_members, audit_entries, rejected = apply_changes(members, changes, today)
    
    assert len(rejected) == 1
    assert rejected[0].change_id == "C001"
    assert rejected[0].reason == "unknown_member"
    assert len(audit_entries) == 0


def test_apply_changes_unknown_field():
    """Test rejection for unknown field."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        )
    ]
    changes = [
        Change(
            change_id="C001",
            date="2026-01-01",
            member_id="M0001",
            field="member_id",
            new_value="M0002"
        )
    ]
    today = "2026-12-31"
    
    updated_members, audit_entries, rejected = apply_changes(members, changes, today)
    
    assert len(rejected) == 1
    assert rejected[0].change_id == "C001"
    assert rejected[0].reason == "unknown_field"
    assert len(audit_entries) == 0


def test_apply_changes_empty_new_value():
    """Test that empty new_value clears the field."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        )
    ]
    changes = [
        Change(
            change_id="C001",
            date="2026-01-01",
            member_id="M0001",
            field="email",
            new_value=""
        )
    ]
    today = "2026-12-31"
    
    updated_members, audit_entries, rejected = apply_changes(members, changes, today)
    
    assert updated_members[0].email == ""
    assert len(audit_entries) == 1
    assert audit_entries[0].new_value == ""
    assert audit_entries[0].old_value == "hans@example.ch"


def test_apply_changes_future_change_ignored():
    """Test that changes with date > today are ignored."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        )
    ]
    changes = [
        Change(
            change_id="C001",
            date="2027-01-01",
            member_id="M0001",
            field="status",
            new_value="student"
        )
    ]
    today = "2026-12-31"
    
    updated_members, audit_entries, rejected = apply_changes(members, changes, today)
    
    assert updated_members[0].status == "regular"
    assert len(audit_entries) == 0
    assert len(rejected) == 0


def test_apply_changes_sort_order():
    """Test that changes are sorted by date then change_id."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        )
    ]
    # Changes in random order
    changes = [
        Change(change_id="C002", date="2026-01-02", member_id="M0001", field="email", new_value="new@example.ch"),
        Change(change_id="C001", date="2026-01-02", member_id="M0001", field="city", new_value="Z\u00fcrich"),
        Change(change_id="C003", date="2026-01-01", member_id="M0001", field="status", new_value="student"),
    ]
    today = "2026-12-31"
    
    updated_members, audit_entries, rejected = apply_changes(members, changes, today)
    
    # Should be sorted by date, then change_id
    assert len(audit_entries) == 3
    assert audit_entries[0].change_id == "C003"  # 2026-01-01
    assert audit_entries[1].change_id == "C001"  # 2026-01-02, C001
    assert audit_entries[2].change_id == "C002"  # 2026-01-02, C002
    
    # Final values: status=student, city=Zürich, email=new@example.ch
    assert updated_members[0].status == "student"
    assert updated_members[0].city == "Z\u00fcrich"
    assert updated_members[0].email == "new@example.ch"


def test_apply_changes_left_field():
    """Test that left field sets the leaving date."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        )
    ]
    changes = [
        Change(
            change_id="C001",
            date="2026-06-15",
            member_id="M0001",
            field="left",
            new_value="2026-06-15"
        )
    ]
    today = "2026-12-31"
    
    updated_members, audit_entries, rejected = apply_changes(members, changes, today)
    
    assert updated_members[0].left == "2026-06-15"
    assert len(audit_entries) == 1
    assert audit_entries[0].field == "left"
    assert audit_entries[0].old_value == ""
    assert audit_entries[0].new_value == "2026-06-15"


def test_apply_changes_multiple_on_same_member():
    """Test multiple changes on the same member."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        )
    ]
    changes = [
        Change(change_id="C001", date="2026-01-01", member_id="M0001", field="status", new_value="student"),
        Change(change_id="C002", date="2026-03-01", member_id="M0001", field="status", new_value="pensioner"),
        Change(change_id="C003", date="2026-05-01", member_id="M0001", field="email", new_value="new@example.ch"),
    ]
    today = "2026-12-31"
    
    updated_members, audit_entries, rejected = apply_changes(members, changes, today)
    
    # Final status should be pensioner (last status change)
    assert updated_members[0].status == "pensioner"
    assert updated_members[0].email == "new@example.ch"
    
    # 3 audit entries
    assert len(audit_entries) == 3
    # Status changes should show previous status
    assert audit_entries[0].field == "status"
    assert audit_entries[0].old_value == "regular"
    assert audit_entries[0].new_value == "student"
    assert audit_entries[1].field == "status"
    assert audit_entries[1].old_value == "student"
    assert audit_entries[1].new_value == "pensioner"


def test_apply_changes_no_changes():
    """Test with no changes."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        )
    ]
    changes = []
    today = "2026-12-31"
    
    updated_members, audit_entries, rejected = apply_changes(members, changes, today)
    
    assert len(updated_members) == 1
    assert len(audit_entries) == 0
    assert len(rejected) == 0


def test_apply_changes_rejected_then_applied():
    """Test that rejected changes don't affect audit."""
    members = [
        Member(
            member_id="M0001",
            first_name="Hans",
            last_name="M\u00fcller",
            birth_date="1980-01-01",
            street="Hauptstrasse 1",
            zip="4000",
            city="Basel",
            email="hans@example.ch",
            iban="CH123456",
            family_id="F001",
            status="regular",
            joined="2020-01-01",
            left=""
        )
    ]
    changes = [
        Change(change_id="C001", date="2026-01-01", member_id="M9999", field="status", new_value="student"),
        Change(change_id="C002", date="2026-01-02", member_id="M0001", field="status", new_value="student"),
        Change(change_id="C003", date="2026-01-03", member_id="M0001", field="invalid_field", new_value="x"),
    ]
    today = "2026-12-31"
    
    updated_members, audit_entries, rejected = apply_changes(members, changes, today)
    
    assert len(rejected) == 2
    assert rejected[0].reason == "unknown_member"
    assert rejected[1].reason == "unknown_field"
    assert len(audit_entries) == 1
    assert audit_entries[0].change_id == "C002"


if __name__ == '__main__':
    test_normalize_name()
    print("PASS: test_normalize_name")
    
    test_levenshtein_distance()
    print("PASS: test_levenshtein_distance")
    
    test_apply_changes_basic()
    print("PASS: test_apply_changes_basic")
    
    test_apply_changes_unknown_member()
    print("PASS: test_apply_changes_unknown_member")
    
    test_apply_changes_unknown_field()
    print("PASS: test_apply_changes_unknown_field")
    
    test_apply_changes_empty_new_value()
    print("PASS: test_apply_changes_empty_new_value")
    
    test_apply_changes_future_change_ignored()
    print("PASS: test_apply_changes_future_change_ignored")
    
    test_apply_changes_sort_order()
    print("PASS: test_apply_changes_sort_order")
    
    test_apply_changes_left_field()
    print("PASS: test_apply_changes_left_field")
    
    test_apply_changes_multiple_on_same_member()
    print("PASS: test_apply_changes_multiple_on_same_member")
    
    test_apply_changes_no_changes()
    print("PASS: test_apply_changes_no_changes")
    
    test_apply_changes_rejected_then_applied()
    print("PASS: test_apply_changes_rejected_then_applied")
    
    print("\nRESULT passed=11 failed=0")
