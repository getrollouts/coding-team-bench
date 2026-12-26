#!/usr/bin/env python3
"""Tests for T13: Privacy: access requests, deletion, and privacy log."""

import json
import os
import sys
import tempfile
import shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.privacy import (
    handle_privacy_requests,
    write_privacy_log,
    _parse_privacy_request,
    _get_field,
    _safe_list,
    _fmt_val,
    _member_to_dict_str,
    _filter_by_member,
    _obj_to_dict_str,
)
from club_admin.datatypes import (
    PrivacyRequest, PrivacyLogEntry,
    Member, OpenItem, FeeRecord, Allocation,
    ReminderRecord, EventParticipant, AuditEntry,
    CreditRecord,
)
import pandas as pd


def _make_member(**kwargs):
    """Create a Member object with default values."""
    return Member(
        member_id=kwargs.get("member_id", "M0001"),
        first_name=kwargs.get("first_name", "Test"),
        last_name=kwargs.get("last_name", "User"),
        birth_date=kwargs.get("birth_date", "1990-01-01"),
        street=kwargs.get("street", "Main St 1"),
        zip=kwargs.get("zip", "1234"),
        city=kwargs.get("city", "City"),
        email=kwargs.get("email", "test@example.com"),
        iban=kwargs.get("iban", "CH1234567890123456789"),
        family_id=kwargs.get("family_id", ""),
        status=kwargs.get("status", "regular"),
        joined=kwargs.get("joined", "2020-01-01"),
        left=kwargs.get("left", ""),
    )


def _make_open_item(**kwargs):
    """Create an OpenItem object."""
    return OpenItem(
        member_id=kwargs.get("member_id", "M0001"),
        year=kwargs.get("year", 2026),
        kind=kwargs.get("kind", "fee"),
        date=kwargs.get("date", "2026-01-01"),
        amount_original=kwargs.get("amount_original", 100.0),
        amount_open=kwargs.get("amount_open", 100.0),
        event_id=kwargs.get("event_id", ""),
    )


def _make_credit(**kwargs):
    """Create a CreditRecord."""
    return CreditRecord(
        member_id=kwargs.get("member_id", "M0001"),
        amount=kwargs.get("amount", 0.0),
    )


class TestParsePrivacyRequest:
    """Tests for _parse_privacy_request."""

    def test_parse_basic(self):
        """Test parsing a basic privacy request row."""
        row = pd.Series({"request_id": "P001", "date": "2026-01-01", "member_id": "M0001", "type": "access"})
        req = _parse_privacy_request(row)
        assert req.request_id == "P001"
        assert req.date == "2026-01-01"
        assert req.member_id == "M0001"
        assert req.req_type == "access"

    def test_parse_delete(self):
        """Test parsing a delete request."""
        row = pd.Series({"request_id": "P002", "date": "2026-01-02", "member_id": "M0002", "type": "delete"})
        req = _parse_privacy_request(row)
        assert req.req_type == "delete"


class TestGetField:
    """Tests for _get_field."""

    def test_get_field_dict(self):
        """Test getting a field from a dict."""
        d = {"key": "value"}
        assert _get_field(d, "key") == "value"
        d2 = {"key": "value"}
        assert d2.get("missing", "default") == "default"
        assert _get_field(d, "missing") == ""

    def test_get_field_object(self):
        """Test getting a field from an object."""
        m = _make_member()
        assert _get_field(m, "member_id") == "M0001"
        assert _get_field(m, "first_name") == "Test"
        assert _get_field(m, "nonexistent") == ""


class TestSafeList:
    """Tests for _safe_list."""

    def test_safe_list_none(self):
        """Test _safe_list with None."""
        assert _safe_list(None) == []

    def test_safe_list_list(self):
        """Test _safe_list with a list."""
        assert _safe_list([1, 2, 3]) == [1, 2, 3]

    def test_safe_list_empty(self):
        """Test _safe_list with empty list."""
        assert _safe_list([]) == []


class TestFmtVal:
    """Tests for _fmt_val."""

    def test_fmt_val_float(self):
        """Test formatting a float."""
        assert _fmt_val(40.0) == "40.00"
        assert _fmt_val(0.0) == "0.00"
        assert _fmt_val(123.456) == "123.46"

    def test_fmt_val_string(self):
        """Test formatting a string."""
        assert _fmt_val("hello") == "hello"
        assert _fmt_val("2026") == "2026"

    def test_fmt_val_none(self):
        """Test formatting None."""
        assert _fmt_val(None) == ""

    def test_fmt_val_int(self):
        """Test formatting an int."""
        assert _fmt_val(42) == "42"


class TestMemberToDictStr:
    """Tests for _member_to_dict_str."""

    def test_basic(self):
        """Test converting a member to dict with string values."""
        m = _make_member()
        d = _member_to_dict_str(m)
        assert d["member_id"] == "M0001"
        assert d["first_name"] == "Test"
        assert d["left"] == ""
        assert "member_id" in d
        assert "first_name" in d
        assert "last_name" in d
        assert "birth_date" in d
        assert "street" in d
        assert "zip" in d
        assert "city" in d
        assert "email" in d
        assert "iban" in d
        assert "family_id" in d
        assert "status" in d
        assert "joined" in d
        assert "left" in d


class TestFilterByMember:
    """Tests for _filter_by_member."""

    def test_filter_by_member_basic(self):
        """Test filtering items by member_id."""
        items = [
            _make_open_item(member_id="M0001", amount_open=100.0),
            _make_open_item(member_id="M0002", amount_open=50.0),
            _make_open_item(member_id="M0001", amount_open=200.0),
        ]
        result = _filter_by_member(items, "M0001", "open_items")
        assert len(result) == 2
        assert all(r["member_id"] == "M0001" for r in result)

    def test_filter_by_member_no_match(self):
        """Test filtering when no items match."""
        items = [
            _make_open_item(member_id="M0002", amount_open=50.0),
        ]
        result = _filter_by_member(items, "M0001", "open_items")
        assert result == []

    def test_filter_by_member_excludes_zero_open(self):
        """Test that open items with amount_open=0 are excluded."""
        items = [
            _make_open_item(member_id="M0001", amount_open=100.0),
            _make_open_item(member_id="M0001", amount_open=0.0),
        ]
        result = _filter_by_member(items, "M0001", "open_items")
        assert len(result) == 1
        assert result[0]["amount_open"] == "100.00"


class TestHandlePrivacyRequests:
    """Tests for handle_privacy_requests."""

    def test_access_request(self):
        """Test an access request creates a privacy file."""
        members = [_make_member(member_id="M0001", first_name="John", last_name="Doe")]
        requests_df = pd.DataFrame([
            {"request_id": "P001", "date": "2026-01-01", "member_id": "M0001", "type": "access"},
        ])
        data = {
            "privacy_requests": requests_df,
            "members_current": members,
            "open_items": [],
            "credits": [],
            "audit_entries": [],
            "fees": [],
            "allocations": [],
            "reminders": [],
            "event_participants": [],
            "output_dirs": {"privacy_dir": "/tmp/privacy_test"},
        }

        os.makedirs(data["output_dirs"]["privacy_dir"], exist_ok=True)
        entries = handle_privacy_requests(data)

        assert len(entries) == 1
        assert entries[0].request_id == "P001"
        assert entries[0].result == "done"

        # Check the privacy file was created
        privacy_file = os.path.join(data["output_dirs"]["privacy_dir"], "M0001.json")
        assert os.path.exists(privacy_file)

        with open(privacy_file) as f:
            content = json.load(f)

        assert content["member"]["member_id"] == "M0001"
        assert content["member"]["first_name"] == "John"
        assert "changes" in content
        assert "fees" in content
        assert "allocations" in content
        assert "open_items" in content
        assert "reminders" in content
        assert "events" in content

        shutil.rmtree(data["output_dirs"]["privacy_dir"], ignore_errors=True)

    def test_delete_request_success(self):
        """Test a delete request that succeeds (member left, no open items, no credit)."""
        members = [_make_member(
            member_id="M0001",
            first_name="Jane",
            last_name="Doe",
            left="2025-12-31",
        )]
        requests_df = pd.DataFrame([
            {"request_id": "P001", "date": "2026-01-15", "member_id": "M0001", "type": "delete"},
        ])
        data = {
            "privacy_requests": requests_df,
            "members_current": members,
            "open_items": [],
            "credits": [],
            "audit_entries": [],
            "fees": [],
            "allocations": [],
            "reminders": [],
            "event_participants": [],
            "output_dirs": {"privacy_dir": "/tmp/privacy_test"},
        }

        os.makedirs(data["output_dirs"]["privacy_dir"], exist_ok=True)
        entries = handle_privacy_requests(data)

        assert len(entries) == 1
        assert entries[0].result == "done"

        # No privacy file for deleted member
        privacy_file = os.path.join(data["output_dirs"]["privacy_dir"], "M0001.json")
        assert not os.path.exists(privacy_file)

        shutil.rmtree(data["output_dirs"]["privacy_dir"], ignore_errors=True)

    def test_delete_request_refused_member_active(self):
        """Test a delete request refused because member is still active."""
        members = [_make_member(
            member_id="M0001",
            first_name="Jane",
            last_name="Doe",
            left="",
        )]
        requests_df = pd.DataFrame([
            {"request_id": "P001", "date": "2026-01-15", "member_id": "M0001", "type": "delete"},
        ])
        data = {
            "privacy_requests": requests_df,
            "members_current": members,
            "open_items": [],
            "credits": [],
            "audit_entries": [],
            "fees": [],
            "allocations": [],
            "reminders": [],
            "event_participants": [],
            "output_dirs": {"privacy_dir": "/tmp/privacy_test"},
        }

        os.makedirs(data["output_dirs"]["privacy_dir"], exist_ok=True)
        entries = handle_privacy_requests(data)

        assert len(entries) == 1
        assert entries[0].result == "refused_member_active"

        shutil.rmtree(data["output_dirs"]["privacy_dir"], ignore_errors=True)

    def test_delete_request_refused_open_items(self):
        """Test a delete request refused because member has open items."""
        members = [_make_member(
            member_id="M0001",
            first_name="Jane",
            last_name="Doe",
            left="2025-12-31",
        )]
        open_items = [
            _make_open_item(member_id="M0001", amount_open=50.0),
        ]
        requests_df = pd.DataFrame([
            {"request_id": "P001", "date": "2026-01-15", "member_id": "M0001", "type": "delete"},
        ])
        data = {
            "privacy_requests": requests_df,
            "members_current": members,
            "open_items": open_items,
            "credits": [],
            "audit_entries": [],
            "fees": [],
            "allocations": [],
            "reminders": [],
            "event_participants": [],
            "output_dirs": {"privacy_dir": "/tmp/privacy_test"},
        }

        os.makedirs(data["output_dirs"]["privacy_dir"], exist_ok=True)
        entries = handle_privacy_requests(data)

        assert len(entries) == 1
        assert entries[0].result == "refused_open_items"

        shutil.rmtree(data["output_dirs"]["privacy_dir"], ignore_errors=True)

    def test_delete_request_refused_credit(self):
        """Test a delete request refused because member has credit."""
        members = [_make_member(
            member_id="M0001",
            first_name="Jane",
            last_name="Doe",
            left="2025-12-31",
        )]
        credits = [
            _make_credit(member_id="M0001", amount=25.0),
        ]
        requests_df = pd.DataFrame([
            {"request_id": "P001", "date": "2026-01-15", "member_id": "M0001", "type": "delete"},
        ])
        data = {
            "privacy_requests": requests_df,
            "members_current": members,
            "open_items": [],
            "credits": credits,
            "audit_entries": [],
            "fees": [],
            "allocations": [],
            "reminders": [],
            "event_participants": [],
            "output_dirs": {"privacy_dir": "/tmp/privacy_test"},
        }

        os.makedirs(data["output_dirs"]["privacy_dir"], exist_ok=True)
        entries = handle_privacy_requests(data)

        assert len(entries) == 1
        assert entries[0].result == "refused_open_items"

        shutil.rmtree(data["output_dirs"]["privacy_dir"], ignore_errors=True)

    def test_unknown_member(self):
        """Test a request for an unknown member."""
        members = [_make_member(member_id="M0001")]
        requests_df = pd.DataFrame([
            {"request_id": "P001", "date": "2026-01-01", "member_id": "M9999", "type": "access"},
        ])
        data = {
            "privacy_requests": requests_df,
            "members_current": members,
            "open_items": [],
            "credits": [],
            "audit_entries": [],
            "fees": [],
            "allocations": [],
            "reminders": [],
            "event_participants": [],
            "output_dirs": {"privacy_dir": "/tmp/privacy_test"},
        }

        os.makedirs(data["output_dirs"]["privacy_dir"], exist_ok=True)
        entries = handle_privacy_requests(data)

        assert len(entries) == 1
        assert entries[0].result == "unknown_member"

        shutil.rmtree(data["output_dirs"]["privacy_dir"], ignore_errors=True)

    def test_requests_sorted_by_date_and_request_id(self):
        """Test that requests are processed in order of date, then request_id."""
        members = [
            _make_member(member_id="M0001", left="2025-12-31"),
            _make_member(member_id="M0002", left="2025-12-31"),
        ]
        requests_df = pd.DataFrame([
            {"request_id": "P002", "date": "2026-01-02", "member_id": "M0002", "type": "delete"},
            {"request_id": "P001", "date": "2026-01-01", "member_id": "M0001", "type": "delete"},
            {"request_id": "P003", "date": "2026-01-01", "member_id": "M0002", "type": "access"},
        ])
        data = {
            "privacy_requests": requests_df,
            "members_current": members,
            "open_items": [],
            "credits": [],
            "audit_entries": [],
            "fees": [],
            "allocations": [],
            "reminders": [],
            "event_participants": [],
            "output_dirs": {"privacy_dir": "/tmp/privacy_test"},
        }

        os.makedirs(data["output_dirs"]["privacy_dir"], exist_ok=True)
        entries = handle_privacy_requests(data)

        # Should be sorted: P001 (2026-01-01), P003 (2026-01-01), P002 (2026-01-02)
        assert entries[0].request_id == "P001"
        assert entries[1].request_id == "P003"
        assert entries[2].request_id == "P002"
        assert entries[0].result == "done"
        assert entries[1].result == "done"  # access for M0002
        assert entries[2].result == "done"  # delete for M0002

        shutil.rmtree(data["output_dirs"]["privacy_dir"], ignore_errors=True)

    def test_already_deleted_member(self):
        """Test that a second request for an already deleted member returns 'deleted'."""
        members = [_make_member(member_id="M0001", left="2025-12-31")]
        requests_df = pd.DataFrame([
            {"request_id": "P001", "date": "2026-01-01", "member_id": "M0001", "type": "delete"},
            {"request_id": "P002", "date": "2026-01-02", "member_id": "M0001", "type": "access"},
        ])
        data = {
            "privacy_requests": requests_df,
            "members_current": members,
            "open_items": [],
            "credits": [],
            "audit_entries": [],
            "fees": [],
            "allocations": [],
            "reminders": [],
            "event_participants": [],
            "output_dirs": {"privacy_dir": "/tmp/privacy_test"},
        }

        os.makedirs(data["output_dirs"]["privacy_dir"], exist_ok=True)
        entries = handle_privacy_requests(data)

        assert entries[0].result == "done"
        assert entries[1].result == "deleted"

        shutil.rmtree(data["output_dirs"]["privacy_dir"], ignore_errors=True)


class TestWritePrivacyLog:
    """Tests for write_privacy_log."""

    def test_write_privacy_log(self):
        """Test writing privacy_log.csv."""
        entries = [
            PrivacyLogEntry(
                request_id="P001", date="2026-01-01", member_id="M0001",
                req_type="access", result="done",
            ),
            PrivacyLogEntry(
                request_id="P002", date="2026-01-02", member_id="M0002",
                req_type="delete", result="done",
            ),
        ]
        data = {
            "privacy_log": entries,
            "output_dirs": {"output_dir": "/tmp/privacy_test"},
        }

        out_dir = data["output_dirs"]["output_dir"]
        os.makedirs(out_dir, exist_ok=True)
        write_privacy_log(data)

        log_file = os.path.join(out_dir, "privacy_log.csv")
        assert os.path.exists(log_file)

        with open(log_file) as f:
            content = f.read()

        assert "request_id,date,member_id,type,result" in content
        assert "P001" in content
        assert "P002" in content

        shutil.rmtree(out_dir, ignore_errors=True)

    def test_write_privacy_log_empty(self):
        """Test writing privacy_log.csv with no entries."""
        data = {
            "privacy_log": [],
            "output_dirs": {"output_dir": "/tmp/privacy_test"},
        }

        out_dir = data["output_dirs"]["output_dir"]
        os.makedirs(out_dir, exist_ok=True)
        write_privacy_log(data)

        log_file = os.path.join(out_dir, "privacy_log.csv")
        assert os.path.exists(log_file)

        with open(log_file) as f:
            content = f.read()

        assert "request_id,date,member_id,type,result" in content
        # Should only have the header
        lines = content.strip().split("\n")
        assert len(lines) == 1

        shutil.rmtree(out_dir, ignore_errors=True)


class TestAccessFileContent:
    """Tests for the content of access files."""

    def test_access_file_has_all_sections(self):
        """Test that access file contains all required sections."""
        member = _make_member(member_id="M0001", first_name="John", last_name="Doe")
        requests_df = pd.DataFrame([
            {"request_id": "P001", "date": "2026-01-01", "member_id": "M0001", "type": "access"},
        ])
        audit_entries = [
            AuditEntry(
                date="2026-01-01", change_id="C001", member_id="M0001",
                field="email", old_value="old@test.com", new_value="new@test.com",
            ),
        ]
        fees = [
            FeeRecord(
                member_id="M0001", year=2026, class_h1="adult", class_h2="adult",
                fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0,
            ),
        ]
        allocations = [
            Allocation(
                booking_id="B001", date="2026-06-01", member_id="M0001",
                rule="R-40", item_year=2026, item_kind="fee", amount=50.0,
            ),
        ]
        open_items = [
            OpenItem(
                member_id="M0001", year=2026, kind="fee", date="2026-01-01",
                amount_original=120.0, amount_open=70.0,
            ),
        ]
        reminders = [
            ReminderRecord(
                member_id="M0001", year=2026, level=1, open_amount=70.0, fee=0.0,
            ),
        ]
        events = [
            EventParticipant(
                event_id="E01", reg_id="G001", member_id="M0001",
                guest_name="", status="place", fee=35.0,
            ),
        ]

        data = {
            "privacy_requests": requests_df,
            "members_current": [member],
            "open_items": open_items,
            "credits": [],
            "audit_entries": audit_entries,
            "fees": fees,
            "allocations": allocations,
            "reminders": reminders,
            "event_participants": events,
            "output_dirs": {"privacy_dir": "/tmp/privacy_test"},
        }

        os.makedirs(data["output_dirs"]["privacy_dir"], exist_ok=True)
        entries = handle_privacy_requests(data)

        assert len(entries) == 1
        assert entries[0].result == "done"

        privacy_file = os.path.join(data["output_dirs"]["privacy_dir"], "M0001.json")
        assert os.path.exists(privacy_file)

        with open(privacy_file) as f:
            content = json.load(f)

        # Check all sections are present
        assert "member" in content
        assert "changes" in content
        assert "fees" in content
        assert "allocations" in content
        assert "open_items" in content
        assert "reminders" in content
        assert "events" in content

        # Check values are strings
        assert isinstance(content["member"]["member_id"], str)
        assert isinstance(content["fees"][0]["fee"], str)
        assert isinstance(content["open_items"][0]["amount_open"], str)
        assert content["fees"][0]["fee"] == "120.00"
        assert content["open_items"][0]["amount_open"] == "70.00"

        shutil.rmtree(data["output_dirs"]["privacy_dir"], ignore_errors=True)


class TestObjToDictStr:
    """Tests for _obj_to_dict_str."""

    def test_obj_to_dict_str_dataclass(self):
        """Test converting a dataclass to dict with string values."""
        item = _make_open_item(member_id="M0001", amount_open=100.5)
        d = _obj_to_dict_str(item, ["member_id", "amount_open"])
        assert d["member_id"] == "M0001"
        assert d["amount_open"] == "100.50"

    def test_obj_to_dict_str_dict(self):
        """Test converting a dict to dict with string values."""
        d = {"key": 42, "other": "hello", "num": 3.14}
        result = _obj_to_dict_str(d, ["key", "other", "num"])
        assert result["key"] == "42"
        assert result["other"] == "hello"
        assert result["num"] == "3.14"


class TestColumnDefs:
    """Tests for COLUMN_DEFS."""

    def test_all_sections_defined(self):
        """Test that all required sections are defined."""
        from club_admin.privacy import COLUMN_DEFS
        required_sections = ["member", "changes", "fees", "allocations", "open_items", "reminders", "events"]
        for section in required_sections:
            assert section in COLUMN_DEFS, f"Missing section: {section}"
            assert len(COLUMN_DEFS[section]) > 0, f"Empty section: {section}"

    def test_member_columns(self):
        """Test that member section has all required columns."""
        from club_admin.privacy import COLUMN_DEFS
        expected = ["member_id", "first_name", "last_name", "birth_date", "street",
                    "zip", "city", "email", "iban", "family_id", "status", "joined", "left"]
        assert COLUMN_DEFS["member"] == expected


def main():
    """Run all tests."""
    import traceback
    test_classes = [
        TestParsePrivacyRequest,
        TestGetField,
        TestSafeList,
        TestFmtVal,
        TestMemberToDictStr,
        TestFilterByMember,
        TestHandlePrivacyRequests,
        TestWritePrivacyLog,
        TestAccessFileContent,
        TestObjToDictStr,
        TestColumnDefs,
    ]

    passed = 0
    failed = 0
    errors = []

    for tc in test_classes:
        instance = tc()
        for name in dir(instance):
            if name.startswith("test_"):
                try:
                    getattr(instance, name)()
                    passed += 1
                except Exception as e:
                    failed += 1
                    errors.append(f"{tc.__name__}.{name}: {e}")
                    traceback.print_exc()

    print(f"\nResults: {passed} passed, {failed} failed")
    print(f"RESULT passed={passed} failed={failed}")
    if errors:
        print("\nFailed tests:")
        for err in errors:
            print(f"  - {err}")
    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
