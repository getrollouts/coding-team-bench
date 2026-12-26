#!/usr/bin/env python3
"""Tests for C12b: R-23 - Skip passive members in family cap excess reduction distribution.

This ticket verifies:
1. Passive members are skipped in the family cap reduction distribution loop
2. Passive members' fees remain unchanged (family_reduction = 0)
3. Both honorary and passive members are skipped together
4. The fix ensures only non-passive, non-honorary members absorb the reduction

Implements R-23: Passive members are skipped when distributing the family cap reduction,
just like honorary members.
"""

import os
import sys
import csv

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


def test_passive_skipped_in_reduction():
    """Verify that passive members are skipped in the family cap reduction distribution.

    Passive members should NOT receive any family_reduction. The excess should be
    distributed only to non-passive, non-honorary members.
    """
    import pandas as pd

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
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]

    # Passive member should have 0 reduction
    assert m001.family_reduction == 0.0, f"Expected M001 family_reduction=0.0, got {m001.family_reduction}"
    assert m001.fee == 40.0, f"Expected M001 fee=40.0, got {m001.fee}"
    # Total: 40 (passive) + 120 (adult) = 160, excess = 60
    assert m002.family_reduction == 60.0, f"Expected M002 family_reduction=60.0, got {m002.family_reduction}"
    assert m002.fee == 60.0, f"Expected M002 fee=60.0, got {m002.fee}"


def test_passive_fee_unchanged_by_cap():
    """Verify that passive members' final fee equals their raw fee (no family cap reduction)."""
    import pandas as pd

    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'status': 'passive', 'birth_date': '1980-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'status': 'regular', 'birth_date': '1982-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'status': 'regular', 'birth_date': '1985-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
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
    m001 = [f for f in fees if f.member_id == 'M001'][0]

    assert m001.family_reduction == 0.0
    assert m001.fee == 40.0
    assert m001.fee == m001.fee_h1 + m001.fee_h2


def test_honorary_and_passive_both_skipped():
    """Verify that both honorary and passive members are skipped in family cap reduction."""
    import pandas as pd

    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'status': 'honorary', 'birth_date': '1950-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'status': 'passive', 'birth_date': '1980-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'status': 'regular', 'birth_date': '1982-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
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

    assert m001.family_reduction == 0.0
    assert m001.fee == 0.0
    assert m002.family_reduction == 0.0
    assert m002.fee == 40.0
    # Total: 0 + 40 + 120 = 160, excess = 60
    assert m003.family_reduction == 60.0
    assert m003.fee == 60.0


def test_passive_included_in_family_cap_sum():
    """Verify that passive members ARE included in the family cap sum."""
    import pandas as pd

    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'status': 'passive', 'birth_date': '1980-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    members_data = [
        _make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert fees[0].family_reduction == 0.0
    assert fees[0].fee == 40.0


def test_multiple_passive_members():
    """Verify that multiple passive members in a family are all skipped."""
    import pandas as pd

    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'status': 'passive', 'birth_date': '1980-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'status': 'passive', 'birth_date': '1985-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'status': 'regular', 'birth_date': '1990-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    members_data = [
        _make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1985-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M003', '1990-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]

    assert m001.family_reduction == 0.0
    assert m001.fee == 40.0
    assert m002.family_reduction == 0.0
    assert m002.fee == 40.0
    # Total: 40 + 40 + 120 = 200, excess = 100
    assert m003.family_reduction == 100.0
    assert m003.fee == 20.0


def test_passive_with_discount_not_reduced():
    """Verify that passive members with discount are not further reduced by family cap."""
    import pandas as pd

    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'status': 'passive', 'birth_date': '1980-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'status': 'regular', 'birth_date': '1982-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    members_data = [
        _make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1982-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    discounts_data = pd.DataFrame([
        {'member_id': 'M001', 'year': '2026', 'percent': 50.0}
    ])
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': discounts_data}

    fees = compute_fees(data)
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]

    # M001: passive, 40 raw, 50% discount = 20 after discount
    # M002: adult, 120 raw, no discount = 120 after discount
    # Total after discount: 20 + 120 = 140, cap = 100, excess = 40
    assert m001.family_reduction == 0.0
    assert m001.fee == 20.0
    assert m002.family_reduction == 40.0
    assert m002.fee == 80.0


def main():
    """Run all tests and print results."""
    tests = [
        test_passive_skipped_in_reduction,
        test_passive_fee_unchanged_by_cap,
        test_honorary_and_passive_both_skipped,
        test_passive_included_in_family_cap_sum,
        test_multiple_passive_members,
        test_passive_with_discount_not_reduced,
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
