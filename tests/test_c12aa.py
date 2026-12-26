#!/usr/bin/env python3
"""Tests for C12aa: R-23 - Skip passive members in family cap reduction distribution.

Implements:
- R-23: Family cap - passive members are skipped when applying the excess reduction,
  just like honorary members.
"""

import os
import sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.fees import compute_fees, _round2, _fmt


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


def test_passive_member_in_family_cap():
    """Test that passive members are skipped in family cap reduction (R-23).
    
    With cap=100, passive(40)+adult(120)=160, excess=60.
    M001(passive) should have family_reduction=0.0 and fee=40.0.
    M002(adult) should have family_reduction=60.0 and fee=60.0.
    """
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
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    assert m001.family_reduction == 0.0, f"Expected M001 family_reduction=0.0, got {m001.family_reduction}"
    assert m001.fee == 40.0, f"Expected M001 fee=40.0, got {m001.fee}"
    assert m002.family_reduction == 60.0, f"Expected M002 family_reduction=60.0, got {m002.family_reduction}"
    assert m002.fee == 60.0, f"Expected M002 fee=60.0, got {m002.fee}"


def test_passive_member_not_reduced_when_excess_larger():
    """Test that passive members are skipped even when excess is large enough to reduce them.
    
    With cap=100, passive(40)+adult(120)+adult(120)=280, excess=180.
    M001(passive) should have family_reduction=0.0 and fee=40.0 (skipped).
    M003(adult, born 1985, youngest) should have family_reduction=120.0 and fee=0.0.
    M002(adult, born 1982, middle) should have family_reduction=60.0 and fee=60.0.
    """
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
        },
        {
            'member_id': 'M003', 'status': 'regular',
            'birth_date': '1985-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        }
    ])
    members_data = [
        _make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1982-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M003', '1985-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 3
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    # M001 is passive, should be skipped
    assert m001.family_reduction == 0.0, f"Expected M001 family_reduction=0.0, got {m001.family_reduction}"
    assert m001.fee == 40.0, f"Expected M001 fee=40.0, got {m001.fee}"
    # M003 is youngest, gets reduced first (120)
    assert m003.family_reduction == 120.0, f"Expected M003 family_reduction=120.0, got {m003.family_reduction}"
    assert m003.fee == 0.0, f"Expected M003 fee=0.0, got {m003.fee}"
    # M002 gets remaining excess (60)
    assert m002.family_reduction == 60.0, f"Expected M002 family_reduction=60.0, got {m002.family_reduction}"
    assert m002.fee == 60.0, f"Expected M002 fee=60.0, got {m002.fee}"


def test_passive_and_honorary_both_skipped():
    """Test that both passive and honorary members are skipped in family cap.
    
    With cap=100, honorary(0)+passive(40)+adult(120)=160, excess=60.
    M001(honorary) should have family_reduction=0.0 and fee=0.0.
    M002(passive) should have family_reduction=0.0 and fee=40.0.
    M003(adult) should have family_reduction=60.0 and fee=60.0.
    """
    orig_df = pd.DataFrame([
        {
            'member_id': 'M001', 'status': 'honorary',
            'birth_date': '1950-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        },
        {
            'member_id': 'M002', 'status': 'passive',
            'birth_date': '1980-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        },
        {
            'member_id': 'M003', 'status': 'regular',
            'birth_date': '1982-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        }
    ])
    members_data = [
        _make_member('M001', '1950-01-01', 'honorary', 'F001', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M003', '1982-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'honorary': 0, 'passive': 40, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 3
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    assert m001.family_reduction == 0.0, f"Expected M001 family_reduction=0.0, got {m001.family_reduction}"
    assert m001.fee == 0.0, f"Expected M001 fee=0.0, got {m001.fee}"
    assert m002.family_reduction == 0.0, f"Expected M002 family_reduction=0.0, got {m002.family_reduction}"
    assert m002.fee == 40.0, f"Expected M002 fee=40.0, got {m002.fee}"
    assert m003.family_reduction == 60.0, f"Expected M003 family_reduction=60.0, got {m003.family_reduction}"
    assert m003.fee == 60.0, f"Expected M003 fee=60.0, got {m003.fee}"


def test_passive_fee_unchanged():
    """Test that passive member's fee is not affected by family cap reduction."""
    orig_df = pd.DataFrame([
        {
            'member_id': 'M001', 'status': 'passive',
            'birth_date': '1980-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        }
    ])
    members_data = [
        _make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].family_reduction == 0.0
    assert fees[0].fee == 40.0


def main():
    """Run all tests and print results."""
    import sys
    tests = [
        test_passive_member_in_family_cap,
        test_passive_member_not_reduced_when_excess_larger,
        test_passive_and_honorary_both_skipped,
        test_passive_fee_unchanged,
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
