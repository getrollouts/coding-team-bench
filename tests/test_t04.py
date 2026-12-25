"""Tests for T04: Audit log (R-13, R-91)."""
import os
import sys

# Add the repo root to sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.models import (
    Member,
    MemberChange,
    PrivacyRequest,
    AuditEntry,
)
from club_admin.members import apply_member_changes
from club_admin.privacy import handle_privacy_requests


def test_audit_entries_from_member_changes():
    """Test that applied member changes produce audit entries."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="city", new_value="NewCity"),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(audit) == 1
    assert audit[0].change_id == "C001"
    assert audit[0].member_id == "M0001"
    assert audit[0].field == "city"
    assert audit[0].old_value == "City"
    assert audit[0].new_value == "NewCity"


def test_audit_empty_value():
    """Test that empty new_value is recorded in audit."""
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

    assert len(audit) == 1
    assert audit[0].new_value == ""


def test_audit_status_change():
    """Test that status changes produce audit entries."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="status", new_value="student"),
    ]
    today = "2025-03-01"

    result_members, rejected, audit = apply_member_changes(members, changes, today)

    assert len(audit) == 1
    assert audit[0].field == "status"
    assert audit[0].old_value == "regular"
    assert audit[0].new_value == "student"


def test_deletion_audit_entry():
    """Test that a successful deletion produces an audit entry."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left="2025-01-01"),
    ]
    requests = [
        PrivacyRequest(request_id="P001", date="2025-02-01", member_id="M0001", type="delete"),
    ]
    audit = [
        AuditEntry(date="2025-01-15", change_id="C001", member_id="M0001", field="city",
                   old_value="City", new_value="NewCity"),
    ]

    priv_log, updated_members, deletion_audit = handle_privacy_requests(
        requests, members, audit, [], [], [], [], [], []
    )

    # Check that the deletion audit entry was created
    assert len(deletion_audit) == 1
    assert deletion_audit[0].date == "2025-02-01"  # request date
    assert deletion_audit[0].change_id == "P001"   # request_id
    assert deletion_audit[0].member_id == "M0001"
    assert deletion_audit[0].field == "*"
    assert deletion_audit[0].old_value == ""       # empty
    assert deletion_audit[0].new_value == "deleted"


def test_deletion_audit_entry_order():
    """Test that deletion audit entries come after applied changes."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left="2025-01-01"),
    ]
    requests = [
        PrivacyRequest(request_id="P001", date="2025-02-01", member_id="M0001", type="delete"),
    ]
    audit = [
        AuditEntry(date="2025-01-15", change_id="C001", member_id="M0001", field="city",
                   old_value="City", new_value="NewCity"),
    ]

    priv_log, updated_members, deletion_audit = handle_privacy_requests(
        requests, members, audit, [], [], [], [], [], []
    )

    combined = audit + deletion_audit
    # The member change audit entry should come first
    assert combined[0].change_id == "C001"
    # The deletion audit entry should come after
    assert combined[1].change_id == "P001"


def test_failed_deletion_no_audit():
    """Test that a failed deletion (member not left) does not produce an audit entry."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    requests = [
        PrivacyRequest(request_id="P001", date="2025-02-01", member_id="M0001", type="delete"),
    ]
    audit = []

    priv_log, updated_members, deletion_audit = handle_privacy_requests(
        requests, members, audit, [], [], [], [], [], []
    )

    # No deletion audit entry for failed deletion
    assert len(deletion_audit) == 0
    # Privacy log should show refusal
    assert len(priv_log) == 1
    assert priv_log[0].result == "refused_member_active"


def test_multiple_deletions_in_request_order():
    """Test that multiple deletions are in request order."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left="2025-01-01"),
        Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-05-15",
               street="Oak Ave", zip="67890", city="Town", email="jane@example.com",
               iban="CH5678", family_id="", status="regular", joined="2021-06-01", left="2025-01-01"),
    ]
    requests = [
        PrivacyRequest(request_id="P002", date="2025-02-02", member_id="M0002", type="delete"),
        PrivacyRequest(request_id="P001", date="2025-02-01", member_id="M0001", type="delete"),
    ]
    audit = []

    priv_log, updated_members, deletion_audit = handle_privacy_requests(
        requests, members, audit, [], [], [], [], [], []
    )

    # Deletions should be in request order (P001 first, then P002)
    assert len(deletion_audit) == 2
    assert deletion_audit[0].change_id == "P001"
    assert deletion_audit[1].change_id == "P002"


def test_combined_audit_all_changes_then_deletions():
    """Test that the combined audit has all changes first, then deletions."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left="2025-01-01"),
        Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-05-15",
               street="Oak Ave", zip="67890", city="Town", email="jane@example.com",
               iban="CH5678", family_id="", status="regular", joined="2021-06-01", left=""),
    ]
    changes = [
        MemberChange(change_id="C001", date="2025-01-15", member_id="M0001", field="city", new_value="NewCity"),
    ]
    requests = [
        PrivacyRequest(request_id="P001", date="2025-02-01", member_id="M0001", type="delete"),
        PrivacyRequest(request_id="P002", date="2025-02-02", member_id="M0002", type="delete"),
    ]

    result_members, rejected, audit = apply_member_changes(members, changes, "2025-03-01")
    priv_log, updated_members, deletion_audit = handle_privacy_requests(
        requests, result_members, audit, [], [], [], [], [], []
    )

    combined = audit + deletion_audit
    # First should be the member change
    assert combined[0].change_id == "C001"
    # Then the deletions in request order
    assert combined[1].change_id == "P001"
    # P002 should have result refused_member_active (M0002 not left)
    assert priv_log[0].result == "deleted"  # P001 (M0001) was deleted
    assert priv_log[1].result == "refused_member_active"  # P002 (M0002) refused


def test_no_deletion_for_unknown_member():
    """Test that a deletion request for an unknown member does not produce an audit entry."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    requests = [
        PrivacyRequest(request_id="P001", date="2025-02-01", member_id="M9999", type="delete"),
    ]
    audit = []

    priv_log, updated_members, deletion_audit = handle_privacy_requests(
        requests, members, audit, [], [], [], [], [], []
    )

    assert len(deletion_audit) == 0
    assert len(priv_log) == 1
    assert priv_log[0].result == "unknown_member"


def test_access_request_no_audit():
    """Test that an access request does not produce a deletion audit entry."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
               street="Main St", zip="12345", city="City", email="john@example.com",
               iban="CH1234", family_id="", status="regular", joined="2020-01-01", left=""),
    ]
    requests = [
        PrivacyRequest(request_id="P001", date="2025-02-01", member_id="M0001", type="access"),
    ]
    audit = []

    priv_log, updated_members, deletion_audit = handle_privacy_requests(
        requests, members, audit, [], [], [], [], [], []
    )

    assert len(deletion_audit) == 0
    assert len(priv_log) == 1
    assert priv_log[0].result == "done"


def run_test():
    """Run all tests for T04."""
    tests = [
        test_audit_entries_from_member_changes,
        test_audit_empty_value,
        test_audit_status_change,
        test_deletion_audit_entry,
        test_deletion_audit_entry_order,
        test_failed_deletion_no_audit,
        test_multiple_deletions_in_request_order,
        test_combined_audit_all_changes_then_deletions,
        test_no_deletion_for_unknown_member,
        test_access_request_no_audit,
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
    print(f"PASS test_t04: {reason}" if ok else f"FAIL test_t04: {reason}")
    sys.exit(0 if ok else 1)
