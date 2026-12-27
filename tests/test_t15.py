"""Tests for T15: Privacy requests (R-90, R-91, F-80)."""
import csv
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.data_types import PrivacyRequest, PrivacyLogEntry, Member, AuditEntry
from clubadmin.privacy import process_privacy_requests
from clubadmin.members import apply_member_changes


def _make_privacy_request(request_id, date, member_id, req_type):
    return PrivacyRequest(request_id=request_id, date=date, member_id=member_id, type=req_type)


def _make_member(member_id, first_name="John", last_name="Doe", status="regular",
                joined="2020-01-01", left="", email="john@example.com",
                iban="CH1234567890123456789", family_id="", street="Main St",
                zip="1234", city="City", birth_date="1980-01-01"):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street=street, zip=zip, city=city,
        email=email, iban=iban, family_id=family_id, status=status,
        joined=joined, left=left
    )


def _make_openitem(member_id, year, kind, date, amount_original, amount_open):
    return {
        "member_id": member_id, "year": year, "kind": kind,
        "date": date, "amount_original": amount_original,
        "amount_open": amount_open
    }


def _make_allocation(member_id, booking_id, item_year, item_kind, amount):
    return {
        "member_id": member_id, "booking_id": booking_id,
        "item_year": item_year, "item_kind": item_kind,
        "amount": amount
    }


def _make_config(today="2026-12-31"):
    return {"today": today}


def test_access_request_creates_privacy_file():
    """R-90: Access request should create privacy/<member_id>.json."""
    members = [_make_member("M001", "Alice", "Smith")]
    requests = [_make_privacy_request("P001", "2026-11-01", "M001", "access")]

    privacy_log, _, privacy_files, _ = process_privacy_requests(
        requests, members, [], [], [], [], [], [], _make_config()
    )

    assert len(privacy_log) == 1
    assert privacy_log[0].request_id == "P001"
    assert privacy_log[0].result == "done"
    assert len(privacy_files) == 1
    assert privacy_files[0][0] == "privacy/M001.json"


def test_access_request_includes_member_data():
    """R-90: Access file should include member data."""
    members = [_make_member("M001", "Alice", "Smith", email="alice@example.com")]
    requests = [_make_privacy_request("P001", "2026-11-01", "M001", "access")]

    privacy_log, _, privacy_files, _ = process_privacy_requests(
        requests, members, [], [], [], [], [], [], _make_config()
    )

    _, data = privacy_files[0]
    assert data["member"]["first_name"] == "Alice"
    assert data["member"]["last_name"] == "Smith"
    assert data["member"]["email"] == "alice@example.com"


def test_access_request_includes_changes():
    """R-90: Access file should include changes for the member."""
    members = [_make_member("M001", "Alice", "Smith")]
    audit_entries = [
        AuditEntry(date="2026-01-01", change_id="1", member_id="M001",
                   field="email", old_value="", new_value="alice@example.com")
    ]
    requests = [_make_privacy_request("P001", "2026-11-01", "M001", "access")]

    privacy_log, _, privacy_files, _ = process_privacy_requests(
        requests, members, audit_entries, [], [], [], [], [], _make_config()
    )

    _, data = privacy_files[0]
    assert len(data["changes"]) == 1
    assert data["changes"][0]["field"] == "email"


def test_delete_member_no_open_items_no_credits():
    """R-91: Delete should succeed when member has left, no open items, no credits."""
    members = [_make_member("M001", "Alice", "Smith", left="2026-06-01")]
    requests = [_make_privacy_request("P001", "2026-11-01", "M001", "delete")]

    privacy_log, _, privacy_files, audit_entries = process_privacy_requests(
        requests, members, [], [], [], [], [], [], _make_config()
    )

    assert len(privacy_log) == 1
    assert privacy_log[0].result == "done"
    assert len(privacy_files) == 0  # No privacy file for deleted members
    assert len(audit_entries) == 1
    assert audit_entries[0].field == "*"
    assert audit_entries[0].new_value == "deleted"


def test_delete_member_active_refused():
    """R-91: Delete should be refused when member is still active (has not left)."""
    members = [_make_member("M001", "Alice", "Smith", left="")]
    requests = [_make_privacy_request("P001", "2026-11-01", "M001", "delete")]

    privacy_log, _, privacy_files, _ = process_privacy_requests(
        requests, members, [], [], [], [], [], [], _make_config()
    )

    assert privacy_log[0].result == "refused_member_active"


def test_delete_member_left_after_request_refused():
    """R-91: Delete should be refused when member left after the request date."""
    members = [_make_member("M001", "Alice", "Smith", left="2026-12-01")]
    requests = [_make_privacy_request("P001", "2026-11-01", "M001", "delete")]

    privacy_log, _, privacy_files, _ = process_privacy_requests(
        requests, members, [], [], [], [], [], [], _make_config()
    )

    assert privacy_log[0].result == "refused_member_active"


def test_delete_member_with_open_items_refused():
    """R-91: Delete should be refused when member has open items."""
    members = [_make_member("M001", "Alice", "Smith", left="2026-06-01")]
    open_items = [_make_openitem("M001", "2026", "fee", "2026-01-01", 100.0, 100.0)]
    requests = [_make_privacy_request("P001", "2026-11-01", "M001", "delete")]

    privacy_log, _, privacy_files, _ = process_privacy_requests(
        requests, members, [], [], [], open_items, [], [], _make_config()
    )

    assert privacy_log[0].result == "refused_open_items"


def test_delete_member_with_credits_refused():
    """R-91: Delete should be refused when member has credits."""
    members = [_make_member("M001", "Alice", "Smith", left="2026-06-01")]
    allocations = [_make_allocation("M001", "B001", "2026", "credit", 50.0)]
    requests = [_make_privacy_request("P001", "2026-11-01", "M001", "delete")]

    privacy_log, _, privacy_files, _ = process_privacy_requests(
        requests, members, [], [], allocations, [], [], [], _make_config()
    )

    assert privacy_log[0].result == "refused_open_items"


def test_unknown_member():
    """F-80: Request for unknown member should result in unknown_member."""
    members = []
    requests = [_make_privacy_request("P001", "2026-11-01", "M999", "access")]

    privacy_log, _, privacy_files, _ = process_privacy_requests(
        requests, members, [], [], [], [], [], [], _make_config()
    )

    assert privacy_log[0].result == "unknown_member"


def test_privacy_requests_ordered_by_date_request_id():
    """Privacy requests should be processed in order of date, request_id."""
    members = [
        _make_member("M001", "Alice", "Smith", left="2026-06-01"),
        _make_member("M002", "Bob", "Jones", left="2026-06-01"),
    ]
    requests = [
        _make_privacy_request("P002", "2026-11-02", "M002", "delete"),
        _make_privacy_request("P001", "2026-11-01", "M001", "delete"),
    ]

    privacy_log, _, privacy_files, _ = process_privacy_requests(
        requests, members, [], [], [], [], [], [], _make_config()
    )

    # Should be ordered by date, request_id
    assert privacy_log[0].request_id == "P001"
    assert privacy_log[1].request_id == "P002"


def test_duplicate_delete_request():
    """F-80: Second delete for same member should result in deleted."""
    members = [_make_member("M001", "Alice", "Smith", left="2026-06-01")]
    requests = [
        _make_privacy_request("P001", "2026-11-01", "M001", "delete"),
        _make_privacy_request("P002", "2026-12-01", "M001", "delete"),
    ]

    privacy_log, _, privacy_files, _ = process_privacy_requests(
        requests, members, [], [], [], [], [], [], _make_config()
    )

    assert privacy_log[0].result == "done"
    assert privacy_log[1].result == "deleted"


def test_apply_member_changes_anonymizes_on_delete():
    """Test that apply_member_changes anonymizes deleted members."""
    members = [_make_member("M001", "Alice", "Smith", left="2026-06-01")]
    changes = []
    privacy_requests = [_make_privacy_request("P001", "2026-11-01", "M001", "delete")]

    members_current, rejected, audit = apply_member_changes(
        members, changes, "2026-12-31", privacy_requests
    )

    assert members_current[0].first_name == "deleted"
    assert members_current[0].last_name == ""
    assert len(audit) == 1
    assert audit[0].field == "*"
    assert audit[0].new_value == "deleted"


def test_apply_member_changes_no_anonymize_when_active():
    """Test that apply_member_changes does not anonymize active members."""
    members = [_make_member("M001", "Alice", "Smith", left="")]
    changes = []
    privacy_requests = [_make_privacy_request("P001", "2026-11-01", "M001", "delete")]

    members_current, rejected, audit = apply_member_changes(
        members, changes, "2026-12-31", privacy_requests
    )

    assert members_current[0].first_name == "Alice"


def test_apply_member_changes_no_anonymize_for_access():
    """Test that apply_member_changes does not anonymize for access requests."""
    members = [_make_member("M001", "Alice", "Smith", left="2026-06-01")]
    changes = []
    privacy_requests = [_make_privacy_request("P001", "2026-11-01", "M001", "access")]

    members_current, rejected, audit = apply_member_changes(
        members, changes, "2026-12-31", privacy_requests
    )

    assert members_current[0].first_name == "Alice"
    assert len(audit) == 0


def run_tests():
    tests = [
        test_access_request_creates_privacy_file,
        test_access_request_includes_member_data,
        test_access_request_includes_changes,
        test_delete_member_no_open_items_no_credits,
        test_delete_member_active_refused,
        test_delete_member_left_after_request_refused,
        test_delete_member_with_open_items_refused,
        test_delete_member_with_credits_refused,
        test_unknown_member,
        test_privacy_requests_ordered_by_date_request_id,
        test_duplicate_delete_request,
        test_apply_member_changes_anonymizes_on_delete,
        test_apply_member_changes_no_anonymize_when_active,
        test_apply_member_changes_no_anonymize_for_access,
    ]

    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
