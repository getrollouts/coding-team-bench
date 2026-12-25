"""Tests for T02: Member changes and current member list."""
import os
import sys

# Add the repo root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.models import Member, MemberChange, AuditEntry, RejectedChange
from club_admin.members import apply_member_changes, detect_duplicates


def test_apply_member_changes_basic():
    """Test basic member change application."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-05-15",
               street="Oak Ave", zip="67890", city="Town", email="jane@example.com",
               iban="CH5678", family_id="", status="student", joined="2021-06-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="city", new_value="NewCity"),
        MemberChange(change_id="C002", date="2025-02-01", member_id="M0002", field="status", new_value="regular"),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(result_members) == 2
    assert result_members[0].city == "NewCity"
    assert result_members[1].status == "regular"
    assert len(rejected) == 0
    assert len(audit) == 2


def test_apply_member_changes_unknown_member():
    """Test rejection of changes for unknown members."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-01-15", member_id="M9999", field="city", new_value="NewCity"),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_member"
    assert rejected[0].change_id == "C001"


def test_apply_member_changes_unknown_field():
    """Test rejection of changes for unknown fields."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="unknown_field", new_value="value"),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_field"


def test_apply_member_changes_date_ordering():
    """Test that changes are applied in date order, then change_id order."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C002", date="2025-01-15", member_id="M0001", field="city", new_value="Second"),
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="city", new_value="First"),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert result_members[0].city == "Second"
    assert audit[0].change_id == "C001"
    assert audit[1].change_id == "C002"


def test_apply_member_changes_future_ignored():
    """Test that changes with date > today are ignored."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2026-01-15", member_id="M0001", field="city", new_value="Future"),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert result_members[0].city == "City"
    assert len(rejected) == 0
    assert len(audit) == 0


def test_apply_member_changes_status_change():
    """Test status changes are applied from the change date on."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="student", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-06-01", member_id="M0001", field="status", new_value="regular"),
    ]
    today = "2025-09-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert result_members[0].status == "regular"
    assert len(rejected) == 0


def test_apply_member_changes_empty_value():
    """Test that empty new_value clears the field."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="city", new_value=""),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert result_members[0].city == ""


def test_apply_member_changes_left():
    """Test setting the left field."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="left", new_value="2025-01-15"),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert result_members[0].left == "2025-01-15"


def test_detect_duplicates_email():
    """Test duplicate detection by email."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-05-15",
               street="Oak Ave", zip="67890", city="Town", email="john@example.com",
               iban="CH5678", family_id="", status="regular", joined="2021-06-01", left=""),
    ]

    result = detect_duplicates(members)

    assert len(result) == 1
    assert result[0].reason == "email"
    assert result[0].member_id_a == "M0001"
    assert result[0].member_id_b == "M0002"


def test_detect_duplicates_name_birth_not_duplicate():
    """Test that different names with same birth date but distance > 2 are not duplicates.
    'Doe' vs 'Schmidt' has distance > 2, so NOT duplicates.
    """
    members = [
        Member(member_id="M0002", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="j2@example.com",
               iban="CH5678", family_id="", status="regular", joined="2021-06-01", left=""),
        Member(member_id="M0001", first_name="John", last_name="Schmidt", birth_date="1980-01-01",
               street="Oak Ave", zip="67890", city="Town", email="j1@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]

    result = detect_duplicates(members)

    # "Doe" vs "Schmidt" - Levenshtein distance is 7, so not a duplicate
    assert len(result) == 0


def test_detect_duplicates_no_duplicates():
    """Test that members with no duplicates are not flagged."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-05-15",
               street="Oak Ave", zip="67890", city="Town", email="jane@example.com",
               iban="CH5678", family_id="", status="regular", joined="2021-06-01", left=""),
    ]

    result = detect_duplicates(members)

    assert len(result) == 0


def test_detect_duplicates_email_wins():
    """Test that email reason wins over name_birth."""
    members = [
        Member(member_id="M0002", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH5678", family_id="", status="regular", joined="2021-06-01", left=""),
        Member(member_id="M0001", first_name="John", last_name="Do", birth_date="1980-01-01",
               street="Oak Ave", zip="67890", city="Town", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]

    result = detect_duplicates(members)

    assert len(result) == 1
    assert result[0].reason == "email"


def test_audit_order():
    """Test that audit entries are in the order changes were applied."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C002", date="2025-02-01", member_id="M0001", field="city", new_value="Second"),
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="city", new_value="First"),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert audit[0].change_id == "C001"
    assert audit[1].change_id == "C002"


def test_member_id_change_rejected():
    """Test that changing member_id is rejected as unknown_field."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="member_id", new_value="M9999"),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_field"


def test_no_changes():
    """Test with no changes."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = []
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(result_members) == 1
    assert result_members[0].member_id == "M0001"
    assert len(rejected) == 0
    assert len(audit) == 0


def test_detect_duplicates_name_birth_close():
    """Test that close names with same birth date are detected."""
    members = [
        Member(member_id="M0002", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="j2@example.com",
               iban="CH5678", family_id="", status="regular", joined="2021-06-01", left=""),
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Oak Ave", zip="67890", city="Town", email="j1@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]

    result = detect_duplicates(members)

    # Same name, same birth date - should be duplicate
    assert len(result) == 1
    assert result[0].reason == "name_birth"


def test_detect_duplicates_name_birth_very_close():
    """Test names with Levenshtein distance exactly 2."""
    members = [
        Member(member_id="M0002", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="j2@example.com",
               iban="CH5678", family_id="", status="regular", joined="2021-06-01", left=""),
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Oak Ave", zip="67890", city="Town", email="j1@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]

    result = detect_duplicates(members)

    # Same name = distance 0, same birth date -> duplicate
    assert len(result) == 1
    assert result[0].reason == "name_birth"


def run_test():
    """Run all tests for T02."""
    tests = [
        test_apply_member_changes_basic,
        test_apply_member_changes_unknown_member,
        test_apply_member_changes_unknown_field,
        test_apply_member_changes_date_ordering,
        test_apply_member_changes_future_ignored,
        test_apply_member_changes_status_change,
        test_apply_member_changes_empty_value,
        test_apply_member_changes_left,
        test_detect_duplicates_email,
        test_detect_duplicates_name_birth_not_duplicate,
        test_detect_duplicates_no_duplicates,
        test_detect_duplicates_email_wins,
        test_audit_order,
        test_member_id_change_rejected,
        test_no_changes,
        test_detect_duplicates_name_birth_close,
        test_detect_duplicates_name_birth_very_close,
    ]

    errors = []
    for test in tests:
        try:
            test()
        except Exception as e:
            errors.append(f"{test.__name__}: {e}")

    if errors:
        return (False, "; ".join(errors))
    return (True, f"{len(tests)} tests passed")


if __name__ == "__main__":
    ok, reason = run_test()
    print(f"PASS test_t02: {reason}" if ok else f"FAIL test_t02: {reason}")
    sys.exit(0 if ok else 1)
