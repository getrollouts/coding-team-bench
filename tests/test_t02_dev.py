"""
Development tests for T02 - Member changes application.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.members import normalize_name, levenshtein_distance, apply_changes
from src.data_types import Member, MemberChange


def test_normalize_name_basic():
    assert normalize_name("Müller") == "mueller"


def test_normalize_name_umlauts():
    assert normalize_name("äöüß") == "aeoeuess"


def test_normalize_name_accents():
    assert normalize_name("Renée") == "renee"


def test_normalize_name_special_chars():
    assert normalize_name("Hans-Peter") == "hans peter"


def test_normalize_name_empty():
    assert normalize_name("") == ""


def test_normalize_name_mixed():
    assert normalize_name("Björn Meyer") == "bjoern meyer"


def test_levenshtein_distance_same():
    assert levenshtein_distance("hello", "hello") == 0


def test_levenshtein_distance_empty():
    assert levenshtein_distance("", "hello") == 5


def test_levenshtein_distance_one_change():
    assert levenshtein_distance("hello", "hallo") == 1


def test_levenshtein_distance_larger():
    assert levenshtein_distance("kitten", "sitting") == 3


def test_apply_changes_no_changes():
    members = [Member("M0001", "Hans", "Müller", "1980-01-01", "Main St", "1234", "City", "hans@example.ch", "", "", "regular", "2020-01-01", "")]
    updated, rejected, audit = apply_changes(members, [], "2026-01-01")
    assert len(updated) == 1
    assert len(rejected) == 0
    assert len(audit) == 0


def test_apply_changes_unknown_member():
    members = [Member("M0001", "Hans", "Müller", "1980-01-01", "Main St", "1234", "City", "hans@example.ch", "", "", "regular", "2020-01-01", "")]
    changes = [MemberChange("1", "2026-01-01", "M9999", "status", "student")]
    updated, rejected, audit = apply_changes(members, changes, "2026-01-01")
    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_member"


def test_apply_changes_unknown_field():
    members = [Member("M0001", "Hans", "Müller", "1980-01-01", "Main St", "1234", "City", "hans@example.ch", "", "", "regular", "2020-01-01", "")]
    changes = [MemberChange("1", "2026-01-01", "M0001", "member_id", "M0002")]
    updated, rejected, audit = apply_changes(members, changes, "2026-01-01")
    assert len(rejected) == 1
    assert rejected[0].reason == "unknown_field"


def test_apply_changes_future_change():
    members = [Member("M0001", "Hans", "Müller", "1980-01-01", "Main St", "1234", "City", "hans@example.ch", "", "", "regular", "2020-01-01", "")]
    changes = [MemberChange("1", "2027-01-01", "M0001", "status", "student")]
    updated, rejected, audit = apply_changes(members, changes, "2026-01-01")
    assert len(rejected) == 0
    assert len(audit) == 0
    assert updated[0].status == "regular"


def test_apply_changes_status_change():
    members = [Member("M0001", "Hans", "Müller", "1980-01-01", "Main St", "1234", "City", "hans@example.ch", "", "", "regular", "2020-01-01", "")]
    changes = [MemberChange("1", "2026-01-01", "M0001", "status", "student")]
    updated, rejected, audit = apply_changes(members, changes, "2026-01-01")
    assert len(rejected) == 0
    assert len(audit) == 1
    assert updated[0].status == "student"


def test_apply_changes_left_change():
    members = [Member("M0001", "Hans", "Müller", "1980-01-01", "Main St", "1234", "City", "hans@example.ch", "", "", "regular", "2020-01-01", "")]
    changes = [MemberChange("1", "2026-06-01", "M0001", "left", "2026-06-01")]
    updated, rejected, audit = apply_changes(members, changes, "2026-12-15")
    assert len(rejected) == 0
    assert updated[0].left == "2026-06-01"


def test_apply_changes_clear_field():
    members = [Member("M0001", "Hans", "Müller", "1980-01-01", "Main St", "1234", "City", "hans@example.ch", "CH123", "F001", "regular", "2020-01-01", "")]
    changes = [MemberChange("1", "2026-01-01", "M0001", "family_id", "")]
    updated, rejected, audit = apply_changes(members, changes, "2026-01-01")
    assert len(rejected) == 0
    assert updated[0].family_id == ""


def test_apply_changes_order():
    members = [Member("M0001", "Hans", "Müller", "1980-01-01", "Old Street", "1234", "City", "hans@example.ch", "", "", "regular", "2020-01-01", "")]
    changes = [
        MemberChange("2", "2026-01-01", "M0001", "street", "Street 2"),
        MemberChange("1", "2026-01-01", "M0001", "street", "Street 1"),
    ]
    updated, rejected, audit = apply_changes(members, changes, "2026-01-01")
    assert updated[0].street == "Street 2"
    assert audit[0].change_id == "1"
    assert audit[1].change_id == "2"


def test_apply_changes_multiple_status():
    members = [Member("M0001", "Hans", "Müller", "1980-01-01", "Main St", "1234", "City", "hans@example.ch", "", "", "regular", "2020-01-01", "")]
    changes = [
        MemberChange("1", "2026-01-01", "M0001", "status", "student"),
        MemberChange("2", "2026-06-01", "M0001", "status", "pensioner"),
    ]
    updated, rejected, audit = apply_changes(members, changes, "2026-12-15")
    assert updated[0].status == "pensioner"
    assert len(audit) == 2
