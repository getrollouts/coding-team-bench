"""Tests for T02: Member changes and audit log (R-10, R-13, R-91)."""
import sys
import os

# Add repo root to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from clubadmin.members import apply_member_changes, anonymize_member, normalize_name
from clubadmin.data_types import Member, Change


def make_member(member_id, first_name, last_name, birth_date="2000-01-01",
                street="Main St", zip="1234", city="City",
                email="test@example.com", iban="", family_id="",
                status="regular", joined="2020-01-01", left=""):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street=street, zip=zip, city=city,
        email=email, iban=iban, family_id=family_id, status=status,
        joined=joined, left=left
    )


def make_change(change_id, date, member_id, field, new_value=""):
    return Change(
        change_id=change_id, date=date, member_id=member_id,
        field=field, new_value=new_value
    )


def test_no_changes():
    members = [make_member("M0001", "Alice", "Smith")]
    members_out, rejected, audit = apply_member_changes(members, [], "2026-01-01")
    assert len(members_out) == 1
    assert members_out[0].first_name == "Alice"
    assert len(rejected) == 0
    assert len(audit) == 0


def test_apply_change_date_order():
    members = [make_member("M0001", "Alice", "Smith", city="OldCity")]
    changes = [
        make_change("c2", "2026-03-01", "M0001", "city", "NewCity"),
        make_change("c1", "2026-01-01", "M0001", "city", "FirstCity"),
    ]
    members_out, rejected, audit = apply_member_changes(members, changes, "2026-06-01")
    # c1 applied first (date 01-01), c2 applied second (date 03-01)
    assert members_out[0].city == "NewCity"
    assert len(audit) == 2
    assert audit[0]["change_id"] == "c1"
    assert audit[0]["old_value"] == "OldCity"
    assert audit[0]["new_value"] == "FirstCity"
    assert audit[1]["change_id"] == "c2"
    assert audit[1]["old_value"] == "FirstCity"
    assert audit[1]["new_value"] == "NewCity"


def test_unknown_member():
    members = [make_member("M0001", "Alice", "Smith")]
    changes = [make_change("c1", "2026-01-01", "M9999", "city", "NewCity")]
    members_out, rejected, audit = apply_member_changes(members, changes, "2026-06-01")
    assert len(rejected) == 1
    assert rejected[0]["reason"] == "unknown_member"
    assert rejected[0]["change_id"] == "c1"
    assert len(audit) == 0


def test_unknown_field():
    members = [make_member("M0001", "Alice", "Smith")]
    changes = [make_change("c1", "2026-01-01", "M0001", "invalid_field", "value")]
    members_out, rejected, audit = apply_member_changes(members, changes, "2026-06-01")
    assert len(rejected) == 1
    assert rejected[0]["reason"] == "unknown_field"
    assert len(audit) == 0


def test_future_change_ignored():
    members = [make_member("M0001", "Alice", "Smith", city="OldCity")]
    changes = [make_change("c1", "2027-01-01", "M0001", "city", "NewCity")]
    members_out, rejected, audit = apply_member_changes(members, changes, "2026-06-01")
    assert members_out[0].city == "OldCity"
    assert len(rejected) == 0
    assert len(audit) == 0


def test_status_change():
    members = [make_member("M0001", "Alice", "Smith", status="regular")]
    changes = [make_change("c1", "2026-06-01", "M0001", "status", "pensioner")]
    members_out, rejected, audit = apply_member_changes(members, changes, "2026-12-01")
    assert members_out[0].status == "pensioner"
    assert len(audit) == 1
    assert audit[0]["field"] == "status"
    assert audit[0]["old_value"] == "regular"
    assert audit[0]["new_value"] == "pensioner"


def test_clear_field():
    members = [make_member("M0001", "Alice", "Smith", email="test@example.com")]
    changes = [make_change("c1", "2026-01-01", "M0001", "email", "")]
    members_out, rejected, audit = apply_member_changes(members, changes, "2026-06-01")
    assert members_out[0].email == ""
    assert len(audit) == 1
    assert audit[0]["new_value"] == ""


def test_left_change():
    members = [make_member("M0001", "Alice", "Smith", left="")]
    changes = [make_change("c1", "2026-06-01", "M0001", "left", "2026-06-01")]
    members_out, rejected, audit = apply_member_changes(members, changes, "2026-12-01")
    assert members_out[0].left == "2026-06-01"
    assert len(audit) == 1
    assert audit[0]["field"] == "left"


def test_anonymize():
    m = make_member("M0001", "Alice", "Smith", street="Main St", zip="1234",
                    city="City", email="test@example.com", iban="CH123")
    anon = anonymize_member(m)
    assert anon.first_name == "deleted"
    assert anon.last_name == ""
    assert anon.street == ""
    assert anon.zip == ""
    assert anon.city == ""
    assert anon.email == ""
    assert anon.iban == ""
    assert anon.member_id == "M0001"  # member_id stays


def test_normalize_basic():
    assert normalize_name("Alice") == "alice"


def test_normalize_special_chars():
    assert normalize_name("Müller") == "mueller"
    assert normalize_name("Bösch") == "boesch"
    assert normalize_name("Lüthi") == "luethi"
    assert normalize_name("ß") == "ss"


def test_normalize_accents():
    assert normalize_name("Chloé") == "chloe"


def test_normalize_spaces():
    assert normalize_name("  Alice   Smith  ") == "alice smith"


def test_normalize_mixed():
    assert normalize_name("Jürgen Müller-Schmidt") == "juergen mueller schmidt"


if __name__ == "__main__":
    import traceback
    test_functions = [
        test_no_changes,
        test_apply_change_date_order,
        test_unknown_member,
        test_unknown_field,
        test_future_change_ignored,
        test_status_change,
        test_clear_field,
        test_left_change,
        test_anonymize,
        test_normalize_basic,
        test_normalize_special_chars,
        test_normalize_accents,
        test_normalize_spaces,
        test_normalize_mixed,
    ]

    passed = 0
    failed = 0
    errors = []

    for test_fn in test_functions:
        try:
            test_fn()
            passed += 1
            print(f"PASS {test_fn.__name__}")
        except Exception as e:
            failed += 1
            errors.append(f"FAIL {test_fn.__name__}: {e}")
            print(f"FAIL {test_fn.__name__}: {e}")
            traceback.print_exc()

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
