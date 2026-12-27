"""Tests for T04: Audit log (F-04)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import apply_member_changes, generate_audit_entries
from clubadmin.data_types import Member, MemberChange, RejectedChange, AuditEntry, PrivacyRequest


def run_tests():
    """Run all tests for T04."""
    errors = []

    # Test 1: Basic audit entries for applied changes
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = [
            MemberChange(change_id="C001", date="2026-03-01", member_id="M0001", field="status", new_value="pensioner"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        assert len(audit) == 1
        assert audit[0].date == "2026-03-01"
        assert audit[0].change_id == "C001"
        assert audit[0].member_id == "M0001"
        assert audit[0].field == "status"
        assert audit[0].old_value == "regular"
        assert audit[0].new_value == "pensioner"
    except Exception as e:
        errors.append(f"Test 1: {e}")

    # Test 2: Audit entries in order of application (date, change_id)
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
            Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-05-15",
                   street="456 Oak Ave", zip="67890", city="Town", email="jane@example.com",
                   iban="CH0987654321", family_id="F002", status="student", joined="2021-06-01", left=""),
        ]
        changes = [
            MemberChange(change_id="C002", date="2026-04-01", member_id="M0002", field="street", new_value="789 Pine Rd"),
            MemberChange(change_id="C001", date="2026-03-01", member_id="M0001", field="status", new_value="pensioner"),
            MemberChange(change_id="C003", date="2026-03-01", member_id="M0001", field="city", new_value="New City"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        assert len(audit) == 3
        assert audit[0].change_id == "C001"
        assert audit[1].change_id == "C003"
        assert audit[2].change_id == "C002"
    except Exception as e:
        errors.append(f"Test 2: {e}")

    # Test 3: No audit entries for rejected changes
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = [
            MemberChange(change_id="C001", date="2026-03-01", member_id="M9999", field="status", new_value="pensioner"),
            MemberChange(change_id="C002", date="2026-03-01", member_id="M0001", field="unknown", new_value="test"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        assert len(rejected) == 2
        assert len(audit) == 0
    except Exception as e:
        errors.append(f"Test 3: {e}")

    # Test 4: No audit entries for changes with date > today
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = [
            MemberChange(change_id="C001", date="2027-01-01", member_id="M0001", field="status", new_value="pensioner"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        assert len(audit) == 0
    except Exception as e:
        errors.append(f"Test 4: {e}")

    # Test 5: Deletion audit entries (R-91)
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left="2026-01-01"),
        ]
        changes = [
            MemberChange(change_id="C001", date="2026-03-01", member_id="M0001", field="email", new_value="new@example.com"),
        ]
        privacy_requests = [
            PrivacyRequest(request_id="P001", date="2026-06-01", member_id="M0001", type="delete"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today, privacy_requests)
        assert len(audit) == 2
        assert audit[0].field == "email"
        assert audit[1].field == "*"
        assert audit[1].new_value == "deleted"
        assert audit[1].old_value == ""
        assert audit[1].change_id == "P001"
        assert audit[1].date == "2026-06-01"
    except Exception as e:
        errors.append(f"Test 5: {e}")

    # Test 6: Multiple deletions appear after all regular changes
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left="2026-01-01"),
            Member(member_id="M0002", first_name="Jane", last_name="Smith", birth_date="1990-05-15",
                   street="456 Oak Ave", zip="67890", city="Town", email="jane@example.com",
                   iban="CH0987654321", family_id="F002", status="student", joined="2021-06-01", left="2026-02-01"),
        ]
        changes = [
            MemberChange(change_id="C001", date="2026-03-01", member_id="M0001", field="email", new_value="new@example.com"),
            MemberChange(change_id="C002", date="2026-04-01", member_id="M0002", field="city", new_value="New Town"),
        ]
        privacy_requests = [
            PrivacyRequest(request_id="P001", date="2026-05-01", member_id="M0002", type="delete"),
            PrivacyRequest(request_id="P002", date="2026-06-01", member_id="M0001", type="delete"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today, privacy_requests)
        assert len(audit) == 4
        assert audit[0].field != "*"
        assert audit[1].field != "*"
        assert audit[2].field == "*"
        assert audit[3].field == "*"
    except Exception as e:
        errors.append(f"Test 6: {e}")

    # Test 7: generate_audit_entries helper
    try:
        applied = [
            {"date": "2026-03-01", "change_id": "C001", "member_id": "M0001", "field": "status",
             "old_value": "regular", "new_value": "pensioner"},
        ]
        deletions = [
            {"date": "2026-06-01", "request_id": "P001", "member_id": "M0002"},
        ]
        entries = generate_audit_entries(applied, deletions)
        assert len(entries) == 2
        assert entries[0].field == "status"
        assert entries[1].field == "*"
        assert entries[1].new_value == "deleted"
        assert entries[1].change_id == "P001"
    except Exception as e:
        errors.append(f"Test 7: {e}")

    # Test 8: Deletion with no open items and no credits
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left="2026-01-01"),
        ]
        changes = []
        privacy_requests = [
            PrivacyRequest(request_id="P001", date="2026-06-01", member_id="M0001", type="delete"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today, privacy_requests)
        m0001 = next(m for m in members_current if m.member_id == "M0001")
        assert m0001.first_name == "deleted"
        assert len(audit) == 1
        assert audit[0].field == "*"
        assert audit[0].new_value == "deleted"
    except Exception as e:
        errors.append(f"Test 8: {e}")

    # Test 9: Empty new_value audit entry
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = [
            MemberChange(change_id="C001", date="2026-03-01", member_id="M0001", field="email", new_value=""),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        assert len(audit) == 1
        assert audit[0].field == "email"
        assert audit[0].old_value == "john@example.com"
        assert audit[0].new_value == ""
    except Exception as e:
        errors.append(f"Test 9: {e}")

    # Test 10: Multiple changes to same member
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = [
            MemberChange(change_id="C001", date="2026-01-01", member_id="M0001", field="email", new_value="john2@example.com"),
            MemberChange(change_id="C002", date="2026-02-01", member_id="M0001", field="city", new_value="New City"),
            MemberChange(change_id="C003", date="2026-03-01", member_id="M0001", field="status", new_value="pensioner"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        assert len(audit) == 3
        assert audit[0].change_id == "C001"
        assert audit[1].change_id == "C002"
        assert audit[2].change_id == "C003"
    except Exception as e:
        errors.append(f"Test 10: {e}")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return False, "; ".join(errors)
    return True, ""


if __name__ == "__main__":
    ok, reason = run_tests()
    if ok:
        print("PASS: All T04 tests passed")
        sys.exit(0)
    else:
        print(f"FAIL: {reason}", file=sys.stderr)
        sys.exit(1)
