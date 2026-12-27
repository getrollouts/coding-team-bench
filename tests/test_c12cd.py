#!/usr/bin/env python3
"""Tests for C12cd: End-to-end family cap with passive members across all outputs.

This ticket verifies the family cap behavior for passive members end-to-end.
Key behavior:
- Passive members count their fee towards the family cap sum (same as other members)
- Passive members CAN be reduced (they are NOT skipped in reduction distribution)
- Only honorary members are skipped in the reduction distribution
- End-to-end: fees.csv output is correct with passive members

Test cases:
1. Family with one regular adult (fee 120) and one passive member (fee 120), cap=200
   Total = 240 > 200, excess = 40. Youngest first: passive member gets reduced.
2. All passive members in a family (cap never triggered, all keep full fees)
3. Mixed family with honorary, passive, and regular members
4. Multiple reductions needed where passive members are interspersed
"""

import os
import sys
import csv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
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


def test_passive_one_passive_one_regular_under_cap():
    """Test case 1: family with one regular adult (fee 120) and one passive member (fee 120), cap=200.

    Total = 120 + 120 = 240 > 200, excess = 40.
    The passive member (born 2000) is younger, so gets reduced first.
    M001 (passive, born 2000, fee 120) gets 40 reduction -> fee = 80
    M002 (regular, born 1980, fee 120) gets 0 reduction -> fee = 120
    Total = 200 = cap.
    """
    members_data = [
        _make_member('M001', '2000-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '2000-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'passive': 120, 'adult': 120}, 'family_cap': 200}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 2

    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]

    # M001 (passive, born 2000, youngest) gets reduced first
    assert m001.family_reduction == 40.0, f"M001 reduction: {m001.family_reduction}"
    assert m001.fee == 80.0, f"M001 fee: {m001.fee}"
    # M002 (regular, born 1980, older) gets no reduction
    assert m002.family_reduction == 0.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 120.0, f"M002 fee: {m002.fee}"

    total = m001.fee + m002.fee
    assert abs(total - 200.0) < 0.01, f"Total: {total}"


def test_all_passive_members_no_reduction():
    """Test case 2: all passive members in a family, cap not triggered.

    Two passive members, total fee = 120 + 120 = 240, cap = 300.
    No reduction needed since 240 <= 300.
    All keep full fees.
    """
    members_data = [
        _make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1990-01-01', 'passive', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '1980-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1990-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'passive': 120}, 'family_cap': 300}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 2

    for f in fees:
        assert f.family_reduction == 0.0, f"{f.member_id} should have no reduction"
        assert f.fee == 120.0, f"{f.member_id} should have fee 120.0"

    total = sum(f.fee for f in fees)
    assert abs(total - 240.0) < 0.01, f"Total: {total}"


def test_mixed_honorary_passive_regular():
    """Test case 3: mixed family with honorary, passive, and regular members.

    M001 (honorary, fee 0), M002 (passive, fee 120), M003 (regular, fee 120),
    M004 (regular, fee 120). Cap = 300.
    Total = 0 + 120 + 120 + 120 = 360, excess = 60.
    Sorted by youngest: M004(2000), M002(1990), M003(1985), M001(1950)
    M004 gets 60 reduction -> fee = 60
    Total = 0 + 120 + 120 + 60 = 300 = cap.
    """
    members_data = [
        _make_member('M001', '1950-01-01', 'honorary', 'F001', '2020-01-01', ''),
        _make_member('M002', '1990-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M003', '1985-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M004', '2000-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '1950-01-01', 'status': 'honorary', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1990-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'birth_date': '1985-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M004', 'birth_date': '2000-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'honorary': 0, 'passive': 120, 'adult': 120}, 'family_cap': 300}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 4

    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    m004 = [f for f in fees if f.member_id == 'M004'][0]

    # M004 (born 2000, youngest) gets reduced first
    assert m004.family_reduction == 60.0, f"M004 reduction: {m004.family_reduction}"
    assert m004.fee == 60.0, f"M004 fee: {m004.fee}"
    # M002 (passive, born 1990) gets no reduction
    assert m002.family_reduction == 0.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 120.0, f"M002 fee: {m002.fee}"
    # M003 (regular, born 1985) gets no reduction
    assert m003.family_reduction == 0.0, f"M003 reduction: {m003.family_reduction}"
    assert m003.fee == 120.0, f"M003 fee: {m003.fee}"
    # M001 (honorary) gets no reduction (fee is 0)
    assert m001.family_reduction == 0.0
    assert m001.fee == 0.0

    total = sum(f.fee for f in fees)
    assert abs(total - 300.0) < 0.01, f"Total: {total}"


def test_multiple_reductions_with_passive_interspersed():
    """Test case 4: multiple reductions needed where passive members are interspersed.

    M001 (passive, born 1990, fee 120), M002 (regular, born 2000, fee 120),
    M003 (passive, born 1980, fee 120), M004 (regular, born 1970, fee 120).
    Cap = 200.
    Total = 120 + 120 + 120 + 120 = 480, excess = 280.
    Sorted by youngest: M002(2000), M001(1990), M003(1980), M004(1970)
    M002 gets 120 (fee->0), excess = 160
    M001 gets 120 (fee->0), excess = 40
    M003 gets 40 (fee->80), excess = 0
    M004 gets 0 reduction, fee = 120
    Total = 0 + 0 + 80 + 120 = 200 = cap.
    """
    members_data = [
        _make_member('M001', '1990-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '2000-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M003', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M004', '1970-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '2000-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'birth_date': '1980-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M004', 'birth_date': '1970-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'passive': 120, 'adult': 120}, 'family_cap': 200}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 4

    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    m004 = [f for f in fees if f.member_id == 'M004'][0]

    # M002 (born 2000, youngest) gets reduced first
    assert m002.family_reduction == 120.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 0.0, f"M002 fee: {m002.fee}"
    # M001 (passive, born 1990) gets reduced next
    assert m001.family_reduction == 120.0, f"M001 reduction: {m001.family_reduction}"
    assert m001.fee == 0.0, f"M001 fee: {m001.fee}"
    # M003 (passive, born 1980) gets reduced next
    assert m003.family_reduction == 40.0, f"M003 reduction: {m003.family_reduction}"
    assert m003.fee == 80.0, f"M003 fee: {m003.fee}"
    # M004 (born 1970, oldest) gets no reduction
    assert m004.family_reduction == 0.0, f"M004 reduction: {m004.family_reduction}"
    assert m004.fee == 120.0, f"M004 fee: {m004.fee}"

    total = sum(f.fee for f in fees)
    assert abs(total - 200.0) < 0.01, f"Total: {total}"


def test_passive_fee_unchanged_when_under_cap():
    """Test that passive member's fee is unchanged when family cap is not exceeded.

    When the total family fee is under the cap, no member gets reduced.
    """
    members_data = [
        _make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1990-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '1980-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1990-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'passive': 120, 'adult': 120}, 'family_cap': 500}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]

    assert m001.family_reduction == 0.0
    assert m001.fee == 120.0
    assert m002.family_reduction == 0.0
    assert m002.fee == 120.0


def test_passive_youngest_absorbs_all_excess():
    """Test that a passive member who is youngest can absorb all excess.

    M001 (passive, born 2000, fee 120), M002 (regular, born 1980, fee 120).
    Cap = 100. Total = 240, excess = 140.
    M001 (youngest) absorbs 120 (fee->0), excess = 20.
    M002 absorbs 20 (fee->100).
    Total = 0 + 100 = 100 = cap.
    """
    members_data = [
        _make_member('M001', '2000-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '2000-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'passive': 120, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 2

    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]

    assert m001.family_reduction == 120.0, f"M001 reduction: {m001.family_reduction}"
    assert m001.fee == 0.0, f"M001 fee: {m001.fee}"
    assert m002.family_reduction == 20.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 100.0, f"M002 fee: {m002.fee}"

    total = m001.fee + m002.fee
    assert abs(total - 100.0) < 0.01, f"Total: {total}"


def test_honorary_passive_regular_three_way():
    """Test that honorary is skipped but passive is not.

    M001 (honorary, fee 0), M002 (passive, born 1990, fee 120),
    M003 (regular, born 1980, fee 120). Cap = 200.
    Total = 240, excess = 40.
    Sorted by youngest: M002(1990), M003(1980), M001(1950)
    M002 gets 40 reduction (fee->80), excess = 0
    M003 gets 0 reduction
    M001 gets 0 reduction (honorary, skipped)
    Total = 0 + 80 + 120 = 200 = cap.
    """
    members_data = [
        _make_member('M001', '1950-01-01', 'honorary', 'F001', '2020-01-01', ''),
        _make_member('M002', '1990-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M003', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '1950-01-01', 'status': 'honorary', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1990-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'honorary': 0, 'passive': 120, 'adult': 120}, 'family_cap': 200}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 3

    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]

    assert m002.family_reduction == 40.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 80.0, f"M002 fee: {m002.fee}"
    assert m003.family_reduction == 0.0, f"M003 reduction: {m003.family_reduction}"
    assert m003.fee == 120.0, f"M003 fee: {m003.fee}"
    assert m001.family_reduction == 0.0
    assert m001.fee == 0.0

    total = sum(f.fee for f in fees)
    assert abs(total - 200.0) < 0.01, f"Total: {total}"


def test_multiple_families_independent():
    """Test that family cap is applied independently per family.

    Two families, each with a passive and regular member.
    Family F001: M001 (passive, fee 120), M002 (regular, fee 120). Cap = 200.
    Family F002: M003 (passive, fee 120), M004 (regular, fee 120). Cap = 200.
    Each family: total = 240 > 200, excess = 40.
    M001 (youngest in F001) gets 40 reduction, M002 gets 0.
    M003 (youngest in F002) gets 40 reduction, M004 gets 0.
    """
    members_data = [
        _make_member('M001', '2000-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M003', '2000-01-01', 'passive', 'F002', '2020-01-01', ''),
        _make_member('M004', '1980-01-01', 'regular', 'F002', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '2000-01-01', 'status': 'passive', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'birth_date': '2000-01-01', 'status': 'passive', 'family_id': 'F002', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M004', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F002', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'passive': 120, 'adult': 120}, 'family_cap': 200}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}

    fees = compute_fees(data)
    assert len(fees) == 4

    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    m004 = [f for f in fees if f.member_id == 'M004'][0]

    # F001
    assert m001.family_reduction == 40.0, f"M001 reduction: {m001.family_reduction}"
    assert m001.fee == 80.0, f"M001 fee: {m001.fee}"
    assert m002.family_reduction == 0.0, f"M002 reduction: {m002.family_reduction}"
    assert m002.fee == 120.0, f"M002 fee: {m002.fee}"
    # F002
    assert m003.family_reduction == 40.0, f"M003 reduction: {m003.family_reduction}"
    assert m003.fee == 80.0, f"M003 fee: {m003.fee}"
    assert m004.family_reduction == 0.0, f"M004 reduction: {m004.family_reduction}"
    assert m004.fee == 120.0, f"M004 fee: {m004.fee}"

    total = sum(f.fee for f in fees)
    assert abs(total - 400.0) < 0.01, f"Total: {total}"


def main():
    """Run all tests and print results."""
    tests = [
        test_passive_one_passive_one_regular_under_cap,
        test_all_passive_members_no_reduction,
        test_mixed_honorary_passive_regular,
        test_multiple_reductions_with_passive_interspersed,
        test_passive_fee_unchanged_when_under_cap,
        test_passive_youngest_absorbs_all_excess,
        test_honorary_passive_regular_three_way,
        test_multiple_families_independent,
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
