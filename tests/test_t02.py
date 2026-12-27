"""Tests for T02: Member changes and current members (F-01, F-03)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import apply_member_changes, detect_duplicates, normalize_name, levenshtein_distance, generate_audit_entries
from clubadmin.data_types import Member, MemberChange, RejectedChange, Duplicate, AuditEntry, PrivacyRequest


def run_tests():
    """Run all tests for T02."""
    errors = []

    # Test 1: apply_member_changes - basic functionality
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
            MemberChange(change_id="C001", date="2026-03-01", member_id="M0001", field="status", new_value="pensioner"),
            MemberChange(change_id="C002", date="2026-03-01", member_id="M0002", field="street", new_value="789 Pine Rd"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        m0001 = next(m for m in members_current if m.member_id == "M0001")
        assert m0001.status == "pensioner"
        m0002 = next(m for m in members_current if m.member_id == "M0002")
        assert m0002.street == "789 Pine Rd"
        assert len(rejected) == 0
        assert len(audit) == 2
    except Exception as e:
        errors.append(f"Test 1: {e}")

    # Test 2: unknown member
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = [
            MemberChange(change_id="C001", date="2026-03-01", member_id="M9999", field="status", new_value="pensioner"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        assert len(rejected) == 1
        assert rejected[0].reason == "unknown_member"
        assert rejected[0].change_id == "C001"
    except Exception as e:
        errors.append(f"Test 2: {e}")

    # Test 3: unknown field
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = [
            MemberChange(change_id="C001", date="2026-03-01", member_id="M0001", field="unknown_field", new_value="test"),
            MemberChange(change_id="C002", date="2026-03-01", member_id="M0001", field="member_id", new_value="M0002"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        assert len(rejected) == 2
        for r in rejected:
            assert r.reason == "unknown_field"
    except Exception as e:
        errors.append(f"Test 3: {e}")

    # Test 4: date > today ignored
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
        assert len(rejected) == 0
        assert len(audit) == 0
        m0001 = next(m for m in members_current if m.member_id == "M0001")
        assert m0001.status == "regular"
    except Exception as e:
        errors.append(f"Test 4: {e}")

    # Test 5: empty new_value clears field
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
        m0001 = next(m for m in members_current if m.member_id == "M0001")
        assert m0001.email == ""
    except Exception as e:
        errors.append(f"Test 5: {e}")

    # Test 6: field=left
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = [
            MemberChange(change_id="C001", date="2026-03-01", member_id="M0001", field="left", new_value="2026-03-01"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        m0001 = next(m for m in members_current if m.member_id == "M0001")
        assert m0001.left == "2026-03-01"
    except Exception as e:
        errors.append(f"Test 6: {e}")

    # Test 7: sorting
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = [
            MemberChange(change_id="C002", date="2026-03-01", member_id="M0001", field="street", new_value="456 Oak"),
            MemberChange(change_id="C001", date="2026-03-01", member_id="M0001", field="city", new_value="New City"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today)
        m0001 = next(m for m in members_current if m.member_id == "M0001")
        assert m0001.city == "New City"
        assert m0001.street == "456 Oak"
        assert len(audit) == 2
        assert audit[0].change_id == "C001"
        assert audit[1].change_id == "C002"
    except Exception as e:
        errors.append(f"Test 7: {e}")

    # Test 8: normalize_name
    try:
        assert normalize_name("Juergen") == "juergen"
        assert normalize_name("Mueller") == "mueller"
        assert normalize_name("Boesch") == "boesch"
        assert normalize_name("  Hello  World  ") == "hello world"
        assert normalize_name("Ü") == "ue"
        assert normalize_name("ö") == "oe"
        assert normalize_name("ä") == "ae"
        assert normalize_name("ß") == "ss"
    except Exception as e:
        errors.append(f"Test 8: {e}")

    # Test 9: levenshtein_distance
    try:
        assert levenshtein_distance("", "abc") == 3
        assert levenshtein_distance("abc", "abc") == 0
        assert levenshtein_distance("abc", "abd") == 1
        assert levenshtein_distance("kitten", "sitting") == 3
    except Exception as e:
        errors.append(f"Test 9: {e}")

    # Test 10: generate_audit_entries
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
    except Exception as e:
        errors.append(f"Test 10: {e}")

    # Test 11: Privacy request deletions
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
        assert m0001.last_name == ""
        assert len(audit) == 1
        assert audit[0].field == "*"
        assert audit[0].new_value == "deleted"
        assert audit[0].change_id == "P001"
    except Exception as e:
        errors.append(f"Test 11: {e}")

    # Test 12: Privacy request - member not left
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = []
        privacy_requests = [
            PrivacyRequest(request_id="P001", date="2026-06-01", member_id="M0001", type="delete"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today, privacy_requests)
        m0001 = next(m for m in members_current if m.member_id == "M0001")
        assert m0001.first_name == "John"
        assert len(audit) == 0
    except Exception as e:
        errors.append(f"Test 12: {e}")

    # Test 13: Privacy request - access type
    try:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe", birth_date="1980-01-01",
                   street="123 Main St", zip="12345", city="City", email="john@example.com",
                   iban="CH1234567890", family_id="F001", status="regular", joined="2020-01-01", left=""),
        ]
        changes = []
        privacy_requests = [
            PrivacyRequest(request_id="P001", date="2026-06-01", member_id="M0001", type="access"),
        ]
        today = "2026-06-15"
        members_current, rejected, audit = apply_member_changes(members, changes, today, privacy_requests)
        m0001 = next(m for m in members_current if m.member_id == "M0001")
        assert m0001.first_name == "John"
    except Exception as e:
        errors.append(f"Test 13: {e}")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return False, "; ".join(errors)
    return True, ""


if __name__ == "__main__":
    ok, reason = run_tests()
    if ok:
        print("PASS: All T02 tests passed")
        sys.exit(0)
    else:
        print(f"FAIL: {reason}", file=sys.stderr)
        sys.exit(1)
