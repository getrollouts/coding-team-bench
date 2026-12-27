#!/usr/bin/env python3
"""Tests for C12cb: R-23 - Verify honorary and passive both skipped in family cap.

This ticket verifies that both honorary and passive members are skipped when
distributing family cap excess reduction (R-23).

Honorary members count 0 towards cap (their fee is 0).
Passive members count their fee towards cap but get 0 reduction.

Test cases:
1. Family with honorary(0), passive(40), and regular(120), cap=100:
   total=160, excess=60, only regular gets reduced to 60.00
2. Verify both honorary and passive have family_reduction=0
3. Verify only non-passive, non-honorary members absorb the reduction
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


def test_honorary_passive_regular_single_regular_absorbs():
    """Test case from ticket C12cb description.

    Family with honorary(0), passive(40), and regular(120), cap=100:
    - total=160, excess=60
    - only regular gets reduced to 60.00
    - both honorary and passive have family_reduction=0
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

    # Verify both honorary and passive have family_reduction=0
    assert m001.family_reduction == 0.0, \
        f"Expected M001 (honorary) family_reduction=0.0, got {m001.family_reduction}"
    assert m001.fee == 0.0, \
        f"Expected M001 (honorary) fee=0.0, got {m001.fee}"

    assert m002.family_reduction == 0.0, \
        f"Expected M002 (passive) family_reduction=0.0, got {m002.family_reduction}"
    assert m002.fee == 40.0, \
        f"Expected M002 (passive) fee=40.0, got {m002.fee}"

    # Verify only regular absorbs the reduction
    assert m003.family_reduction == 60.0, \
        f"Expected M003 (regular) family_reduction=60.0, got {m003.family_reduction}"
    assert m003.fee == 60.0, \
        f"Expected M003 (regular) fee=60.0, got {m003.fee}"

    # Total family fee should equal cap
    total = m001.fee + m002.fee + m003.fee
    assert abs(total - 100.0) < 0.01, \
        f"Expected total family fee=100.0, got {total}"


def test_honorary_and_passive_both_skipped():
    """Verify both honorary and passive have family_reduction=0.

    This is the core requirement of C12cb: both honorary and passive
    members should have family_reduction=0, and only non-passive,
    non-honorary members absorb the reduction.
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

    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]

    # Both honorary and passive should have family_reduction=0
    assert m001.family_reduction == 0.0
    assert m002.family_reduction == 0.0

    # Only non-passive, non-honorary members absorb the reduction
    assert m003.family_reduction == 60.0
    assert m003.fee == 60.0


def test_only_non_passive_non_honorary_absorb_reduction():
    """Verify that only non-passive, non-honorary members absorb the reduction.

    In a family with multiple regular members, the reduction should be
    distributed among regular members only (skipping honorary and passive).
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
            'birth_date': '1985-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        },
        {
            'member_id': 'M004', 'status': 'regular',
            'birth_date': '1990-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        }
    ])
    members_data = [
        _make_member('M001', '1950-01-01', 'honorary', 'F001', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M003', '1985-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M004', '1990-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'honorary': 0, 'passive': 40, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 4

    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    m004 = [f for f in fees if f.member_id == 'M004'][0]

    # Honorary and passive should have 0 reduction
    assert m001.family_reduction == 0.0, \
        f"Expected M001 (honorary) family_reduction=0.0, got {m001.family_reduction}"
    assert m002.family_reduction == 0.0, \
        f"Expected M002 (passive) family_reduction=0.0, got {m002.family_reduction}"

    # Regular members absorb the reduction
    # Total = 0 + 40 + 120 + 120 = 280, cap = 100, excess = 180
    # Sorted by youngest: M004 (1990), M003 (1985), M002 (1980), M001 (1950)
    # M004 (youngest regular) gets 120 reduction (to 0), excess = 60
    # M003 gets 60 reduction (to 60), excess = 0
    assert m004.family_reduction == 120.0, \
        f"Expected M004 family_reduction=120.0, got {m004.family_reduction}"
    assert m004.fee == 0.0, \
        f"Expected M004 fee=0.0, got {m004.fee}"
    assert m003.family_reduction == 60.0, \
        f"Expected M003 family_reduction=60.0, got {m003.family_reduction}"
    assert m003.fee == 60.0, \
        f"Expected M003 fee=60.0, got {m003.fee}"

    # Total family fee should equal cap
    total = m001.fee + m002.fee + m003.fee + m004.fee
    assert abs(total - 100.0) < 0.01, \
        f"Expected total family fee=100.0, got {total}"


def main():
    """Run all tests and print results."""
    tests = [
        test_honorary_passive_regular_single_regular_absorbs,
        test_honorary_and_passive_both_skipped,
        test_only_non_passive_non_honorary_absorb_reduction,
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
