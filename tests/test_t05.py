"""Tests for T05: Fee computation."""

import csv
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.fees import (
    compute_fees,
    get_fee_class_for_date,
    round_half_up,
)


def test_round_half_up():
    """Test the round_half_up function."""
    # Round to 2 decimal places using half-up
    assert round_half_up(0.5) == 0.5
    assert round_half_up(0.55) == 0.55
    assert round_half_up(1.5) == 1.5
    assert round_half_up(60) == 60.0
    assert round_half_up(120 / 2) == 60.0
    assert round_half_up(80 / 2) == 40.0
    assert round_half_up(60 / 2) == 30.0
    assert round_half_up(40 / 2) == 20.0
    assert round_half_up(0.005) == 0.01
    assert round_half_up(0.015) == 0.02
    print("test_round_half_up: PASS")


def test_get_fee_class_honorary():
    """Test honorary status always returns 'honorary'."""
    assert get_fee_class_for_date('honorary', '1990-01-01', '2026-01-01', [], []) == 'honorary'
    assert get_fee_class_for_date('honorary', '2000-01-01', '2026-07-01', [], []) == 'honorary'
    print("test_get_fee_class_honorary: PASS")


def test_get_fee_class_youth_under_18():
    """Test youth status for members under 18."""
    assert get_fee_class_for_date('regular', '2010-06-15', '2026-01-01', [], []) == 'youth'
    assert get_fee_class_for_date('regular', '2010-06-15', '2026-06-30', [], []) == 'youth'
    print("test_get_fee_class_youth_under_18: PASS")


def test_get_fee_class_youth_becomes_18():
    """Test youth becomes adult on 18th birthday."""
    assert get_fee_class_for_date('regular', '2008-03-10', '2026-03-09', [], []) == 'youth'
    assert get_fee_class_for_date('regular', '2008-03-10', '2026-03-10', [], []) == 'adult'
    print("test_get_fee_class_youth_becomes_18: PASS")


def test_get_fee_class_student():
    """Test student status."""
    assert get_fee_class_for_date('student', '1990-01-01', '2026-01-01', [], []) == 'student'
    assert get_fee_class_for_date('student', '2000-01-01', '2026-07-01', [], []) == 'student'
    print("test_get_fee_class_student: PASS")


def test_get_fee_class_pensioner():
    """Test pensioner status."""
    assert get_fee_class_for_date('pensioner', '1960-01-01', '2026-01-01', [], []) == 'pensioner'
    assert get_fee_class_for_date('pensioner', '2000-01-01', '2026-01-01', [], []) == 'pensioner'
    print("test_get_fee_class_pensioner: PASS")


def test_get_fee_class_adult():
    """Test adult status (regular, 18-64)."""
    assert get_fee_class_for_date('regular', '1990-01-01', '2026-01-01', [], []) == 'adult'
    assert get_fee_class_for_date('regular', '1980-06-15', '2026-01-01', [], []) == 'adult'
    print("test_get_fee_class_adult: PASS")


def test_get_fee_class_pensioner_65():
    """Test pensioner status for age >= 65 with regular status."""
    assert get_fee_class_for_date('regular', '1961-01-01', '2026-01-01', [], []) == 'pensioner'
    assert get_fee_class_for_date('regular', '1961-01-02', '2026-01-01', [], []) == 'adult'
    print("test_get_fee_class_pensioner_65: PASS")


def test_compute_fees_basic():
    """Test basic fee computation."""
    members = [
        {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
         'birth_date': '1990-01-01', 'status': 'regular', 'joined': '2020-01-01',
         'left': '', 'family_id': ''},
        {'member_id': 'M002', 'first_name': 'Jane', 'last_name': 'Doe',
         'birth_date': '2005-06-15', 'status': 'regular', 'joined': '2020-01-01',
         'left': '', 'family_id': 'F001'},
    ]
    config = {
        'year': 2026,
        'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        'family_cap': 260,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, [], members)

    assert len(fees) == 2
    m001 = [f for f in fees if f['member_id'] == 'M001'][0]
    assert m001['class_h1'] == 'adult'
    assert m001['class_h2'] == 'adult'
    assert m001['fee_h1'] == '60.00'
    assert m001['fee_h2'] == '60.00'
    assert m001['fee'] == '120.00'

    m002 = [f for f in fees if f['member_id'] == 'M002'][0]
    assert m002['class_h1'] == 'adult'
    assert m002['class_h2'] == 'adult'
    assert m002['fee'] == '120.00'
    print("test_compute_fees_basic: PASS")


def test_compute_fees_with_discount():
    """Test fee computation with discount."""
    members = [
        {'member_id': 'M001', 'first_name': 'John', 'last_name': 'Doe',
         'birth_date': '1990-01-01', 'status': 'regular', 'joined': '2020-01-01',
         'left': '', 'family_id': ''},
    ]
    config = {
        'year': 2026,
        'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        'family_cap': 999999,
    }
    discounts = [{'member_id': 'M001', 'year': 2026, 'percent': 25}]

    fees = compute_fees(members, config, discounts, [], members)

    m001 = fees[0]
    assert m001['fee_h1'] == '60.00'
    assert m001['fee_h2'] == '60.00'
    assert m001['discount'] == '30.00'
    assert m001['fee'] == '90.00'
    print("test_compute_fees_with_discount: PASS")


def test_compute_fees_family_cap():
    """Test family cap reduces total fees."""
    members = [
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B',
         'birth_date': '1990-01-01', 'status': 'regular', 'joined': '2020-01-01',
         'left': '', 'family_id': 'F001'},
        {'member_id': 'M002', 'first_name': 'C', 'last_name': 'D',
         'birth_date': '1995-01-01', 'status': 'regular', 'joined': '2020-01-01',
         'left': '', 'family_id': 'F001'},
    ]
    config = {
        'year': 2026,
        'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        'family_cap': 200,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, [], members)

    total_fee = sum(float(f['fee']) for f in fees)
    assert total_fee == 200.00

    m001 = [f for f in fees if f['member_id'] == 'M001'][0]
    m002 = [f for f in fees if f['member_id'] == 'M002'][0]
    assert m002['family_reduction'] == '40.00'
    assert m001['family_reduction'] == '0.00'
    assert m002['fee'] == '80.00'
    assert m001['fee'] == '120.00'
    print("test_compute_fees_family_cap: PASS")


def test_compute_fees_half_year_active():
    """Test that members only get fees for halves they are active in."""
    members = [
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B',
         'birth_date': '1990-01-01', 'status': 'regular', 'joined': '2026-08-01',
         'left': '', 'family_id': ''},
        {'member_id': 'M002', 'first_name': 'C', 'last_name': 'D',
         'birth_date': '1990-01-01', 'status': 'regular', 'joined': '2020-01-01',
         'left': '2026-05-01', 'family_id': ''},
    ]
    config = {
        'year': 2026,
        'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        'family_cap': 999999,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, [], members)

    assert len(fees) == 2

    m001 = [f for f in fees if f['member_id'] == 'M001'][0]
    assert m001['class_h1'] == ''
    assert m001['fee_h1'] == '0.00'
    assert m001['class_h2'] == 'adult'
    assert m001['fee_h2'] == '60.00'
    assert m001['fee'] == '60.00'

    m002 = [f for f in fees if f['member_id'] == 'M002'][0]
    assert m002['class_h1'] == 'adult'
    assert m002['fee_h1'] == '60.00'
    assert m002['class_h2'] == ''
    assert m002['fee_h2'] == '0.00'
    assert m002['fee'] == '60.00'
    print("test_compute_fees_half_year_active: PASS")


def test_compute_fees_status_change():
    """Test that status changes affect half-year classes."""
    members = [
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B',
         'birth_date': '1990-01-01', 'status': 'regular', 'joined': '2020-01-01',
         'left': '', 'family_id': ''},
    ]
    changes = [
        {'change_id': '1', 'date': '2026-06-15', 'member_id': 'M001',
         'field': 'status', 'new_value': 'pensioner'},
    ]
    config = {
        'year': 2026,
        'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        'family_cap': 999999,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, changes, members)

    m001 = fees[0]
    assert m001['class_h1'] == 'adult', f"Expected adult, got {m001['class_h1']}"
    assert m001['class_h2'] == 'pensioner', f"Expected pensioner, got {m001['class_h2']}"
    assert m001['fee_h1'] == '60.00'
    assert m001['fee_h2'] == '40.00'
    print("test_compute_fees_status_change: PASS")


def test_compute_fees_output_sorted():
    """Test that output is sorted by member_id."""
    members = [
        {'member_id': 'M003', 'first_name': 'A', 'last_name': 'B',
         'birth_date': '1990-01-01', 'status': 'regular', 'joined': '2020-01-01',
         'left': '', 'family_id': ''},
        {'member_id': 'M001', 'first_name': 'C', 'last_name': 'D',
         'birth_date': '1990-01-01', 'status': 'regular', 'joined': '2020-01-01',
         'left': '', 'family_id': ''},
        {'member_id': 'M002', 'first_name': 'E', 'last_name': 'F',
         'birth_date': '1990-01-01', 'status': 'regular', 'joined': '2020-01-01',
         'left': '', 'family_id': ''},
    ]
    config = {
        'year': 2026,
        'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        'family_cap': 999999,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, [], members)
    member_ids = [f['member_id'] for f in fees]
    assert member_ids == ['M001', 'M002', 'M003']
    print("test_compute_fees_output_sorted: PASS")


def test_compute_fees_youth_joined_h2():
    """Test youth member who joined in H2."""
    members = [
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B',
         'birth_date': '2010-06-15', 'status': 'regular', 'joined': '2026-08-01',
         'left': '', 'family_id': ''},
    ]
    config = {
        'year': 2026,
        'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        'family_cap': 999999,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, [], members)

    m001 = fees[0]
    assert m001['class_h1'] == ''
    assert m001['fee_h1'] == '0.00'
    assert m001['class_h2'] == 'youth'
    assert m001['fee_h2'] == '30.00'
    assert m001['fee'] == '30.00'
    print("test_compute_fees_youth_joined_h2: PASS")


def main():
    test_round_half_up()
    test_get_fee_class_honorary()
    test_get_fee_class_youth_under_18()
    test_get_fee_class_youth_becomes_18()
    test_get_fee_class_student()
    test_get_fee_class_pensioner()
    test_get_fee_class_adult()
    test_get_fee_class_pensioner_65()
    test_compute_fees_basic()
    test_compute_fees_with_discount()
    test_compute_fees_family_cap()
    test_compute_fees_half_year_active()
    test_compute_fees_status_change()
    test_compute_fees_output_sorted()
    test_compute_fees_youth_joined_h2()
    print("All T05 tests passed!")


if __name__ == '__main__':
    main()
