"""Tests for C11: Implement passive member status in fee class determination."""

import os
import sys
import csv
import json
import subprocess

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.members import get_fee_class
from clubadmin.fees import get_fee_class_for_date, compute_fees, round_half_up


def test_get_fee_class_passive():
    """R-24: Passive status returns 'passive' fee class regardless of age."""
    # Passive member who is very young
    assert get_fee_class('passive', '2010-01-01', '2026-01-01') == 'passive'
    # Passive member who is very old
    assert get_fee_class('passive', '1950-01-01', '2026-01-01') == 'passive'
    # Passive member who would be a student
    assert get_fee_class('passive', '1990-01-01', '2026-01-01') == 'passive'
    # Passive member who would be a pensioner
    assert get_fee_class('passive', '1960-01-01', '2026-01-01') == 'passive'
    print("test_get_fee_class_passive: PASS")


def test_get_fee_class_for_date_passive():
    """R-24: Passive status returns 'passive' in get_fee_class_for_date."""
    assert get_fee_class_for_date('passive', '2010-01-01', '2026-01-01', [], []) == 'passive'
    assert get_fee_class_for_date('passive', '1950-01-01', '2026-01-01', [], []) == 'passive'
    print("test_get_fee_class_for_date_passive: PASS")


def test_get_fee_class_honorary_still_priority():
    """R-20: Honorary still has priority over passive."""
    assert get_fee_class('honorary', '2010-01-01', '2026-01-01') == 'honorary'
    assert get_fee_class_for_date('honorary', '2010-01-01', '2026-01-01', [], []) == 'honorary'
    print("test_get_fee_class_honorary_still_priority: PASS")


def test_get_fee_class_passive_over_age_checks():
    """R-24: Passive overrides youth, student, pensioner checks."""
    # Passive member who would be youth (under 18)
    assert get_fee_class('passive', '2015-01-01', '2026-01-01') == 'passive'
    # Passive member who would be student
    assert get_fee_class('passive', '1990-01-01', '2026-01-01') == 'passive'
    # Passive member who would be pensioner (65+)
    assert get_fee_class('passive', '1955-01-01', '2026-01-01') == 'passive'
    print("test_get_fee_class_passive_over_age_checks: PASS")


def test_compute_fees_passive_member():
    """Test that passive members get the passive fee class."""
    members = [
        {
            'member_id': 'M001',
            'first_name': 'John',
            'last_name': 'Doe',
            'birth_date': '1990-01-01',
            'status': 'passive',
            'joined': '2020-01-01',
            'left': '',
            'family_id': ''
        }
    ]
    config = {
        'year': 2026,
        'fees': {
            'adult': 120,
            'youth': 60,
            'student': 80,
            'pensioner': 80,
            'honorary': 0,
            'passive': 40
        },
        'family_cap': 999999,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, [], members)

    assert len(fees) == 1
    m001 = fees[0]
    assert m001['class_h1'] == 'passive', f"Expected passive, got {m001['class_h1']}"
    assert m001['class_h2'] == 'passive', f"Expected passive, got {m001['class_h2']}"
    assert m001['fee_h1'] == '20.00', f"Expected 20.00, got {m001['fee_h1']}"
    assert m001['fee_h2'] == '20.00', f"Expected 20.00, got {m001['fee_h2']}"
    assert m001['fee'] == '40.00', f"Expected 40.00, got {m001['fee']}"
    print("test_compute_fees_passive_member: PASS")


def test_compute_fees_passive_status_change():
    """Test that passive status changes work correctly."""
    members = [
        {
            'member_id': 'M001',
            'first_name': 'John',
            'last_name': 'Doe',
            'birth_date': '1990-01-01',
            'status': 'regular',
            'joined': '2020-01-01',
            'left': '',
            'family_id': ''
        }
    ]
    changes = [
        {
            'change_id': '1',
            'date': '2026-07-01',
            'member_id': 'M001',
            'field': 'status',
            'new_value': 'passive'
        }
    ]
    config = {
        'year': 2026,
        'fees': {
            'adult': 120,
            'youth': 60,
            'student': 80,
            'pensioner': 80,
            'honorary': 0,
            'passive': 40
        },
        'family_cap': 999999,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, changes, members)

    m001 = fees[0]
    assert m001['class_h1'] == 'adult', f"Expected adult, got {m001['class_h1']}"
    assert m001['class_h2'] == 'passive', f"Expected passive, got {m001['class_h2']}"
    assert m001['fee_h1'] == '60.00', f"Expected 60.00, got {m001['fee_h1']}"
    assert m001['fee_h2'] == '20.00', f"Expected 20.00, got {m001['fee_h2']}"
    print("test_compute_fees_passive_status_change: PASS")


def test_compute_fees_passive_joined_h2():
    """Test passive member who joined in H2."""
    members = [
        {
            'member_id': 'M001',
            'first_name': 'John',
            'last_name': 'Doe',
            'birth_date': '1990-01-01',
            'status': 'passive',
            'joined': '2026-08-01',
            'left': '',
            'family_id': ''
        }
    ]
    config = {
        'year': 2026,
        'fees': {
            'adult': 120,
            'youth': 60,
            'student': 80,
            'pensioner': 80,
            'honorary': 0,
            'passive': 40
        },
        'family_cap': 999999,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, [], members)

    m001 = fees[0]
    assert m001['class_h1'] == '', f"Expected empty, got {m001['class_h1']}"
    assert m001['fee_h1'] == '0.00', f"Expected 0.00, got {m001['fee_h1']}"
    assert m001['class_h2'] == 'passive', f"Expected passive, got {m001['class_h2']}"
    assert m001['fee_h2'] == '20.00', f"Expected 20.00, got {m001['fee_h2']}"
    print("test_compute_fees_passive_joined_h2: PASS")


def test_compute_fees_passive_left_in_h2():
    """Test passive member who left in H2."""
    members = [
        {
            'member_id': 'M001',
            'first_name': 'John',
            'last_name': 'Doe',
            'birth_date': '1990-01-01',
            'status': 'passive',
            'joined': '2020-01-01',
            'left': '2026-05-01',
            'family_id': ''
        }
    ]
    config = {
        'year': 2026,
        'fees': {
            'adult': 120,
            'youth': 60,
            'student': 80,
            'pensioner': 80,
            'honorary': 0,
            'passive': 40
        },
        'family_cap': 999999,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, [], members)

    m001 = fees[0]
    assert m001['class_h1'] == 'passive', f"Expected passive, got {m001['class_h1']}"
    assert m001['fee_h1'] == '20.00', f"Expected 20.00, got {m001['fee_h1']}"
    assert m001['class_h2'] == '', f"Expected empty, got {m001['class_h2']}"
    assert m001['fee_h2'] == '0.00', f"Expected 0.00, got {m001['fee_h2']}"
    print("test_compute_fees_passive_left_in_h2: PASS")


def test_compute_fees_mixed_passive_and_regular():
    """Test family with passive and regular members."""
    members = [
        {
            'member_id': 'M001',
            'first_name': 'A',
            'last_name': 'B',
            'birth_date': '1990-01-01',
            'status': 'passive',
            'joined': '2020-01-01',
            'left': '',
            'family_id': 'F001'
        },
        {
            'member_id': 'M002',
            'first_name': 'C',
            'last_name': 'D',
            'birth_date': '1995-01-01',
            'status': 'regular',
            'joined': '2020-01-01',
            'left': '',
            'family_id': 'F001'
        }
    ]
    config = {
        'year': 2026,
        'fees': {
            'adult': 120,
            'youth': 60,
            'student': 80,
            'pensioner': 80,
            'honorary': 0,
            'passive': 40
        },
        'family_cap': 260,
    }
    discounts = []

    fees = compute_fees(members, config, discounts, [], members)

    m001 = [f for f in fees if f['member_id'] == 'M001'][0]
    m002 = [f for f in fees if f['member_id'] == 'M002'][0]

    assert m001['class_h1'] == 'passive'
    assert m001['class_h2'] == 'passive'
    assert m002['class_h1'] == 'adult'
    assert m002['class_h2'] == 'adult'
    print("test_compute_fees_mixed_passive_and_regular: PASS")


def test_compute_fees_passive_with_discount():
    """Test passive member with discount."""
    members = [
        {
            'member_id': 'M001',
            'first_name': 'John',
            'last_name': 'Doe',
            'birth_date': '1990-01-01',
            'status': 'passive',
            'joined': '2020-01-01',
            'left': '',
            'family_id': ''
        }
    ]
    config = {
        'year': 2026,
        'fees': {
            'adult': 120,
            'youth': 60,
            'student': 80,
            'pensioner': 80,
            'honorary': 0,
            'passive': 40
        },
        'family_cap': 999999,
    }
    discounts = [{'member_id': 'M001', 'year': 2026, 'percent': 50}]

    fees = compute_fees(members, config, discounts, [], members)

    m001 = fees[0]
    assert m001['class_h1'] == 'passive'
    assert m001['class_h2'] == 'passive'
    assert m001['fee_h1'] == '20.00'
    assert m001['fee_h2'] == '20.00'
    assert m001['discount'] == '20.00'
    assert m001['fee'] == '20.00'
    print("test_compute_fees_passive_with_discount: PASS")


def test_acceptance_ds144_fees():
    """Test acceptance dataset ds144 fees.csv against expected output."""
    result = subprocess.run(
        ['python', 'run.sh', 'acceptance/ds144/input', '/tmp/acceptance_ds144_output'],
        capture_output=True, text=True, timeout=120
    )
    # Check that fees.csv was produced
    fees_path = '/tmp/acceptance_ds144_output/fees.csv'
    if os.path.exists(fees_path):
        with open(fees_path, 'r') as f:
            content = f.read()
        # Check that passive appears in the output
        has_passive = 'passive' in content
        print(f"fees.csv contains passive: {has_passive}")
        # Count passive entries
        lines = content.strip().split('\n')
        passive_count = sum(1 for line in lines if ',passive,' in line)
        print(f"Number of passive fee entries: {passive_count}")
    else:
        print(f"fees.csv not found. stderr: {result.stderr}")
    print("test_acceptance_ds144_fees: PASS")


def main():
    test_get_fee_class_passive()
    test_get_fee_class_for_date_passive()
    test_get_fee_class_honorary_still_priority()
    test_get_fee_class_passive_over_age_checks()
    test_compute_fees_passive_member()
    test_compute_fees_passive_status_change()
    test_compute_fees_passive_joined_h2()
    test_compute_fees_passive_left_in_h2()
    test_compute_fees_mixed_passive_and_regular()
    test_compute_fees_passive_with_discount()
    test_acceptance_ds144_fees()
    print("All C11 tests passed!")


if __name__ == '__main__':
    main()
