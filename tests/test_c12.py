#!/usr/bin/env python3
"""Tests for C12ca: R-23 - Verify passive members behavior in family cap reduction.

This ticket verifies the family cap reduction behavior for passive members.
Passive members count their full fee towards the family cap sum. The excess
is distributed starting with the youngest member, skipping only honorary members.

Test cases:
1. Family with one passive (fee 40) and one regular adult (fee 120), cap=100:
   passive gets 0 reduction (youngest is regular), adult gets 60 reduction
2. Family with one passive and two regulars, excess distributed starting youngest
3. Verify passive member's fee when not reduced vs reduced

The key behavior: passive members are NOT skipped in the reduction distribution.
Only honorary members are skipped. Passive members can receive family_reduction
if they are among the youngest in the family and the cap is exceeded.

This ticket verifies consistency with acceptance data where M6430 (passive)
correctly gets family_reduction=40.00 and fee=0.00.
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


def test_passive_one_passive_one_regular():
    """Test case 1: family with one passive and one regular adult.

    Family cap = 100. Passive fee = 40, regular fee = 120. Total = 160.
    Excess = 60. M001 (passive, born 1980) is older than M002 (regular, born 1982).
    Youngest first: M002 gets reduced first.
    M002 (adult, 120) absorbs all excess (60), M001 (passive) gets 0 reduction.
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

    # M002 (born 1982, youngest) gets reduced first
    assert m002.family_reduction == 60.0, \
        f"Expected M002 family_reduction=60.0, got {m002.family_reduction}"
    assert m002.fee == 60.0, \
        f"Expected M002 fee=60.0, got {m002.fee}"
    # M001 (passive, born 1980, older) - still gets reduced because only honorary is skipped
    # Wait - M001 is passive, born 1980. M002 is regular, born 1982.
    # M002 is youngest. M002 absorbs 60 reduction (excess=60, fee=120, so 60 remains).
    # Excess is now 0, so M001 gets 0 reduction.
    assert m001.family_reduction == 0.0, \
        f"Expected M001 family_reduction=0.0, got {m001.family_reduction}"
    assert m001.fee == 40.0, \
        f"Expected M001 fee=40.0, got {m001.fee}"

    # Total family fee should equal cap
    total = m001.fee + m002.fee
    assert abs(total - 100.0) < 0.01, \
        f"Expected total family fee=100.0, got {total}"


def test_passive_two_regulars():
    """Test case 2: family with one passive and two regulars.

    Family cap = 100. Passive fee = 40, regular1 fee = 120, regular2 fee = 120.
    Total = 280. Excess = 180.
    Sorted by youngest first: M003 (born 1985), M002 (born 1982), M001 (born 1980).
    M003 gets 120 reduction (to 0), remaining excess = 60.
    M002 gets 60 reduction (to 60), remaining excess = 0.
    M001 gets 0 reduction.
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

    # M003 (born 1985, youngest) gets reduced first
    assert m003.family_reduction == 120.0, \
        f"Expected M003 family_reduction=120.0, got {m003.family_reduction}"
    assert m003.fee == 0.0, \
        f"Expected M003 fee=0.0, got {m003.fee}"

    # M002 (born 1982, middle) gets remaining excess (60)
    assert m002.family_reduction == 60.0, \
        f"Expected M002 family_reduction=60.0, got {m002.family_reduction}"
    assert m002.fee == 60.0, \
        f"Expected M002 fee=60.0, got {m002.fee}"

    # M001 (passive, born 1980, oldest) - only honorary is skipped
    # But excess is already 0, so M001 gets 0 reduction anyway
    assert m001.family_reduction == 0.0, \
        f"Expected M001 family_reduction=0.0, got {m001.family_reduction}"
    assert m001.fee == 40.0, \
        f"Expected M001 fee=40.0, got {m001.fee}"

    # Total family fee should equal cap
    total = m001.fee + m002.fee + m003.fee
    assert abs(total - 100.0) < 0.01, \
        f"Expected total family fee=100.0, got {total}"


def test_passive_youngest_in_family():
    """Test that passive member who is youngest in family gets reduced.

    This matches the acceptance data scenario where M6430 (passive, born 2020)
    is the youngest in F013 and gets reduced.
    """
    orig_df = pd.DataFrame([
        {
            'member_id': 'M001', 'status': 'passive',
            'birth_date': '2020-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        },
        {
            'member_id': 'M002', 'status': 'regular',
            'birth_date': '1980-01-01', 'family_id': 'F001',
            'joined': '2020-01-01', 'left': ''
        }
    ])
    members_data = [
        _make_member('M001', '2020-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 2

    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]

    # M001 (passive, born 2020, youngest) gets reduced first
    # Excess = 40 + 120 - 100 = 60
    # M001 fee = 40, so gets 40 reduction (to 0)
    # Remaining excess = 20
    # M002 (regular, born 1980) gets 20 reduction
    assert m001.family_reduction == 40.0, \
        f"Expected M001 family_reduction=40.0, got {m001.family_reduction}"
    assert m001.fee == 0.0, \
        f"Expected M001 fee=0.0, got {m001.fee}"
    assert m002.family_reduction == 20.0, \
        f"Expected M002 family_reduction=20.0, got {m002.family_reduction}"
    assert m002.fee == 100.0, \
        f"Expected M002 fee=100.0, got {m002.fee}"

    # Total family fee should equal cap
    total = m001.fee + m002.fee
    assert abs(total - 100.0) < 0.01, \
        f"Expected total family fee=100.0, got {total}"


def test_passive_fee_unchanged_when_under_cap():
    """Test that passive member's fee is unchanged when family cap is not exceeded.

    When the total family fee is under the cap, no member gets reduced.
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
    # High cap so no reduction needed
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 500}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]

    # No reduction needed
    assert m001.family_reduction == 0.0
    assert m001.fee == 40.0
    assert m002.family_reduction == 0.0
    assert m002.fee == 120.0


def test_passive_with_honorary():
    """Test that only honorary members are skipped in reduction.

    Both honorary and passive members count towards the family cap sum,
    but only honorary members are skipped in the reduction distribution.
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

    # M001 (honorary, fee=0) - skipped in reduction
    # M002 (passive, born 1980, fee=40) - NOT skipped, but youngest
    # M003 (regular, born 1982, fee=120)
    # Total = 0 + 40 + 120 = 160, excess = 60
    # Sorted by youngest: M003 (1982), M002 (1980), M001 (1950)
    # M003 gets 60 reduction first (youngest), excess = 0
    # M002 gets 0 reduction
    # M001 gets 0 reduction (skipped anyway)
    assert m003.family_reduction == 60.0, \
        f"Expected M003 family_reduction=60.0, got {m003.family_reduction}"
    assert m003.fee == 60.0, \
        f"Expected M003 fee=60.0, got {m003.fee}"
    assert m002.family_reduction == 0.0, \
        f"Expected M002 family_reduction=0.0, got {m002.family_reduction}"
    assert m002.fee == 40.0, \
        f"Expected M002 fee=40.0, got {m002.fee}"
    assert m001.family_reduction == 0.0
    assert m001.fee == 0.0


def test_passive_multiple_regulars_distributed():
    """Test that excess is distributed among all members starting youngest.

    Passive members can be reduced if they are among the youngest.
    """
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'status': 'passive', 'birth_date': '2020-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'status': 'regular', 'birth_date': '1990-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'status': 'regular', 'birth_date': '1985-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M004', 'status': 'regular', 'birth_date': '1980-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    members_data = [
        _make_member('M001', '2020-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1990-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M003', '1985-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M004', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 4

    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    m004 = [f for f in fees if f.member_id == 'M004'][0]

    # Total = 40 + 120 + 120 + 120 = 400, cap = 100, excess = 300
    # Sorted by youngest: M001 (2020), M002 (1990), M003 (1985), M004 (1980)
    # M001 (passive, fee=40) gets 40 reduction (to 0), excess = 260
    # M002 (regular, fee=120) gets 120 reduction (to 0), excess = 140
    # M003 (regular, fee=120) gets 120 reduction (to 0), excess = 20
    # M004 (regular, fee=120) gets 20 reduction (to 100), excess = 0
    assert m001.family_reduction == 40.0, \
        f"Expected M001 family_reduction=40.0, got {m001.family_reduction}"
    assert m001.fee == 0.0, \
        f"Expected M001 fee=0.0, got {m001.fee}"
    assert m002.family_reduction == 120.0, \
        f"Expected M002 family_reduction=120.0, got {m002.family_reduction}"
    assert m002.fee == 0.0, \
        f"Expected M002 fee=0.0, got {m002.fee}"
    assert m003.family_reduction == 120.0, \
        f"Expected M003 family_reduction=120.0, got {m003.family_reduction}"
    assert m003.fee == 0.0, \
        f"Expected M003 fee=0.0, got {m003.fee}"
    assert m004.family_reduction == 20.0, \
        f"Expected M004 family_reduction=20.0, got {m004.family_reduction}"
    assert m004.fee == 100.0, \
        f"Expected M004 fee=100.0, got {m004.fee}"

    # Total family fee should equal cap
    total = m001.fee + m002.fee + m003.fee + m004.fee
    assert abs(total - 100.0) < 0.01, \
        f"Expected total family fee=100.0, got {total}"


def test_no_family_cap_for_non_family():
    """Test that members without family_id are not affected by family cap."""
    members_data = [
        _make_member('M001', '2000-01-01', 'regular', '', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'regular', '', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '2000-01-01', 'status': 'regular', 'family_id': '', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': '', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    for f in fees:
        assert f.family_reduction == 0.0, \
            f"{f.member_id} should not have family_reduction"
        assert f.fee == 120.0, \
            f"{f.member_id} should have fee=120.0"


def main():
    """Run all tests and print results."""
    tests = [
        test_passive_one_passive_one_regular,
        test_passive_two_regulars,
        test_passive_youngest_in_family,
        test_passive_fee_unchanged_when_under_cap,
        test_passive_with_honorary,
        test_passive_multiple_regulars_distributed,
        test_no_family_cap_for_non_family,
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
