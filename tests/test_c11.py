"""Tests for C11: Passive member fee class computation."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date
from clubadmin.data_types import Member
from clubadmin.fees import get_fee_class, get_fee_class_for_period


def run_tests():
    """Run all tests for C11."""
    test_get_fee_class_passive()
    test_get_fee_class_passive_before_youth()
    test_get_fee_class_passive_before_student()
    test_get_fee_class_passive_before_pensioner()
    test_get_fee_class_passive_before_adult()
    test_get_fee_class_passive_after_honorary()
    test_get_fee_class_passive_status_change()
    test_get_fee_class_for_period_passive()
    print("PASS test_c11.py")
    return True


def _make_member(member_id='M001', birth_date='1980-01-01', status='regular',
                 family_id='F001', joined='2020-01-01', left=''):
    return Member(
        member_id=member_id, first_name='Test', last_name='Person',
        birth_date=birth_date, street='Street 1', zip='1234',
        city='City', email='test@example.ch', iban='',
        family_id=family_id, status=status, joined=joined, left=left
    )


def test_get_fee_class_passive():
    """A passive member gets class 'passive' regardless of age."""
    m = _make_member(status='passive')
    assert get_fee_class(m, '2026-01-01') == 'passive'
    assert get_fee_class(m, '2026-07-01') == 'passive'


def test_get_fee_class_passive_before_youth():
    """Passive status takes priority over youth class."""
    m = _make_member(birth_date='2010-06-15', status='passive')
    # Even though the member is under 18, passive should win
    assert get_fee_class(m, '2026-01-01') == 'passive'


def test_get_fee_class_passive_before_student():
    """Passive status takes priority over student class."""
    m = _make_member(status='passive')
    assert get_fee_class(m, '2026-01-01') == 'passive'


def test_get_fee_class_passive_before_pensioner():
    """Passive status takes priority over pensioner class."""
    m = _make_member(birth_date='1961-01-01', status='passive')
    # Even though the member is 65 and would be pensioner, passive wins
    assert get_fee_class(m, '2026-01-01') == 'passive'


def test_get_fee_class_passive_before_adult():
    """Passive status takes priority over adult class."""
    m = _make_member(status='passive')
    assert get_fee_class(m, '2026-01-01') == 'passive'


def test_get_fee_class_passive_after_honorary():
    """Honorary still takes priority over passive."""
    m = _make_member(status='honorary')
    assert get_fee_class(m, '2026-01-01') == 'honorary'
    assert get_fee_class(m, '2026-07-01') == 'honorary'


def test_get_fee_class_passive_status_change():
    """Status changes to/from passive work correctly."""
    m = _make_member(status='regular')
    changes = [
        {'change_id': 'C1', 'date': '2026-03-01', 'member_id': 'M001', 'field': 'status', 'new_value': 'passive'},
    ]
    # Before the change date, should be regular (adult)
    assert get_fee_class(m, '2026-02-28', changes) == 'adult'
    # On and after the change date, should be passive
    assert get_fee_class(m, '2026-03-01', changes) == 'passive'
    assert get_fee_class(m, '2026-07-01', changes) == 'passive'


def test_get_fee_class_for_period_passive():
    """get_fee_class_for_period works correctly for passive members."""
    m = _make_member(status='passive')
    assert get_fee_class_for_period(m, 2026, date(2026, 1, 1), date(2026, 6, 30)) == 'passive'
    assert get_fee_class_for_period(m, 2026, date(2026, 7, 1), date(2026, 12, 31)) == 'passive'


if __name__ == '__main__':
    run_tests()
