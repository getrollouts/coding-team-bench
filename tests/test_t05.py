"""Tests for T05: Fee computation (F-10)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from clubadmin.data_types import Member, Fee, Config
from clubadmin.fees import compute_fees, get_fee_class, get_fee_class_for_period


def run_tests():
    """Run all tests for T05."""
    test_get_fee_class_honorary()
    test_get_fee_class_adult()
    test_get_fee_class_youth()
    test_get_fee_class_student()
    test_get_fee_class_pensioner_status()
    test_get_fee_class_pensioner_age()
    test_get_fee_class_birthday()
    test_get_fee_class_for_period_inactive()
    test_compute_fees_basic()
    test_compute_fees_honorary()
    test_compute_fees_with_discount()
    test_compute_fees_family_cap()
    print("PASS test_t05.py")
    return True


def _make_config():
    return Config(
        year=2026,
        today='2026-06-15',
        fees={'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        family_cap=260,
        due_date='2026-03-31',
        collection_date='2027-01-15',
        creditor={'name': 'Club', 'iban': 'CH00 0000 0000 0000 0000 0'},
        return_fee=5.0,
        reminder_fees={'1': 0, '2': 10, '3': 20}
    )


def _make_member(member_id='M001', birth_date='1980-01-01', status='regular',
                 family_id='F001', joined='2020-01-01', left=''):
    return Member(
        member_id=member_id, first_name='Test', last_name='Person',
        birth_date=birth_date, street='Street 1', zip='1234',
        city='City', email='test@example.ch', iban='',
        family_id=family_id, status=status, joined=joined, left=left
    )


def test_get_fee_class_honorary():
    m = _make_member(status='honorary')
    assert get_fee_class(m, '2026-01-01') == 'honorary'
    assert get_fee_class(m, '2026-07-01') == 'honorary'


def test_get_fee_class_adult():
    m = _make_member()
    assert get_fee_class(m, '2026-01-01') == 'adult'
    assert get_fee_class(m, '2026-07-01') == 'adult'


def test_get_fee_class_youth():
    m = _make_member(birth_date='2010-06-15')
    assert get_fee_class(m, '2026-01-01') == 'youth'
    assert get_fee_class(m, '2026-06-14') == 'youth'
    assert get_fee_class(m, '2026-06-15') == 'youth'
    assert get_fee_class(m, '2027-06-14') == 'youth'


def test_get_fee_class_student():
    m = _make_member(status='student')
    assert get_fee_class(m, '2026-01-01') == 'student'


def test_get_fee_class_pensioner_status():
    m = _make_member(status='pensioner')
    assert get_fee_class(m, '2026-01-01') == 'pensioner'


def test_get_fee_class_pensioner_age():
    m = _make_member(birth_date='1961-01-01')
    assert get_fee_class(m, '2026-01-01') == 'pensioner'
    assert get_fee_class(m, '2025-12-31') == 'adult'


def test_get_fee_class_birthday():
    m = _make_member(birth_date='1980-06-15')
    assert get_fee_class(m, '2026-06-14') == 'adult'
    assert get_fee_class(m, '2026-06-15') == 'adult'


def test_get_fee_class_for_period_inactive():
    m = _make_member(joined='2026-07-01')
    assert get_fee_class_for_period(m, 2026, date(2026, 1, 1), date(2026, 6, 30)) is None
    assert get_fee_class_for_period(m, 2026, date(2026, 7, 1), date(2026, 12, 31)) == 'adult'


def test_compute_fees_basic():
    config = _make_config()
    m1 = _make_member()
    fees = compute_fees([m1], config, [])
    assert len(fees) == 1
    assert fees[0].member_id == 'M001'
    assert fees[0].year == 2026
    assert fees[0].class_h1 == 'adult'
    assert fees[0].class_h2 == 'adult'
    assert fees[0].fee_h1 == 60.0
    assert fees[0].fee_h2 == 60.0
    assert fees[0].discount == 0.0
    assert fees[0].family_reduction == 0.0
    assert fees[0].fee == 120.0


def test_compute_fees_honorary():
    config = _make_config()
    m1 = _make_member(status='honorary')
    fees = compute_fees([m1], config, [])
    assert len(fees) == 1
    assert fees[0].member_id == 'M001'
    assert fees[0].class_h1 == 'honorary'
    assert fees[0].class_h2 == 'honorary'
    assert fees[0].fee_h1 == 0.0
    assert fees[0].fee_h2 == 0.0
    assert fees[0].fee == 0.0


def test_compute_fees_with_discount():
    config = _make_config()
    m1 = _make_member()
    discounts = [{'member_id': 'M001', 'year': 2026, 'percent': 10}]
    fees = compute_fees([m1], config, discounts)
    assert len(fees) == 1
    assert fees[0].discount == 12.0
    assert fees[0].fee == 108.0


def test_compute_fees_family_cap():
    config = Config(
        year=2026,
        today='2026-06-15',
        fees={'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        family_cap=200,
        due_date='2026-03-31',
        collection_date='2027-01-15',
        creditor={'name': 'Club', 'iban': 'CH00 0000 0000 0000 0000 0'},
        return_fee=5.0,
        reminder_fees={'1': 0, '2': 10, '3': 20}
    )
    m1 = _make_member(member_id='M001', birth_date='1980-01-01', family_id='F001')
    m2 = _make_member(member_id='M002', birth_date='1985-01-01', family_id='F001')
    fees = compute_fees([m1, m2], config, [])
    assert len(fees) == 2
    m002_fee = [f for f in fees if f.member_id == 'M002'][0]
    m001_fee = [f for f in fees if f.member_id == 'M001'][0]
    assert m002_fee.family_reduction == 40.0
    assert m002_fee.fee == 80.0
    assert m001_fee.family_reduction == 0.0
    assert m001_fee.fee == 120.0


if __name__ == '__main__':
    run_tests()
