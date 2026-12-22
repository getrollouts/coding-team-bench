#!/usr/bin/env python3
"""Unit tests for public functions in DESIGN.md where SPEC.md gives exact values.

Tests fee calculation (fees per member and family) and payment matching.
These tests import the actual kasse modules.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from decimal import Decimal
from kasse.models import Member, BankPayment


def _make_member(member_id, name, birth_date, address, email, joined, family_id, status):
    return Member(
        member_id=member_id,
        name=name,
        birth_date=birth_date,
        address=address,
        email=email,
        joined=joined,
        family_id=family_id,
        status=status,
    )


def test_calculate_fees_adult_regular():
    """Adult regular member pays 120."""
    from kasse.fees import calculate_fees
    members = [_make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2015-01-01", None, "regular")]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("120"), f"Expected 120, got {result['M001']}"


def test_calculate_fees_child_under_18():
    """Child under 18 pays 60."""
    from kasse.fees import calculate_fees
    members = [_make_member("M001", "Lea Huber", "2012-05-09", "Addr", "", "2018-03-15", None, "regular")]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("60"), f"Expected 60, got {result['M001']}"


def test_calculate_fees_student():
    """Student pays 80."""
    from kasse.fees import calculate_fees
    members = [_make_member("M001", "Jonas Keller", "2003-04-25", "Addr", "j@e.ch", "2022-09-01", None, "student")]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("80"), f"Expected 80, got {result['M001']}"


def test_calculate_fees_pensioner():
    """Pensioner pays 80."""
    from kasse.fees import calculate_fees
    members = [_make_member("M001", "Sandra Meier", "1957-09-02", "Addr", "", "2003-01-01", None, "pensioner")]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("80"), f"Expected 80, got {result['M001']}"


def test_calculate_fees_honorary():
    """Honorary member pays 0."""
    from kasse.fees import calculate_fees
    members = [_make_member("M001", "Ruth Brunner", "1948-12-11", "Addr", "", "1975-05-01", None, "honorary")]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("0"), f"Expected 0, got {result['M001']}"


def test_calculate_fees_half_year_joining_after_june():
    """Adult joining after June 30 pays half (60)."""
    from kasse.fees import calculate_fees
    members = [_make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2026-07-01", None, "regular")]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("60"), f"Expected 60, got {result['M001']}"


def test_calculate_fees_half_year_joining_student():
    """Student joining after June 30 pays half (40)."""
    from kasse.fees import calculate_fees
    members = [_make_member("M001", "Thomas Huber", "1982-07-30", "Addr", "t@e.ch", "2026-08-15", None, "student")]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("40"), f"Expected 40, got {result['M001']}"


def test_calculate_fees_joining_on_june_30_full_fee():
    """Adult joining on June 30 pays full fee (120)."""
    from kasse.fees import calculate_fees
    members = [_make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2026-06-30", None, "regular")]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("120"), f"Expected 120, got {result['M001']}"


def test_calculate_fees_child_half_year():
    """Child joining after June 30 pays half (30)."""
    from kasse.fees import calculate_fees
    members = [_make_member("M001", "Nico Huber", "2015-11-21", "Addr", "", "2026-09-01", None, "regular")]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("30"), f"Expected 30, got {result['M001']}"


def test_calculate_fees_pensioner_half_year():
    """Pensioner joining after June 30 pays half (40)."""
    from kasse.fees import calculate_fees
    members = [_make_member("M001", "Lea Huber", "2012-05-09", "Addr", "", "2026-09-01", None, "pensioner")]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("40"), f"Expected 40, got {result['M001']}"


def test_calculate_fees_family_cap():
    """Family cap: 4 adults = 480, capped at 260, reduced proportionally."""
    from kasse.fees import calculate_fees
    members = [
        _make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2015-02-01", "F01", "regular"),
        _make_member("M002", "Thomas Huber", "1982-07-30", "Addr", "t@e.ch", "2015-02-01", "F01", "regular"),
        _make_member("M003", "Lea Huber", "2012-05-09", "Addr", "", "2018-03-15", "F01", "regular"),
        _make_member("M004", "Nico Huber", "2015-11-21", "Addr", "", "2021-04-01", "F01", "regular"),
    ]
    result = calculate_fees(members, 2026)
    assert result["M001"] == Decimal("65"), f"Expected 65, got {result['M001']}"
    assert result["M002"] == Decimal("65"), f"Expected 65, got {result['M002']}"
    assert result["M003"] == Decimal("65"), f"Expected 65, got {result['M003']}"
    assert result["M004"] == Decimal("65"), f"Expected 65, got {result['M004']}"


def test_calculate_fees_family_cap_mixed():
    """Family: 2 adults (120+120=240) + 1 student (80) = 320, capped at 260."""
    from kasse.fees import calculate_fees
    members = [
        _make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2015-02-01", "F01", "regular"),
        _make_member("M002", "Thomas Huber", "1982-07-30", "Addr", "t@e.ch", "2015-02-01", "F01", "regular"),
        _make_member("M003", "Lea Huber", "2012-05-09", "Addr", "", "2018-03-15", "F01", "student"),
    ]
    result = calculate_fees(members, 2026)
    expected_m001 = (Decimal("260") * Decimal("120")) / Decimal("320")
    expected_m002 = expected_m001
    expected_m003 = (Decimal("260") * Decimal("80")) / Decimal("320")
    assert result["M001"] == expected_m001, f"Expected {expected_m001}, got {result['M001']}"
    assert result["M002"] == expected_m002, f"Expected {expected_m002}, got {result['M002']}"
    assert result["M003"] == expected_m003, f"Expected {expected_m003}, got {result['M003']}"


def test_calculate_fees_family_no_cap_needed():
    """Family with 2 adults + 1 child: 120+120+60=300 > 260, cap applies."""
    from kasse.fees import calculate_fees
    members = [
        _make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2015-02-01", "F01", "regular"),
        _make_member("M002", "Thomas Huber", "1982-07-30", "Addr", "t@e.ch", "2015-02-01", "F01", "regular"),
        _make_member("M003", "Lea Huber", "2012-05-09", "Addr", "", "2018-03-15", "F01", "regular"),
    ]
    result = calculate_fees(members, 2026)
    expected_each = (Decimal("260") * Decimal("120")) / Decimal("360")
    assert result["M001"] == expected_each, f"Expected {expected_each}, got {result['M001']}"
    assert result["M002"] == expected_each, f"Expected {expected_each}, got {result['M002']}"
    assert result["M003"] == expected_each, f"Expected {expected_each}, got {result['M003']}"


def test_match_payments_member_id_reference():
    """Member ID in reference takes priority."""
    from kasse.matching import match_payments
    members = [
        _make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2015-02-01", None, "regular"),
        _make_member("M002", "Thomas Huber", "1982-07-30", "Addr", "t@e.ch", "2015-02-01", None, "student"),
    ]
    payments = [
        BankPayment(date="2026-01-15", amount=Decimal("120"), sender="Thomas Huber", reference="Beitrag M001"),
        BankPayment(date="2026-02-15", amount=Decimal("80"), sender="Anna Huber", reference="Beitrag M002"),
    ]
    fee_map = {"M001": Decimal("120"), "M002": Decimal("80")}
    paid_map, unmatched = match_payments(payments, members, fee_map)
    assert paid_map["M001"] == Decimal("120"), f"Expected 120, got {paid_map.get('M001')}"
    assert paid_map["M002"] == Decimal("80"), f"Expected 80, got {paid_map.get('M002')}"


def test_match_payments_split_payments():
    """Split payments to the same member are summed."""
    from kasse.matching import match_payments
    members = [
        _make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2015-02-01", None, "regular"),
    ]
    payments = [
        BankPayment(date="2026-01-15", amount=Decimal("50"), sender="Anna Huber", reference="Beitrag Teil 1"),
        BankPayment(date="2026-02-15", amount=Decimal("50"), sender="Anna Huber", reference="Beitrag Teil 2"),
        BankPayment(date="2026-03-15", amount=Decimal("50"), sender="Anna Huber", reference="Beitrag Teil 3"),
    ]
    fee_map = {"M001": Decimal("120")}
    paid_map, unmatched = match_payments(payments, members, fee_map)
    assert paid_map["M001"] == Decimal("150"), f"Expected 150, got {paid_map.get('M001')}"


def test_match_payments_overpayment_capped():
    """Overpayment is capped at owed amount."""
    from kasse.matching import match_payments
    members = [
        _make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2015-02-01", None, "regular"),
    ]
    payments = [
        BankPayment(date="2026-01-15", amount=Decimal("200"), sender="Anna Huber", reference="Beitrag"),
    ]
    fee_map = {"M001": Decimal("120")}
    paid_map, unmatched = match_payments(payments, members, fee_map)
    assert paid_map["M001"] == Decimal("120"), f"Expected 120 (capped), got {paid_map.get('M001')}"


def test_match_payments_unmatched():
    """Unmatched payments are recorded."""
    from kasse.matching import match_payments
    members = [
        _make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2015-02-01", None, "regular"),
    ]
    payments = [
        BankPayment(date="2026-01-15", amount=Decimal("50"), sender="Unknown Person", reference="Spende"),
    ]
    fee_map = {"M001": Decimal("120")}
    paid_map, unmatched = match_payments(payments, members, fee_map)
    assert len(unmatched) == 1, f"Expected 1 unmatched, got {len(unmatched)}"


def test_match_payments_family_payment():
    """Family payment with 'Familie' in reference."""
    from kasse.matching import match_payments
    members = [
        _make_member("M001", "Anna Huber", "1984-03-12", "Addr", "a@e.ch", "2015-02-01", "F01", "regular"),
        _make_member("M002", "Thomas Huber", "1982-07-30", "Addr", "t@e.ch", "2015-02-01", "F01", "regular"),
    ]
    payments = [
        BankPayment(date="2026-03-01", amount=Decimal("200"), sender="Thomas Huber", reference="Familie Huber"),
    ]
    fee_map = {"M001": Decimal("65"), "M002": Decimal("65")}
    paid_map, unmatched = match_payments(payments, members, fee_map)
    assert paid_map["M001"] == Decimal("65"), f"Expected 65, got {paid_map.get('M001')}"
    assert paid_map["M002"] == Decimal("65"), f"Expected 65, got {paid_map.get('M002')}"
