"""Tests for ticket T02: Member changes application.

Tests for rules R-10 (applying member changes) and R-11 (normalised names).
Derived only from CLIENT_SPEC.md section 3.
"""
import os
import tempfile
import csv

from src.data_types import Member, MemberChange, RejectedChange, AuditLine
from src.members import normalize_name, apply_changes, write_members_current, write_rejected_changes


# --- Test data for R-11: normalised names ---


def test_normalize_name_basic():
    """Test basic normalization: lowercase, no special chars."""
    result = normalize_name("Alice")
    assert result == "alice"


def test_normalize_name_umlauts():
    """Test ä→ae, ö→oe, ü→ue (R-11)."""
    assert normalize_name("Müller") == "mueller"
    assert normalize_name("Schön") == "schoen"
    assert normalize_name("Häuser") == "haeuser"


def test_normalize_name_esszett():
    """Test ß→ss (R-11)."""
    assert normalize_name("Straße") == "strasse"


def test_normalize_name_accents():
    """Test accents removed: é→e (R-11)."""
    assert normalize_name("Café") == "cafe"


def test_normalize_name_special_chars():
    """Test non a-z replaced by space, spaces collapsed (R-11)."""
    result = normalize_name("O'Brien")
    assert result == "o brien"


def test_normalize_name_leading_trailing_space():
    """Test no leading or trailing space (R-11)."""
    result = normalize_name("  Alice  ")
    assert result == "alice"
    result2 = normalize_name("  A  B  ")
    assert result2 == "a b"


def test_normalize_name_collapse_spaces():
    """Test spaces collapsed (R-11)."""
    result = normalize_name("Alice   Bob")
    assert result == "alice bob"


def test_normalize_name_empty():
    """Test empty string."""
    result = normalize_name("")
    assert result == ""


def test_normalize_name_mixed():
    """Test combined normalization: umlauts, accents, special chars."""
    result = normalize_name("Müller-Straße")
    assert result == "mueller strasse"


def test_normalize_name_already_normal():
    """Test that already normal names stay normal."""
    result = normalize_name("alice")
    assert result == "alice"


# --- Test data for R-10: applying member changes ---

# Helper to create a Member
def make_member(member_id="M0001", first_name="Alice", last_name="Smith",
                birth_date="1980-01-01", street="Street 1", zip="1000",
                city="City", email="alice@example.ch", iban="CH123",
                family_id="F001", status="regular", joined="2020-01-01", left=""):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street=street, zip=zip, city=city,
        email=email, iban=iban, family_id=family_id, status=status,
        joined=joined, left=left
    )


# Helper to create a MemberChange
def make_change(change_id="1", date="2026-01-01", member_id="M0001",
                field="status", new_value="student"):
    return MemberChange(
        change_id=change_id, date=date, member_id=member_id,
        field=field, new_value=new_value
    )


def test_apply_changes_no_changes():
    """Test that no changes leaves members unchanged."""
    members = [make_member(member_id="M0001")]
    changes = []
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert len(updated_members) == 1
    assert updated_members[0].member_id == "M0001"
    assert len(rejected) == 0
    assert len(audit_lines) == 0


def test_apply_changes_unknown_member():
    """Test that a change for an unknown member is rejected (R-10)."""
    members = [make_member(member_id="M0001")]
    changes = [make_change(change_id="1", member_id="M9999", field="status", new_value="student")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert len(updated_members) == 1
    assert len(rejected) == 1
    assert rejected[0].change_id == "1"
    assert rejected[0].reason == "unknown_member"
    assert len(audit_lines) == 0


def test_apply_changes_unknown_field():
    """Test that a change of an unknown field is rejected (R-10)."""
    members = [make_member(member_id="M0001")]
    changes = [make_change(change_id="1", member_id="M0001", field="unknown_field", new_value="x")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert len(rejected) == 1
    assert rejected[0].change_id == "1"
    assert rejected[0].reason == "unknown_field"


def test_apply_changes_change_member_id_field():
    """Test that changing member_id is rejected as unknown_field (R-10)."""
    members = [make_member(member_id="M0001")]
    changes = [make_change(change_id="1", member_id="M0001", field="member_id", new_value="M0002")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_field"


def test_apply_changes_status_change():
    """Test that a status change is applied (R-10)."""
    members = [make_member(member_id="M0001", status="regular")]
    changes = [make_change(change_id="1", member_id="M0001", field="status", new_value="student")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert updated_members[0].status == "student"
    assert len(rejected) == 0
    assert len(audit_lines) == 1
    assert audit_lines[0].field == "status"
    assert audit_lines[0].new_value == "student"


def test_apply_changes_street_change():
    """Test that a street change is applied (R-10)."""
    members = [make_member(member_id="M0001", street="Old Street")]
    changes = [make_change(change_id="1", member_id="M0001", field="street", new_value="New Street")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert updated_members[0].street == "New Street"
    assert len(rejected) == 0


def test_apply_changes_left_field():
    """Test that field=left sets the leaving date (R-10)."""
    members = [make_member(member_id="M0001", left="")]
    changes = [make_change(change_id="1", member_id="M0001", field="left", new_value="2026-06-30")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert updated_members[0].left == "2026-06-30"
    assert len(rejected) == 0


def test_apply_changes_empty_new_value_clears_field():
    """Test that empty new_value clears the field (R-10)."""
    members = [make_member(member_id="M0001", email="alice@example.ch")]
    changes = [make_change(change_id="1", member_id="M0001", field="email", new_value="")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert updated_members[0].email == ""
    assert len(rejected) == 0


def test_apply_changes_future_change_ignored():
    """Test that changes with date > today are ignored (R-10)."""
    members = [make_member(member_id="M0001", status="regular")]
    changes = [make_change(change_id="1", date="2027-01-01", member_id="M0001", field="status", new_value="student")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert updated_members[0].status == "regular"  # unchanged
    assert len(rejected) == 0  # future changes are not rejected
    assert len(audit_lines) == 0  # future changes produce no audit line


def test_apply_changes_order_by_date_then_change_id():
    """Test that changes are applied in order of date, then change_id (R-10)."""
    members = [make_member(member_id="M0001", street="Street A")]
    changes = [
        make_change(change_id="2", date="2026-01-01", member_id="M0001", field="street", new_value="Street B"),
        make_change(change_id="1", date="2026-01-01", member_id="M0001", field="street", new_value="Street C"),
    ]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    # Change 1 (date=2026-01-01, change_id=1) applied first, then change 2
    # Final value should be from change 2
    assert updated_members[0].street == "Street B"


def test_apply_changes_multiple_changes_same_member():
    """Test multiple changes to the same member."""
    members = [make_member(member_id="M0001", status="regular", street="Old")]
    changes = [
        make_change(change_id="1", member_id="M0001", field="status", new_value="student"),
        make_change(change_id="2", member_id="M0001", field="street", new_value="New"),
    ]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert updated_members[0].status == "student"
    assert updated_members[0].street == "New"
    assert len(rejected) == 0
    assert len(audit_lines) == 2


def test_apply_changes_audit_line_order():
    """Test that audit lines are in the order changes were applied."""
    members = [make_member(member_id="M0001")]
    changes = [
        make_change(change_id="2", date="2026-03-01", member_id="M0001", field="street", new_value="B"),
        make_change(change_id="1", date="2026-01-01", member_id="M0001", field="city", new_value="Y"),
    ]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    # Applied in order: date 2026-01-01 first (change 1), then date 2026-03-01 (change 2)
    assert audit_lines[0].change_id == "1"
    assert audit_lines[1].change_id == "2"


def test_apply_changes_rejected_changes_in_order():
    """Test that rejected changes appear in the order they are processed."""
    members = [make_member(member_id="M0001")]
    changes = [
        make_change(change_id="2", member_id="M9999", field="status", new_value="x"),
        make_change(change_id="1", member_id="M9999", field="status", new_value="x"),
    ]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    # Both rejected in processing order: change 2 first (date=2026-01-01), then change 1
    assert rejected[0].change_id == "2"
    assert rejected[1].change_id == "1"


def test_apply_changes_valid_fields():
    """Test all valid fields from members.csv except member_id."""
    valid_fields = ["first_name", "last_name", "birth_date", "street", "zip",
                    "city", "email", "iban", "family_id", "status", "joined", "left"]
    for field in valid_fields:
        members = [make_member(member_id="M0001")]
        changes = [make_change(change_id="1", member_id="M0001", field=field, new_value="test")]
        today = "2026-12-15"
        updated_members, rejected, audit_lines = apply_changes(members, changes, today)
        assert len(rejected) == 0, f"Field {field} should be valid"


def test_apply_changes_multiple_members():
    """Test changes to multiple members."""
    members = [
        make_member(member_id="M0001", status="regular"),
        make_member(member_id="M0002", status="student"),
    ]
    changes = [
        make_change(change_id="1", member_id="M0001", field="status", new_value="student"),
        make_change(change_id="2", member_id="M0002", field="status", new_value="regular"),
    ]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert updated_members[0].status == "student"
    assert updated_members[1].status == "regular"
    assert len(rejected) == 0


def test_apply_changes_date_equals_today():
    """Test that a change with date == today is applied (R-10: date <= today)."""
    members = [make_member(member_id="M0001", status="regular")]
    changes = [make_change(change_id="1", date="2026-12-15", member_id="M0001", field="status", new_value="student")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert updated_members[0].status == "student"
    assert len(rejected) == 0


def test_apply_changes_status_audit_has_old_and_new():
    """Test that audit line for status change has old and new values."""
    members = [make_member(member_id="M0001", status="regular")]
    changes = [make_change(change_id="1", member_id="M0001", field="status", new_value="student")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert audit_lines[0].old_value == "regular"
    assert audit_lines[0].new_value == "student"


def test_apply_changes_rejected_change_has_fields():
    """Test that rejected change record has all fields."""
    members = [make_member(member_id="M0001")]
    changes = [make_change(change_id="42", member_id="M9999", field="status", new_value="x")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert rejected[0].change_id == "42"
    assert rejected[0].member_id == "M9999"
    assert rejected[0].field == "status"
    assert rejected[0].reason == "unknown_member"


def test_apply_changes_future_change_not_in_audit():
    """Test that future changes do not appear in audit lines."""
    members = [make_member(member_id="M0001")]
    changes = [
        make_change(change_id="1", date="2026-12-15", member_id="M0001", field="status", new_value="student"),
        make_change(change_id="2", date="2027-01-01", member_id="M0001", field="status", new_value="regular"),
    ]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert len(audit_lines) == 1
    assert audit_lines[0].change_id == "1"


def test_apply_changes_future_change_not_in_rejected():
    """Test that future changes are not rejected."""
    members = [make_member(member_id="M0001")]
    changes = [make_change(change_id="1", date="2027-01-01", member_id="M0001", field="status", new_value="student")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert len(rejected) == 0


def test_apply_changes_clear_city():
    """Test clearing a field with empty new_value."""
    members = [make_member(member_id="M0001", city="MyCity")]
    changes = [make_change(change_id="1", member_id="M0001", field="city", new_value="")]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert updated_members[0].city == ""


def test_apply_changes_write_members_current():
    """Test that write_members_current writes a valid CSV."""
    members = [make_member(member_id="M0001", status="student")]
    with tempfile.TemporaryDirectory() as tmpdir:
        write_members_current(members, tmpdir)
        output_path = os.path.join(tmpdir, "members_current.csv")
        assert os.path.exists(output_path)
        with open(output_path, "r") as f:
            reader = csv.reader(f)
            headers = next(reader)
            assert headers == ["member_id", "first_name", "last_name", "birth_date",
                               "street", "zip", "city", "email", "iban",
                               "family_id", "status", "joined", "left"]
            row = next(reader)
            assert row[0] == "M0001"
            assert row[10] == "student"  # status


def test_apply_changes_write_rejected_changes():
    """Test that write_rejected_changes writes a valid CSV."""
    rejected = [
        RejectedChange(change_id="1", member_id="M9999", field="status", reason="unknown_member"),
    ]
    with tempfile.TemporaryDirectory() as tmpdir:
        write_rejected_changes(rejected, tmpdir)
        output_path = os.path.join(tmpdir, "rejected_changes.csv")
        assert os.path.exists(output_path)
        with open(output_path, "r") as f:
            reader = csv.reader(f)
            headers = next(reader)
            assert headers == ["change_id", "member_id", "field", "reason"]
            row = next(reader)
            assert row[0] == "1"
            assert row[3] == "unknown_member"


def test_apply_changes_no_members_no_changes():
    """Test with no members and no changes."""
    members = []
    changes = []
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    assert len(updated_members) == 0
    assert len(rejected) == 0
    assert len(audit_lines) == 0


def test_apply_changes_change_id_sorting():
    """Test that changes with the same date are sorted by change_id (R-10)."""
    members = [make_member(member_id="M0001", status="regular", street="A")]
    # Same date, different change_ids
    changes = [
        make_change(change_id="2", date="2026-06-01", member_id="M0001", field="status", new_value="student"),
        make_change(change_id="1", date="2026-06-01", member_id="M0001", field="street", new_value="B"),
    ]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    # Audit lines should be in order: change 1 first, then change 2
    assert audit_lines[0].change_id == "1"
    assert audit_lines[1].change_id == "2"


def test_apply_changes_numeric_change_id_sorting():
    """Test that numeric change_ids are compared as numbers (R-03)."""
    members = [make_member(member_id="M0001", status="regular", street="A")]
    changes = [
        make_change(change_id="10", date="2026-01-01", member_id="M0001", field="status", new_value="student"),
        make_change(change_id="2", date="2026-01-01", member_id="M0001", field="street", new_value="B"),
    ]
    today = "2026-12-15"
    updated_members, rejected, audit_lines = apply_changes(members, changes, today)
    # change_id=2 comes before change_id=10 numerically
    assert audit_lines[0].change_id == "2"
    assert audit_lines[1].change_id == "10"
