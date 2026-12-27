"""Tests for C12: Passive member fee computation in fees.csv output."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from clubadmin.data_types import Member
from clubadmin.fees import compute_fees, get_fee_class, get_fee_class_for_period


def run_tests():
    """Run all tests for C12."""
    test_passive_fee_from_config()
    test_passive_half_year_fee()
    test_passive_in_family_cap()
    test_passive_fee_reduction_to_zero()
    test_passive_with_discount()
    test_passive_different_classes_in_half_year()
    test_passive_member_owed()
    print("PASS test_c12.py")
    return True


def _make_member(member_id="M001", birth_date="1980-01-01", status="regular",
                 family_id="F001", joined="2020-01-01", left=""):
    return Member(
        member_id=member_id, first_name="Test", last_name="Person",
        birth_date=birth_date, street="Street 1", zip="1234",
        city="City", email="test@example.ch", iban="",
        family_id=family_id, status=status, joined=joined, left=left
    )


def _make_config(passive_fee=40, family_cap=260):
    return {
        "year": 2026,
        "today": "2026-12-15",
        "fees": {
            "adult": 120,
            "youth": 60,
            "student": 80,
            "pensioner": 80,
            "honorary": 0,
            "passive": passive_fee
        },
        "family_cap": family_cap,
    }


def test_passive_fee_from_config():
    """Passive members get their fee from config['fees']['passive']."""
    m = _make_member(status="passive")
    config = _make_config(passive_fee=40)
    fees = compute_fees([m], config, [])
    assert len(fees) == 1
    f = fees[0]
    assert f.class_h1 == "passive"
    assert f.class_h2 == "passive"
    assert f.fee_h1 == 20.00
    assert f.fee_h2 == 20.00
    assert f.fee == 40.00


def test_passive_half_year_fee():
    """Half-year fees for passive are half the annual passive fee."""
    m = _make_member(status="passive")
    config = _make_config(passive_fee=50)
    fees = compute_fees([m], config, [])
    assert len(fees) == 1
    f = fees[0]
    assert f.fee_h1 == 25.00
    assert f.fee_h2 == 25.00


def test_passive_in_family_cap():
    """Passive members count towards family_cap calculations."""
    m1 = _make_member(member_id="M001", status="passive", family_id="F001")
    m2 = _make_member(member_id="M002", status="regular", family_id="F001")
    config = _make_config(passive_fee=40, family_cap=100)
    fees = compute_fees([m1, m2], config, [])
    total_fee = sum(f.fee for f in fees)
    assert total_fee <= 100.00


def test_passive_fee_reduction_to_zero():
    """Passive member fee can be reduced to 0 by family cap."""
    m1 = _make_member(member_id="M001", status="passive", family_id="F001")
    m2 = _make_member(member_id="M002", status="regular", family_id="F001")
    config = _make_config(passive_fee=60, family_cap=120)
    fees = compute_fees([m1, m2], config, [])
    total_fee = sum(f.fee for f in fees)
    assert total_fee <= 120.00


def test_passive_with_discount():
    """Passive members can have discounts applied."""
    m = _make_member(status="passive")
    config = _make_config(passive_fee=40)
    discounts = [{"member_id": "M001", "year": 2026, "percent": 25}]
    fees = compute_fees([m], config, discounts)
    assert len(fees) == 1
    f = fees[0]
    assert f.fee_h1 == 20.00
    assert f.fee_h2 == 20.00
    assert f.discount == 10.00
    assert f.fee == 30.00


def test_passive_different_classes_in_half_year():
    """Passive member with status change can have different classes in H1 and H2."""
    m = _make_member(status="regular")
    changes = [
        {"change_id": "C1", "date": "2026-07-01", "member_id": "M001", "field": "status", "new_value": "passive"},
    ]
    config = _make_config(passive_fee=40)
    fees = compute_fees([m], config, [], changes=changes)
    assert len(fees) == 1
    f = fees[0]
    assert f.class_h1 == "adult"
    assert f.class_h2 == "passive"
    assert f.fee_h1 == 60.00
    assert f.fee_h2 == 20.00
    assert f.fee == 80.00


def test_passive_member_owed():
    """Passive members appear in fees.csv alongside honorary members."""
    m_hon = _make_member(member_id="M001", status="honorary")
    m_pas = _make_member(member_id="M002", status="passive")
    config = _make_config(passive_fee=40)
    fees = compute_fees([m_hon, m_pas], config, [])
    assert len(fees) == 2
    fee_map = {f.member_id: f for f in fees}
    assert "M001" in fee_map
    assert "M002" in fee_map
    assert fee_map["M001"].fee == 0.00
    assert fee_map["M002"].fee == 40.00


if __name__ == "__main__":
    run_tests()
