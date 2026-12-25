"""Tests for C11: Add passive status as valid status in member changes.

Verifies that 'passive' status changes are applied correctly per R-10 and R-21.
"""
import os
import sys

# Add the repo root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.models import Member, MemberChange, AuditEntry, RejectedChange
from club_admin.members import apply_member_changes, detect_duplicates


def test_passive_status_change():
    """Test that changing status to 'passive' is accepted and applied."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-06-01", member_id="M0001", field="status", new_value="passive"),
    ]
    today = "2025-09-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(result_members) == 1
    assert result_members[0].status == "passive"
    assert len(rejected) == 0
    assert len(audit) == 1
    assert audit[0].field == "status"
    assert audit[0].old_value == "regular"
    assert audit[0].new_value == "passive"


def test_passive_status_change_from_passive():
    """Test that changing status from 'passive' to another value is accepted."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="passive", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-06-01", member_id="M0001", field="status", new_value="regular"),
    ]
    today = "2025-09-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(result_members) == 1
    assert result_members[0].status == "regular"
    assert len(rejected) == 0
    assert len(audit) == 1
    assert audit[0].old_value == "passive"
    assert audit[0].new_value == "regular"


def test_multiple_status_changes_including_passive():
    """Test multiple status changes involving passive status."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-03-01", member_id="M0001", field="status", new_value="student"),
        MemberChange(change_id="C002", date="2025-06-01", member_id="M0001", field="status", new_value="passive"),
        MemberChange(change_id="C003", date="2025-09-01", member_id="M0001", field="status", new_value="regular"),
    ]
    today = "2025-12-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(result_members) == 1
    assert result_members[0].status == "regular"
    assert len(rejected) == 0
    assert len(audit) == 3
    # Check audit entries are in order
    assert audit[0].change_id == "C001"
    assert audit[1].change_id == "C002"
    assert audit[2].change_id == "C003"


def test_passive_status_future_change_ignored():
    """Test that future passive status changes are ignored."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2026-06-01", member_id="M0001", field="status", new_value="passive"),
    ]
    today = "2025-09-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(result_members) == 1
    assert result_members[0].status == "regular"  # Should remain regular
    assert len(rejected) == 0  # Future changes are not rejected, just ignored
    assert len(audit) == 0  # No audit for future changes


def test_passive_status_with_unknown_member():
    """Test that passive status change for unknown member is rejected."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-06-01", member_id="M9999", field="status", new_value="passive"),
    ]
    today = "2025-09-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(result_members) == 1
    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_member"
    assert len(audit) == 0


def test_passive_status_applied_correctly():
    """Verify that passive status changes are applied correctly per R-10."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    # Multiple status changes: regular -> student -> passive -> regular
    changes = [
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="status", new_value="student"),
        MemberChange(change_id="C002", date="2025-06-01", member_id="M0001", field="status", new_value="passive"),
        MemberChange(change_id="C003", date="2025-09-01", member_id="M0001", field="status", new_value="regular"),
    ]
    today = "2025-12-15"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    # As of today (2025-12-15), the member should be 'regular'
    assert result_members[0].status == "regular"
    assert len(rejected) == 0
    assert len(audit) == 3
    # Verify audit entries
    assert audit[0].old_value == "regular"
    assert audit[0].new_value == "student"
    assert audit[1].old_value == "student"
    assert audit[1].new_value == "passive"
    assert audit[2].old_value == "passive"
    assert audit[2].new_value == "regular"


def test_passive_status_empty_value():
    """Test that clearing status to empty string works."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="passive", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-06-01", member_id="M0001", field="status", new_value=""),
    ]
    today = "2025-09-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(result_members) == 1
    assert result_members[0].status == ""
    assert len(rejected) == 0
    assert len(audit) == 1


def test_passive_status_with_other_fields():
    """Test that passive status can be combined with other field changes."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-06-01", member_id="M0001", field="status", new_value="passive"),
        MemberChange(change_id="C002", date="2025-06-01", member_id="M0001", field="city", new_value="NewCity"),
    ]
    today = "2025-09-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(result_members) == 1
    assert result_members[0].status == "passive"
    assert result_members[0].city == "NewCity"
    assert len(rejected) == 0
    assert len(audit) == 2


def run_test():
    """Run all tests for C11."""
    tests = [
        test_passive_status_change,
        test_passive_status_change_from_passive,
        test_multiple_status_changes_including_passive,
        test_passive_status_future_change_ignored,
        test_passive_status_with_unknown_member,
        test_passive_status_applied_correctly,
        test_passive_status_empty_value,
        test_passive_status_with_other_fields,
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
    print(f"PASS test_c11: {reason}" if ok else f"FAIL test_c11: {reason}")
    sys.exit(0 if ok else 1)
