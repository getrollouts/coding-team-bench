"""Unit tests for matching.py public functions.

Tests based on SPEC.md for payment matching rules.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from datetime import date
from kasse.models import Member, Payment, FamilyFee
from kasse import matching


def _make_member(member_id, name, birth_date, joined, family_id, status):
    """Helper to create a Member."""
    return Member(
        member_id=member_id,
        name=name,
        birth_date=date.fromisoformat(birth_date) if isinstance(birth_date, str) else birth_date,
        address="123 Main St",
        email=f"{member_id}@example.ch",
        joined=date.fromisoformat(joined) if isinstance(joined, str) else joined,
        family_id=family_id,
        status=status,
    )


def _make_payment(date_str, amount, sender, reference):
    """Helper to create a Payment."""
    return Payment(
        date=date.fromisoformat(date_str) if isinstance(date_str, str) else date_str,
        amount=amount,
        sender=sender,
        reference=reference,
    )


def _make_family_fee(family_id, members_list):
    """Helper to create a FamilyFee."""
    return FamilyFee(
        family_id=family_id,
        total_fee=260.0,
        members=members_list,
    )


# === match_payments tests ===

def test_match_by_member_id_in_reference():
    """If reference contains a member_id, match to that member."""
    members = [
        _make_member("M001", "Alice", "1990-01-01", "2020-01-01", None, "regular"),
        _make_member("M002", "Bob", "1991-01-01", "2020-01-01", None, "regular"),
    ]
    payments = [
        _make_payment("2026-01-01", 120.0, "Alice", "M002 Beitrag"),
    ]
    family_fees = {"M001": _make_family_fee("M001", ["M001"]),
                   "M002": _make_family_fee("M002", ["M002"])}

    individual_paid, family_paid, unmatched = matching.match_payments(
        payments, members, family_fees
    )

    assert individual_paid.get("M002", 0) == 120.0
    assert individual_paid.get("M001", 0) == 0.0
    assert len(unmatched) == 0


def test_match_by_family_reference():
    """If reference contains Familie, match to family."""
    members = [
        _make_member("M001", "Parent", "1980-01-01", "2010-01-01", "F01", "regular"),
        _make_member("M002", "Child", "2015-01-01", "2018-01-01", "F01", "regular"),
    ]
    payments = [
        _make_payment("2026-01-01", 260.0, "Parent", "Familie One"),
    ]
    family_fees = {"F01": _make_family_fee("F01", ["M001", "M002"])}

    individual_paid, family_paid, unmatched = matching.match_payments(
        payments, members, family_fees
    )

    assert family_paid.get("F01", 0) == 260.0
    assert len(unmatched) == 0


def test_match_by_sender_name():
    """If no member_id or family match, try sender name matching."""
    members = [
        _make_member("M001", "John Doe", "1990-01-01", "2020-01-01", None, "regular"),
    ]
    payments = [
        _make_payment("2026-01-01", 120.0, "John Doe", "Beitrag"),
    ]
    family_fees = {"M001": _make_family_fee("M001", ["M001"])}

    individual_paid, family_paid, unmatched = matching.match_payments(
        payments, members, family_fees
    )

    assert individual_paid.get("M001", 0) == 120.0
    assert len(unmatched) == 0


def test_unmatched_payment():
    """Payment that cannot be matched goes to unmatched."""
    members = [
        _make_member("M001", "Alice", "1990-01-01", "2020-01-01", None, "regular"),
    ]
    payments = [
        _make_payment("2026-01-01", 50.0, "Unknown Person", "Spende"),
    ]
    family_fees = {"M001": _make_family_fee("M001", ["M001"])}

    individual_paid, family_paid, unmatched = matching.match_payments(
        payments, members, family_fees
    )

    assert len(unmatched) == 1
    assert unmatched[0].amount == 50.0
    assert individual_paid.get("M001", 0) == 0.0


def test_split_payments():
    """Multiple payments to the same member are summed."""
    members = [
        _make_member("M001", "John Doe", "1990-01-01", "2020-01-01", None, "regular"),
    ]
    payments = [
        _make_payment("2026-01-01", 60.0, "John Doe", "Beitrag Teil 1"),
        _make_payment("2026-02-01", 60.0, "John Doe", "Beitrag Teil 2"),
    ]
    family_fees = {"M001": _make_family_fee("M001", ["M001"])}

    individual_paid, family_paid, unmatched = matching.match_payments(
        payments, members, family_fees
    )

    assert individual_paid.get("M001", 0) == 120.0
    assert len(unmatched) == 0


def test_member_id_precedes_name_matching():
    """Member ID in reference takes precedence over name matching."""
    members = [
        _make_member("M001", "Alice", "1990-01-01", "2020-01-01", None, "regular"),
        _make_member("M002", "Bob", "1991-01-01", "2020-01-01", None, "regular"),
    ]
    payments = [
        _make_payment("2026-01-01", 120.0, "Alice", "M002 Beitrag"),
    ]
    family_fees = {"M001": _make_family_fee("M001", ["M001"]),
                   "M002": _make_family_fee("M002", ["M002"])}

    individual_paid, family_paid, unmatched = matching.match_payments(
        payments, members, family_fees
    )

    # Payment goes to M002 (member_id in reference), not M001 (sender name)
    assert individual_paid.get("M002", 0) == 120.0
    assert individual_paid.get("M001", 0) == 0.0


def test_return_type():
    """match_payments returns the correct tuple type."""
    members = [
        _make_member("M001", "Alice", "1990-01-01", "2020-01-01", None, "regular"),
    ]
    payments = [
        _make_payment("2026-01-01", 120.0, "Alice", "Beitrag"),
    ]
    family_fees = {"M001": _make_family_fee("M001", ["M001"])}

    result = matching.match_payments(payments, members, family_fees)
    assert isinstance(result, tuple)
    assert len(result) == 3
    individual_paid, family_paid, unmatched = result
    assert isinstance(individual_paid, dict)
    assert isinstance(family_paid, dict)
    assert isinstance(unmatched, list)


if __name__ == "__main__":
    test_funcs = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    passed = 0
    failed = 0
    for test_func in test_funcs:
        try:
            test_func()
            print("PASS: " + test_func.__name__)
            passed += 1
        except Exception as e:
            print("FAIL: " + test_func.__name__ + ": " + str(e))
            failed += 1
    print("RESULT passed=" + str(passed) + " failed=" + str(failed))
    sys.exit(1 if failed > 0 else 0)
