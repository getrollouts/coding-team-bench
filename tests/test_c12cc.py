#!/usr/bin/env python3
"""Tests for C12cc: R-23 - Verify multiple passive members and complex family scenarios.

This ticket tests complex family cap scenarios with multiple passive members
and interspersed regular members.

Based on acceptance data behavior: passive members count their fee towards
the family cap sum AND can be reduced (they are NOT skipped in reduction
distribution, unlike honorary members).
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


def test_multiple_passive_members_in_family():
    """Test case 1: multiple passive members in a family.
    
    Family with 3 passive members and 2 regular (adult) members.
    Passive members participate in reduction starting from youngest.
    """
    members_data = [
        _make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1990-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M003', '1970-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M004', '2000-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M005', '1985-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '1980-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1990-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'birth_date': '1970-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M004', 'birth_date': '2000-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M005', 'birth_date': '1985-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120, 'youth': 60}, 'family_cap': 200}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 5

    # All members are adults or passive:
    # M001 (passive, 40), M002 (passive, 40), M003 (passive, 40),
    # M004 (adult, 120), M005 (adult, 120)
    # Total = 360, cap=200, excess=160
    # Sorted by youngest: M004(2000), M002(1990), M005(1985), M001(1980), M003(1970)
    # M004 gets 120 (fee->0), excess=40
    # M002 gets 40 (fee->0), excess=0
    m004 = [f for f in fees if f.member_id == 'M004'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m005 = [f for f in fees if f.member_id == 'M005'][0]
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]

    assert m004.family_reduction == 120.0, f"M004 reduction: {m004.family_reduction}"
    assert m004.fee == 0.0, f"M004 fee: {m004.fee}"
    assert m002.family_reduction == 40.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 0.0, f"M002 fee: {m002.fee}"
    assert m005.family_reduction == 0.0, f"M005 reduction: {m005.family_reduction}"
    assert m005.fee == 120.0, f"M005 fee: {m005.fee}"
    assert m001.family_reduction == 0.0, f"M001 reduction: {m001.family_reduction}"
    assert m001.fee == 40.0, f"M001 fee: {m001.fee}"
    assert m003.family_reduction == 0.0, f"M003 reduction: {m003.family_reduction}"
    assert m003.fee == 40.0, f"M003 fee: {m003.fee}"

    total = sum(f.fee for f in fees)
    assert abs(total - 200.0) < 0.01, f"Total: {total}"


def test_mixed_honorary_passive_regular_interspersed():
    """Test case 2: mixed family with honorary, passive, and regular members.
    
    Passive members interspersed with younger/older regular members.
    Youngest members get reduced first (including passive members).
    """
    members_data = [
        _make_member('M001', '1950-01-01', 'honorary', 'F001', '2020-01-01', ''),
        _make_member('M002', '1995-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M003', '1985-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M004', '2000-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M005', '1970-01-01', 'passive', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '1950-01-01', 'status': 'honorary', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1995-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'birth_date': '1985-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M004', 'birth_date': '2000-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M005', 'birth_date': '1970-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'honorary': 0, 'passive': 40, 'adult': 120, 'youth': 60}, 'family_cap': 250}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 5

    # All regular members are adults (ages 26, 41):
    # M001 (honorary, 0), M002 (passive, 40), M003 (adult, 120),
    # M004 (adult, 120), M005 (passive, 40)
    # Total = 320, cap=250, excess=70
    # Sorted by youngest: M004(2000), M002(1995), M003(1985), M005(1970), M001(1950)
    # M004 gets 70 (fee->50), excess=0
    m004 = [f for f in fees if f.member_id == 'M004'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    m005 = [f for f in fees if f.member_id == 'M005'][0]
    m001 = [f for f in fees if f.member_id == 'M001'][0]

    assert m004.family_reduction == 70.0, f"M004 reduction: {m004.family_reduction}"
    assert m004.fee == 50.0, f"M004 fee: {m004.fee}"
    assert m002.family_reduction == 0.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 40.0, f"M002 fee: {m002.fee}"
    assert m003.family_reduction == 0.0, f"M003 reduction: {m003.family_reduction}"
    assert m003.fee == 120.0, f"M003 fee: {m003.fee}"
    assert m005.family_reduction == 0.0, f"M005 reduction: {m005.family_reduction}"
    assert m005.fee == 40.0, f"M005 fee: {m005.fee}"
    assert m001.family_reduction == 0.0, f"M001 reduction: {m001.family_reduction}"
    assert m001.fee == 0.0, f"M001 fee: {m001.fee}"

    total = sum(f.fee for f in fees)
    assert abs(total - 250.0) < 0.01, f"Total: {total}"


def test_cascading_reduction_with_passives():
    """Test case 3: reduction cascades when excess > single member's fee.
    
    Multiple reductions needed, passive members interspersed.
    """
    members_data = [
        _make_member('M001', '1960-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '2005-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M003', '1975-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M004', '1990-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M005', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '1960-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '2005-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'birth_date': '1975-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M004', 'birth_date': '1990-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M005', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120, 'youth': 60}, 'family_cap': 200}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 5

    # All regular members are adults (ages 21, 36, 46):
    # M001 (passive, 40), M002 (adult, 120), M003 (passive, 40),
    # M004 (adult, 120), M005 (adult, 120)
    # Total = 440, cap=200, excess=240
    # Sorted by youngest: M002(2005), M004(1990), M005(1980), M003(1975), M001(1960)
    # M002 gets 120 (fee->0), excess=120
    # M004 gets 120 (fee->0), excess=0
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m004 = [f for f in fees if f.member_id == 'M004'][0]
    m005 = [f for f in fees if f.member_id == 'M005'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    m001 = [f for f in fees if f.member_id == 'M001'][0]

    assert m002.family_reduction == 120.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 0.0, f"M002 fee: {m002.fee}"
    assert m004.family_reduction == 120.0, f"M004 reduction: {m004.family_reduction}"
    assert m004.fee == 0.0, f"M004 fee: {m004.fee}"
    assert m005.family_reduction == 0.0, f"M005 reduction: {m005.family_reduction}"
    assert m005.fee == 120.0, f"M005 fee: {m005.fee}"
    assert m003.family_reduction == 0.0, f"M003 reduction: {m003.family_reduction}"
    assert m003.fee == 40.0, f"M003 fee: {m003.fee}"
    assert m001.family_reduction == 0.0, f"M001 reduction: {m001.family_reduction}"
    assert m001.fee == 40.0, f"M001 fee: {m001.fee}"

    total = sum(f.fee for f in fees)
    assert abs(total - 200.0) < 0.01, f"Total: {total}"


def test_passive_youngest_absorbs_large_excess():
    """Test that a passive member who is youngest can absorb a large excess."""
    members_data = [
        _make_member('M001', '2010-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1970-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '2010-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1970-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 50}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 2

    # M001 (passive, 40), M002 (adult, 120)
    # Total = 160, cap=50, excess=110
    # Sorted by youngest: M001(2010), M002(1970)
    # M001 gets 40 (fee->0), excess=70
    # M002 gets 70 (fee->50), excess=0
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]

    assert m001.family_reduction == 40.0, f"M001 reduction: {m001.family_reduction}"
    assert m001.fee == 0.0, f"M001 fee: {m001.fee}"
    assert m002.family_reduction == 70.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 50.0, f"M002 fee: {m002.fee}"

    total = m001.fee + m002.fee
    assert abs(total - 50.0) < 0.01, f"Total: {total}"


def test_passive_between_regular_members():
    """Test passive member interspersed between younger and older regular members."""
    members_data = [
        _make_member('M001', '1990-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M002', '2000-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M003', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '2000-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 200}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 3

    # All regular members are adults (ages 36, 46):
    # M001 (adult, 120), M002 (passive, 40), M003 (adult, 120)
    # Total = 280, cap=200, excess=80
    # Sorted by youngest: M002(2000), M001(1990), M003(1980)
    # M002 gets 40 (fee->0), excess=40
    # M001 gets 40 (fee->80), excess=0
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]

    assert m002.family_reduction == 40.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 0.0, f"M002 fee: {m002.fee}"
    assert m001.family_reduction == 40.0, f"M001 reduction: {m001.family_reduction}"
    assert m001.fee == 80.0, f"M001 fee: {m001.fee}"
    assert m003.family_reduction == 0.0, f"M003 reduction: {m003.family_reduction}"
    assert m003.fee == 120.0, f"M003 fee: {m003.fee}"

    total = m001.fee + m002.fee + m003.fee
    assert abs(total - 200.0) < 0.01, f"Total: {total}"


def main():
    """Run all tests and print results."""
    tests = [
        test_multiple_passive_members_in_family,
        test_mixed_honorary_passive_regular_interspersed,
        test_cascading_reduction_with_passives,
        test_passive_youngest_absorbs_large_excess,
        test_passive_between_regular_members,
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
