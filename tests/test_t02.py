#!/usr/bin/env python3
import json
"""Tests for T02: Member changes, current members, duplicates, rejected changes, and audit log."""

import os
import sys
import tempfile
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.members import (
    apply_changes, find_duplicates, write_members_current,
    write_rejected_changes, write_audit, write_duplicates,
    _normalise, _levenshtein,
)
from club_admin.datatypes import Member, MemberChange, RejectedChange, AuditEntry, DuplicatePair
import pandas as pd


def test_normalise_basic():
    """Test basic normalisation."""
    assert _normalise("Hello") == "hello"
    assert _normalise("HELLO") == "hello"
    assert _normalise("") == ""
    assert _normalise(None) == ""


def test_normalise_umlauts():
    """Test umlaut expansion."""
    assert _normalise("ä") == "ae"
    assert _normalise("ö") == "oe"
    assert _normalise("ü") == "ue"
    assert _normalise("ß") == "ss"
    assert _normalise("Müller") == "mueller"


def test_normalise_accents():
    """Test accent removal."""
    assert _normalise("café") == "cafe"
    assert _normalise("résumé") == "resume"


def test_normalise_special_chars():
    """Test special character replacement."""
    assert _normalise("hello-world") == "hello world"
    assert _normalise("  hello  ") == "hello"
    assert _normalise("hello  world") == "hello world"


def test_normalise_combined():
    """Test combined normalisation."""
    assert _normalise("Müller-Schmidt") == "mueller schmidt"
    assert _normalise("Jürgen") == "juergen"


def test_levenshtein_basic():
    """Test Levenshtein distance."""
    assert _levenshtein("", "") == 0
    assert _levenshtein("abc", "") == 3
    assert _levenshtein("", "abc") == 3
    assert _levenshtein("abc", "abc") == 0
    assert _levenshtein("kitten", "sitting") == 3
    assert _levenshtein("hello", "hallo") == 1


def test_levenshtein_edge():
    """Test Levenshtein edge cases."""
    assert _levenshtein("test", "test") == 0
    assert _levenshtein("test", "tset") == 2


def test_apply_changes_no_changes():
    """Test apply_changes with no changes."""
    data = {
        "members": pd.DataFrame([
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1990-01-01", "street": "123 Main St", "zip": "12345",
             "city": "Springfield", "email": "john@example.com", "iban": "",
             "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
        ]),
        "member_changes": pd.DataFrame(columns=["change_id", "date", "member_id", "field", "new_value"]),
        "config": {"today": "2026-12-15"},
    }
    members = apply_changes(data)
    assert len(members) == 1
    assert members[0].first_name == "John"


def test_apply_changes_status():
    """Test status change."""
    data = {
        "members": pd.DataFrame([
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1990-01-01", "street": "123 Main St", "zip": "12345",
             "city": "Springfield", "email": "john@example.com", "iban": "",
             "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
        ]),
        "member_changes": pd.DataFrame([
            {"change_id": "C1", "date": "2026-06-01", "member_id": "M0001", "field": "status", "new_value": "student"},
        ]),
        "config": {"today": "2026-12-15"},
    }
    members = apply_changes(data)
    assert members[0].status == "student"
    
    audit = data.get("audit_entries", [])
    assert len(audit) == 1
    assert audit[0].field == "status"
    assert audit[0].old_value == "regular"
    assert audit[0].new_value == "student"


def test_apply_changes_left():
    """Test left date change."""
    data = {
        "members": pd.DataFrame([
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1990-01-01", "street": "123 Main St", "zip": "12345",
             "city": "Springfield", "email": "john@example.com", "iban": "",
             "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
        ]),
        "member_changes": pd.DataFrame([
            {"change_id": "C1", "date": "2026-06-01", "member_id": "M0001", "field": "left", "new_value": "2026-06-30"},
        ]),
        "config": {"today": "2026-12-15"},
    }
    members = apply_changes(data)
    assert members[0].left == "2026-06-30"


def test_apply_changes_empty_value():
    """Test clearing a field with empty value."""
    data = {
        "members": pd.DataFrame([
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1990-01-01", "street": "123 Main St", "zip": "12345",
             "city": "Springfield", "email": "john@example.com", "iban": "CH123",
             "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
        ]),
        "member_changes": pd.DataFrame([
            {"change_id": "C1", "date": "2026-06-01", "member_id": "M0001", "field": "iban", "new_value": ""},
        ]),
        "config": {"today": "2026-12-15"},
    }
    members = apply_changes(data)
    assert members[0].iban == ""


def test_apply_changes_future_change_ignored():
    """Test that future changes (date > today) are ignored."""
    data = {
        "members": pd.DataFrame([
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1990-01-01", "street": "123 Main St", "zip": "12345",
             "city": "Springfield", "email": "john@example.com", "iban": "",
             "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
        ]),
        "member_changes": pd.DataFrame([
            {"change_id": "C1", "date": "2027-01-01", "member_id": "M0001", "field": "status", "new_value": "student"},
        ]),
        "config": {"today": "2026-12-15"},
    }
    members = apply_changes(data)
    assert members[0].status == "regular"
    audit = data.get("audit_entries", [])
    assert len(audit) == 0


def test_apply_changes_unknown_member():
    """Test rejection of changes for unknown members."""
    data = {
        "members": pd.DataFrame([
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1990-01-01", "street": "123 Main St", "zip": "12345",
             "city": "Springfield", "email": "john@example.com", "iban": "",
             "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
        ]),
        "member_changes": pd.DataFrame([
            {"change_id": "C1", "date": "2026-06-01", "member_id": "M9999", "field": "status", "new_value": "student"},
        ]),
        "config": {"today": "2026-12-15"},
    }
    members = apply_changes(data)
    assert len(members) == 1
    rejected = data.get("rejected_changes", [])
    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_member"


def test_apply_changes_unknown_field():
    """Test rejection of changes for unknown fields."""
    data = {
        "members": pd.DataFrame([
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1990-01-01", "street": "123 Main St", "zip": "12345",
             "city": "Springfield", "email": "john@example.com", "iban": "",
             "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
        ]),
        "member_changes": pd.DataFrame([
            {"change_id": "C1", "date": "2026-06-01", "member_id": "M0001", "field": "member_id", "new_value": "M0002"},
        ]),
        "config": {"today": "2026-12-15"},
    }
    members = apply_changes(data)
    rejected = data.get("rejected_changes", [])
    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_field"


def test_apply_changes_sort_order():
    """Test that changes are applied in date then change_id order."""
    data = {
        "members": pd.DataFrame([
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1990-01-01", "street": "123 Main St", "zip": "12345",
             "city": "Springfield", "email": "john@example.com", "iban": "OLD_IBAN",
             "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
        ]),
        "member_changes": pd.DataFrame([
            {"change_id": "C2", "date": "2026-06-01", "member_id": "M0001", "field": "iban", "new_value": "IBAN_C2"},
            {"change_id": "C1", "date": "2026-06-01", "member_id": "M0001", "field": "iban", "new_value": "IBAN_C1"},
        ]),
        "config": {"today": "2026-12-15"},
    }
    members = apply_changes(data)
    # C1 comes before C2 (same date, C1 < C2)
    assert members[0].iban == "IBAN_C2"  # C2 is applied last, so it wins
    
    audit = data.get("audit_entries", [])
    assert len(audit) == 2
    # C1 should come first in audit
    assert audit[0].change_id == "C1"
    assert audit[1].change_id == "C2"


def test_find_duplicates_email():
    """Test duplicate detection by email."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe",
               birth_date="1990-01-01", street="123 Main St", zip="12345",
               city="Springfield", email="john@example.com", iban="",
               family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Jane", last_name="Doe",
               birth_date="1991-02-02", street="456 Oak St", zip="12345",
               city="Springfield", email="JOHN@EXAMPLE.COM", iban="",
               family_id="", status="regular", joined="2021-01-01", left=""),
    ]
    data = {"members_current": members}
    find_duplicates(data)
    duplicates = data.get("duplicates", [])
    assert len(duplicates) == 1
    assert duplicates[0].reason == "email"
    assert duplicates[0].member_id_a == "M0001"
    assert duplicates[0].member_id_b == "M0002"


def test_find_duplicates_name_birth():
    """Test duplicate detection by name+birth date."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe",
               birth_date="1990-01-01", street="123 Main St", zip="12345",
               city="Springfield", email="john@example.com", iban="",
               family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Jon", last_name="Doe",
               birth_date="1990-01-01", street="456 Oak St", zip="12345",
               city="Springfield", email="jon@example.com", iban="",
               family_id="", status="regular", joined="2021-01-01", left=""),
    ]
    data = {"members_current": members}
    find_duplicates(data)
    duplicates = data.get("duplicates", [])
    assert len(duplicates) == 1
    assert duplicates[0].reason == "name_birth"


def test_find_duplicates_email_wins():
    """Test that email reason wins over name_birth."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe",
               birth_date="1990-01-01", street="123 Main St", zip="12345",
               city="Springfield", email="john@example.com", iban="",
               family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Jon", last_name="Doe",
               birth_date="1990-01-01", street="456 Oak St", zip="12345",
               city="Springfield", email="JOHN@EXAMPLE.COM", iban="",
               family_id="", status="regular", joined="2021-01-01", left=""),
    ]
    data = {"members_current": members}
    find_duplicates(data)
    duplicates = data.get("duplicates", [])
    assert len(duplicates) == 1
    assert duplicates[0].reason == "email"


def test_find_duplicates_empty_email_ignored():
    """Test that empty emails are not considered for duplicate detection."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe",
               birth_date="1990-01-01", street="123 Main St", zip="12345",
               city="Springfield", email="", iban="",
               family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="John", last_name="Doe",
               birth_date="1990-01-01", street="456 Oak St", zip="12345",
               city="Springfield", email="", iban="",
               family_id="", status="regular", joined="2021-01-01", left=""),
    ]
    data = {"members_current": members}
    find_duplicates(data)
    duplicates = data.get("duplicates", [])
    # Should be detected by name_birth, not email
    assert len(duplicates) == 1
    assert duplicates[0].reason == "name_birth"


def test_find_duplicates_no_duplicates():
    """Test no duplicates when members are different."""
    members = [
        Member(member_id="M0001", first_name="John", last_name="Doe",
               birth_date="1990-01-01", street="123 Main St", zip="12345",
               city="Springfield", email="john@example.com", iban="",
               family_id="", status="regular", joined="2020-01-01", left=""),
        Member(member_id="M0002", first_name="Jane", last_name="Smith",
               birth_date="1991-02-02", street="456 Oak St", zip="12345",
               city="Springfield", email="jane@example.com", iban="",
               family_id="", status="regular", joined="2021-01-01", left=""),
    ]
    data = {"members_current": members}
    find_duplicates(data)
    duplicates = data.get("duplicates", [])
    assert len(duplicates) == 0


def test_write_members_current():
    """Test writing members_current.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        members = [
            Member(member_id="M0001", first_name="John", last_name="Doe",
                   birth_date="1990-01-01", street="123 Main St", zip="12345",
                   city="Springfield", email="john@example.com", iban="",
                   family_id="", status="regular", joined="2020-01-01", left=""),
        ]
        data = {"members_current": members, "output_dirs": {"output_dir": tmpdir}}
        write_members_current(data)
        
        import os
        path = os.path.join(tmpdir, "members_current.csv")
        assert os.path.exists(path)
        with open(path) as f:
            content = f.read()
        assert "M0001" in content
        assert "John" in content


def test_write_rejected_changes():
    """Test writing rejected_changes.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        rejected = [
            RejectedChange(change_id="C1", member_id="M9999", field="status", reason="unknown_member"),
        ]
        data = {"rejected_changes": rejected, "output_dirs": {"output_dir": tmpdir}}
        write_rejected_changes(data)
        
        import os
        path = os.path.join(tmpdir, "rejected_changes.csv")
        assert os.path.exists(path)
        with open(path) as f:
            content = f.read()
        assert "C1" in content
        assert "unknown_member" in content


def test_write_audit():
    """Test writing audit.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_entries = [
            AuditEntry(date="2026-06-01", change_id="C1", member_id="M0001",
                       field="status", old_value="regular", new_value="student"),
        ]
        data = {"audit_entries": audit_entries, "output_dirs": {"output_dir": tmpdir}}
        write_audit(data)
        
        import os
        path = os.path.join(tmpdir, "audit.csv")
        assert os.path.exists(path)
        with open(path) as f:
            content = f.read()
        assert "C1" in content
        assert "status" in content


def test_write_audit_with_deletions():
    """Test writing audit.csv with deletion lines."""
    with tempfile.TemporaryDirectory() as tmpdir:
        audit_entries = [
            AuditEntry(date="2026-06-01", change_id="C1", member_id="M0001",
                       field="status", old_value="regular", new_value="student"),
        ]
        privacy_log = [
            type("obj", (object,), {"date": "2026-12-02", "request_id": "P003", "member_id": "M9205", "result": "deleted"})(),
        ]
        data = {"audit_entries": audit_entries, "output_dirs": {"output_dir": tmpdir}, "privacy_log": privacy_log}
        write_audit(data)
        
        import os
        path = os.path.join(tmpdir, "audit.csv")
        assert os.path.exists(path)
        with open(path) as f:
            content = f.read()
        assert "C1" in content
        assert "deleted" in content
        assert "P003" in content
        assert "M9205" in content


def test_write_duplicates():
    """Test writing duplicates.csv."""
    with tempfile.TemporaryDirectory() as tmpdir:
        duplicates = [
            DuplicatePair(member_id_a="M0001", member_id_b="M0002", reason="email"),
        ]
        data = {"duplicates": duplicates, "output_dirs": {"output_dir": tmpdir}}
        write_duplicates(data)
        
        import os
        path = os.path.join(tmpdir, "duplicates.csv")
        assert os.path.exists(path)
        with open(path) as f:
            content = f.read()
        assert "M0001" in content
        assert "email" in content


def test_acceptance_ds44_members():
    """Test against acceptance data set ds44 for members_current.csv."""
    input_dir = "acceptance/ds44/input"
    with open(os.path.join(input_dir, "config.json")) as f:
        config = json.load(f)
    members_df = pd.read_csv(os.path.join(input_dir, "members.csv"), dtype=str)
    changes_df = pd.read_csv(os.path.join(input_dir, "member_changes.csv"), dtype=str)
    
    data = {
        "members": members_df,
        "member_changes": changes_df,
        "config": config,
        "output_dirs": {"output_dir": "/tmp"},
    }
    
    members = apply_changes(data)
    
    # Check that expected changes were applied
    members_by_id = {m.member_id: m for m in members}
    
    # M2940 last_name should be "Sommer" (change 2)
    assert members_by_id["M2940"].last_name == "Sommer"
    
    # M0153 iban should be changed (change 10)
    assert members_by_id["M0153"].iban == "CH1820430224795074563"
    
    # M6323 last_name should be "Meyer" (change 4)
    assert members_by_id["M6323"].last_name == "Meyer"
    
    # M3262 status should be "pensioner" (change 9)
    assert members_by_id["M3262"].status == "pensioner"
    
    # M1841 status should be "pensioner" (change 1)
    assert members_by_id["M1841"].status == "pensioner"


def test_acceptance_ds44_audit():
    """Test against acceptance data set ds44 for audit.csv."""
    input_dir = "acceptance/ds44/input"
    with open(os.path.join(input_dir, "config.json")) as f:
        config = json.load(f)
    members_df = pd.read_csv(os.path.join(input_dir, "members.csv"), dtype=str)
    changes_df = pd.read_csv(os.path.join(input_dir, "member_changes.csv"), dtype=str)
    
    data = {
        "members": members_df,
        "member_changes": changes_df,
        "config": config,
        "output_dirs": {"output_dir": "/tmp"},
    }
    
    members = apply_changes(data)
    audit_entries = data.get("audit_entries", [])
    
    # Should have 10 applied changes (change 5 is for M3690 which exists)
    # Change 8 is for M0240 with date 2026-12-03 which is <= 2026-12-15
    # Change 5 is for M3690 with date 2026-12-01 which is <= 2026-12-15
    assert len(audit_entries) == 10
    
    # First entry should be change 2 (2026-01-07)
    assert audit_entries[0].change_id == "2"
    assert audit_entries[0].member_id == "M2940"


def test_acceptance_ds44_duplicates():
    """Test against acceptance data set ds44 for duplicates.csv."""
    input_dir = "acceptance/ds44/input"
    with open(os.path.join(input_dir, "config.json")) as f:
        config = json.load(f)
    members_df = pd.read_csv(os.path.join(input_dir, "members.csv"), dtype=str)
    changes_df = pd.read_csv(os.path.join(input_dir, "member_changes.csv"), dtype=str)
    
    data = {
        "members": members_df,
        "member_changes": changes_df,
        "config": config,
        "output_dirs": {"output_dir": "/tmp"},
    }
    
    members = apply_changes(data)
    data["members_current"] = members
    find_duplicates(data)
    duplicates = data.get("duplicates", [])
    
    # Should have M2923-M6814 as email duplicate
    assert len(duplicates) >= 1
    found_email = False
    for d in duplicates:
        if d.member_id_a == "M2923" and d.member_id_b == "M6814" and d.reason == "email":
            found_email = True
            break
    assert found_email, f"Expected M2923-M6814 email duplicate, got: {duplicates}"


def test_rejected_changes_empty_for_known():
    """Test that no changes are rejected when all members exist."""
    data = {
        "members": pd.DataFrame([
            {"member_id": "M0001", "first_name": "John", "last_name": "Doe",
             "birth_date": "1990-01-01", "street": "123 Main St", "zip": "12345",
             "city": "Springfield", "email": "john@example.com", "iban": "",
             "family_id": "", "status": "regular", "joined": "2020-01-01", "left": ""},
        ]),
        "member_changes": pd.DataFrame([
            {"change_id": "C1", "date": "2026-06-01", "member_id": "M0001", "field": "email", "new_value": "new@example.com"},
        ]),
        "config": {"today": "2026-12-15"},
    }
    members = apply_changes(data)
    rejected = data.get("rejected_changes", [])
    assert len(rejected) == 0


if __name__ == "__main__":
    import traceback
    
    tests = [
        test_normalise_basic,
        test_normalise_umlauts,
        test_normalise_accents,
        test_normalise_special_chars,
        test_normalise_combined,
        test_levenshtein_basic,
        test_levenshtein_edge,
        test_apply_changes_no_changes,
        test_apply_changes_status,
        test_apply_changes_left,
        test_apply_changes_empty_value,
        test_apply_changes_future_change_ignored,
        test_apply_changes_unknown_member,
        test_apply_changes_unknown_field,
        test_apply_changes_sort_order,
        test_find_duplicates_email,
        test_find_duplicates_name_birth,
        test_find_duplicates_email_wins,
        test_find_duplicates_empty_email_ignored,
        test_find_duplicates_no_duplicates,
        test_write_members_current,
        test_write_rejected_changes,
        test_write_audit,
        test_write_audit_with_deletions,
        test_write_duplicates,
        test_acceptance_ds44_members,
        test_acceptance_ds44_audit,
        test_acceptance_ds44_duplicates,
        test_rejected_changes_empty_for_known,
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
            traceback.print_exc()
            failed += 1
    
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
