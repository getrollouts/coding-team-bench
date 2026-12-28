"""Tests for R-10: Member changes."""
import sys
sys.path.insert(0, '..')
from run import apply_changes, get_status_on_date

def test_apply_valid_change():
    members = [{"member_id": "M001", "status": "regular", "email": "a@b.ch"}]
    changes = [{"change_id": "1", "date": "2026-01-01", "member_id": "M001", "field": "email", "new_value": "c@d.ch"}]
    members, audit, rejected, status_changes, init = apply_changes(members, changes, "2026-12-31")
    assert len(rejected) == 0
    assert len(audit) == 1
    assert members[0]["email"] == "c@d.ch"

def test_reject_unknown_member():
    members = [{"member_id": "M001", "status": "regular", "email": "a@b.ch"}]
    changes = [{"change_id": "1", "date": "2026-01-01", "member_id": "M999", "field": "email", "new_value": "c@d.ch"}]
    members, audit, rejected, status_changes, init = apply_changes(members, changes, "2026-12-31")
    assert len(rejected) == 1
    assert rejected[0]["reason"] == "unknown_member"

def test_reject_future_change():
    members = [{"member_id": "M001", "status": "regular", "email": "a@b.ch"}]
    changes = [{"change_id": "1", "date": "2027-01-01", "member_id": "M001", "field": "email", "new_value": "c@d.ch"}]
    members, audit, rejected, status_changes, init = apply_changes(members, changes, "2026-12-31")
    assert len(rejected) == 0
    assert len(audit) == 0
    assert members[0]["email"] == "a@b.ch"

def test_reject_unknown_field():
    members = [{"member_id": "M001", "status": "regular", "email": "a@b.ch"}]
    changes = [{"change_id": "1", "date": "2026-01-01", "member_id": "M001", "field": "nonexistent", "new_value": "x"}]
    members, audit, rejected, status_changes, init = apply_changes(members, changes, "2026-12-31")
    assert len(rejected) == 1
    assert rejected[0]["reason"] == "unknown_field"

def test_status_changes_tracking():
    members = [{"member_id": "M001", "status": "regular", "email": "a@b.ch"}]
    changes = [
        {"change_id": "1", "date": "2026-03-01", "member_id": "M001", "field": "status", "new_value": "student"},
        {"change_id": "2", "date": "2026-09-01", "member_id": "M001", "field": "status", "new_value": "regular"}
    ]
    members, audit, rejected, status_changes, init = apply_changes(members, changes, "2026-12-31")
    assert len(status_changes) == 2
    assert status_changes[0]["new_status"] == "student"
    assert status_changes[1]["new_status"] == "regular"

def test_initial_status_stored():
    members = [{"member_id": "M001", "status": "pensioner", "email": "a@b.ch"}]
    changes = [{"change_id": "1", "date": "2026-06-01", "member_id": "M001", "field": "status", "new_value": "regular"}]
    members, audit, rejected, status_changes, init = apply_changes(members, changes, "2026-12-31")
    assert init["M001"] == "pensioner"

def test_get_status_on_date():
    status_changes = [
        {"member_id": "M001", "date": "2026-06-01", "old_status": "pensioner", "new_status": "regular"}
    ]
    assert get_status_on_date("M001", status_changes, "pensioner", "2026-01-01") == "pensioner"
    assert get_status_on_date("M001", status_changes, "pensioner", "2026-06-01") == "regular"
    assert get_status_on_date("M001", status_changes, "pensioner", "2026-12-31") == "regular"

if __name__ == "__main__":
    test_apply_valid_change()
    test_reject_unknown_member()
    test_reject_future_change()
    test_reject_unknown_field()
    test_status_changes_tracking()
    test_initial_status_stored()
    test_get_status_on_date()
    print("All change tests passed!")
