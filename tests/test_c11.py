#!/usr/bin/env python3
"""Tests for C11: R-20 - Extend fee class to handle passive members.

Implements:
- R-20: Extended to include passive status
- R-24: Passive member status
"""

import os
import sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.fees import compute_fees, _round2, _fmt, _get_class_for_day
from club_admin.datatypes import FeeRecord


def _make_member(member_id, birth_date, status, family_id, joined, left):
    """Helper to create a member dict-like object."""
    return type('Member', (), {
        'member_id': member_id,
        'birth_date': birth_date,
        'status': status,
        'family_id': family_id,
        'joined': joined,
        'left': left,
    })()


def test_class_passive():
    """Test R-20/R-24: Passive members get class 'passive' regardless of age."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'passive',
        'birth_date': '1950-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1950-01-01', 'passive', 'F001', '2020-01-01', '')]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120, 'youth': 60}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'passive'
    assert fees[0].class_h2 == 'passive'
    assert fees[0].fee_h1 == 20.0  # 40 / 2
    assert fees[0].fee_h2 == 20.0
    assert fees[0].fee == 40.0


def test_class_passive_young():
    """Test R-24: Passive status overrides age (youth member stays passive)."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'passive',
        'birth_date': '2010-06-15', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '2010-06-15', 'passive', 'F001', '2020-01-01', '')]
    config = {'year': 2026, 'fees': {'passive': 40, 'youth': 60, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 1
    # Passive status should override youth, even though the member is young
    assert fees[0].class_h1 == 'passive'
    assert fees[0].class_h2 == 'passive'
    assert fees[0].fee == 40.0


def test_class_passive_old():
    """Test R-24: Passive status overrides pensioner age."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'passive',
        'birth_date': '1940-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1940-01-01', 'passive', 'F001', '2020-01-01', '')]
    config = {'year': 2026, 'fees': {'passive': 40, 'pensioner': 80, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 1
    # Passive status should override pensioner, even though the member is old
    assert fees[0].class_h1 == 'passive'
    assert fees[0].class_h2 == 'passive'
    assert fees[0].fee == 40.0


def test_class_honorary_overrides_passive():
    """Test R-20: Honorary check comes before passive check."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'honorary',
        'birth_date': '1950-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1950-01-01', 'honorary', 'F001', '2020-01-01', '')]
    config = {'year': 2026, 'fees': {'honorary': 0, 'passive': 40, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'honorary'
    assert fees[0].class_h2 == 'honorary'
    assert fees[0].fee == 0.0


def test_status_change_to_passive():
    """Test R-21: Status change to passive affects class in H2."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1980-06-15', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1980-06-15', 'regular', 'F001', '2020-01-01', '')]
    changes_df = pd.DataFrame([{
        'change_id': 1, 'date': '2026-06-23',
        'member_id': 'M001', 'field': 'status', 'new_value': 'passive'
    }])
    config = {'year': 2026, 'fees': {'adult': 120, 'passive': 40}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': changes_df,
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 1
    # H1: on 2026-01-01, status was regular, age 45 -> adult
    assert fees[0].class_h1 == 'adult'
    # H2: on 2026-07-01, status changed to passive
    assert fees[0].class_h2 == 'passive'
    assert fees[0].fee_h1 == 60.0  # 120 / 2
    assert fees[0].fee_h2 == 20.0  # 40 / 2
    assert fees[0].fee == 80.0


def test_status_change_from_passive():
    """Test R-21: Status change from passive affects class."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'passive',
        'birth_date': '1980-06-15', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1980-06-15', 'passive', 'F001', '2020-01-01', '')]
    changes_df = pd.DataFrame([{
        'change_id': 1, 'date': '2026-06-23',
        'member_id': 'M001', 'field': 'status', 'new_value': 'student'
    }])
    config = {'year': 2026, 'fees': {'passive': 40, 'student': 80, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': changes_df,
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 1
    # H1: on 2026-01-01, status was passive -> passive
    assert fees[0].class_h1 == 'passive'
    # H2: on 2026-07-01, status changed to student
    assert fees[0].class_h2 == 'student'
    assert fees[0].fee_h1 == 20.0  # 40 / 2
    assert fees[0].fee_h2 == 40.0  # 80 / 2
    assert fees[0].fee == 60.0


def test_passive_fee_from_config():
    """Test that passive fee comes from config.json."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'passive',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', '')]
    config = {'year': 2026, 'fees': {'passive': 60, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'passive'
    assert fees[0].class_h2 == 'passive'
    assert fees[0].fee_h1 == 30.0  # 60 / 2
    assert fees[0].fee_h2 == 30.0
    assert fees[0].fee == 60.0


def test_passive_half_year():
    """Test passive member in only H2."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'passive',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2026-07-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1980-01-01', 'passive', 'F001', '2026-07-01', '')]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == ''
    assert fees[0].class_h2 == 'passive'
    assert fees[0].fee_h1 == 0.0
    assert fees[0].fee_h2 == 20.0
    assert fees[0].fee == 20.0


def test_passive_member_in_family_cap():
    """Test that passive members count towards family cap (unlike honorary)."""
    orig_df = pd.DataFrame([
        {
            'member_id': 'M001', 'status': 'passive',
            'birth_date': '1980-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        },
        {
            'member_id': 'M002', 'status': 'regular',
            'birth_date': '1982-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        }
    ])
    members_data = [
        _make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1982-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 2
    # Total raw = 40 (passive) + 120 (adult) = 160, cap = 100, excess = 60
    # M002 is younger (born 1982), so M002 gets reduced first
    # M002 reduction = min(60, 120) = 60
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    assert m001.family_reduction == 0.0
    assert m001.fee == 40.0
    assert m002.family_reduction == 60.0
    assert m002.fee == 60.0


def test_honorary_not_in_family_cap():
    """Test that honorary members count with 0 towards family cap."""
    orig_df = pd.DataFrame([
        {
            'member_id': 'M001', 'status': 'honorary',
            'birth_date': '1950-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        },
        {
            'member_id': 'M002', 'status': 'regular',
            'birth_date': '1982-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        }
    ])
    members_data = [
        _make_member('M001', '1950-01-01', 'honorary', 'F001', '2020-01-01', ''),
        _make_member('M002', '1982-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'honorary': 0, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 2
    # Total raw = 0 (honorary) + 120 (adult) = 120, cap = 100, excess = 20
    # M002 is only non-honorary member, gets reduced
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    assert m001.family_reduction == 0.0
    assert m001.fee == 0.0
    assert m002.family_reduction == 20.0
    assert m002.fee == 100.0


def test_fee_record_type():
    """Test that compute_fees returns FeeRecord objects."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'passive',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', '')]
    config = {'year': 2026, 'fees': {'passive': 40}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 1
    assert isinstance(fees[0], FeeRecord)


def test_class_passive_sorting():
    """Test that passive members are included and sorted correctly."""
    orig_df = pd.DataFrame([
        {
            'member_id': 'M003', 'status': 'passive',
            'birth_date': '1980-01-01', 'family_id': 'F003',
            'joined': '2020-01-01', 'left': ''
        },
        {
            'member_id': 'M001', 'status': 'regular',
            'birth_date': '1980-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        },
        {
            'member_id': 'M002', 'status': 'passive',
            'birth_date': '1980-01-01', 'family_id': 'F002',
            'joined': '2020-01-01', 'left': ''
        }
    ])
    members_data = [
        _make_member('M003', '1980-01-01', 'passive', 'F003', '2020-01-01', ''),
        _make_member('M001', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'passive', 'F002', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 3
    ids = [f.member_id for f in fees]
    assert ids == ['M001', 'M002', 'M003']
    assert fees[0].class_h1 == 'adult'
    assert fees[1].class_h1 == 'passive'
    assert fees[2].class_h1 == 'passive'


def main():
    """Run all tests and print results."""
    import sys
    tests = [
        test_class_passive,
        test_class_passive_young,
        test_class_passive_old,
        test_class_honorary_overrides_passive,
        test_status_change_to_passive,
        test_status_change_from_passive,
        test_passive_fee_from_config,
        test_passive_half_year,
        test_passive_member_in_family_cap,
        test_honorary_not_in_family_cap,
        test_fee_record_type,
        test_class_passive_sorting,
    ]
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            failed += 1
            print(f"FAIL {test.__name__}: {e}")
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)

if __name__ == "__main__":
    main()
