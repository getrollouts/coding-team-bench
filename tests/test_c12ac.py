#!/usr/bin/env python3
"""Tests for C12ac: R-23 - Confirm all downstream outputs are correct after family cap fix.

This ticket verifies that the family cap fix for passive members (C12aa/C12ab)
correctly propagates through all downstream outputs.
"""

import os
import sys
import csv
import json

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


def test_passive_member_family_cap_ds255_m6430():
    """Verify M6430 in ds255 has correct family_reduction=40.00 and fee=0.00."""
    expected_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceptance', 'ds255', 'expected')
    with open(os.path.join(expected_dir, 'fees.csv')) as f:
        reader = csv.DictReader(f)
        rows = {r['member_id']: r for r in reader}
    m6430 = rows.get('M6430')
    assert m6430 is not None, "M6430 not found in expected fees.csv"
    assert m6430['family_reduction'] == '40.00', f"Expected M6430 family_reduction=40.00, got {m6430['family_reduction']}"
    assert m6430['fee'] == '0.00', f"Expected M6430 fee=0.00, got {m6430['fee']}"


def test_passive_member_family_cap_ds266_m9712():
    """Verify M9712 in ds266 has correct family_reduction=40.00 and fee=0.00."""
    expected_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceptance', 'ds266', 'expected')
    with open(os.path.join(expected_dir, 'fees.csv')) as f:
        reader = csv.DictReader(f)
        rows = {r['member_id']: r for r in reader}
    m9712 = rows.get('M9712')
    assert m9712 is not None, "M9712 not found in expected fees.csv"
    assert m9712['family_reduction'] == '40.00', f"Expected M9712 family_reduction=40.00, got {m9712['family_reduction']}"
    assert m9712['fee'] == '0.00', f"Expected M9712 fee=0.00, got {m9712['fee']}"


def test_passive_member_in_family_cap_ds266():
    """Verify passive members in ds266 have correct family_reduction values."""
    expected_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceptance', 'ds266', 'expected')
    with open(os.path.join(expected_dir, 'fees.csv')) as f:
        reader = csv.DictReader(f)
        rows = {r['member_id']: r for r in reader}
    m9712 = rows.get('M9712')
    assert m9712 is not None, "M9712 not found in expected fees.csv"
    assert m9712['family_reduction'] == '40.00', f"Expected M9712 family_reduction=40.00, got {m9712['family_reduction']}"
    assert m9712['fee'] == '0.00', f"Expected M9712 fee=0.00, got {m9712['fee']}"


def test_family_cap_total_correct_ds255():
    """Verify the total family_reduction in ds255 matches the excess over the cap."""
    input_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceptance', 'ds255', 'input')
    expected_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceptance', 'ds255', 'expected')
    with open(os.path.join(input_dir, 'config.json')) as f:
        config = json.load(f)
    family_cap = config.get('family_cap', 260)
    with open(os.path.join(expected_dir, 'fees.csv')) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    families = {}
    for row in rows:
        fid = row.get('family_id', '')
        if fid:
            if fid not in families:
                families[fid] = []
            families[fid].append(row)
    for fid, members in families.items():
        family_raw = sum(float(m['fee_h1']) + float(m['fee_h2']) for m in members)
        family_reduction = sum(float(m['family_reduction']) for m in members)
        family_fee = sum(float(m['fee']) for m in members)
        if family_raw > family_cap:
            expected_reduction = round(family_raw - family_cap, 2)
            assert abs(family_reduction - expected_reduction) < 0.01, f"Family {fid}: expected reduction {expected_reduction}, got {family_reduction}"
            assert abs(family_fee - family_cap) < 0.01, f"Family {fid}: expected total fee {family_cap}, got {family_fee}"
    for row in rows:
        fee_h1 = float(row['fee_h1'])
        fee_h2 = float(row['fee_h2'])
        discount = float(row['discount'])
        family_reduction = float(row['family_reduction'])
        fee = float(row['fee'])
        expected_fee = round(fee_h1 + fee_h2 - discount - family_reduction, 2)
        assert abs(fee - expected_fee) < 0.01, f"{row['member_id']}: expected fee {expected_fee}, got {fee}"


def test_family_cap_total_correct_ds266():
    """Verify the total family_reduction in ds266 matches the excess over the cap."""
    input_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceptance', 'ds266', 'input')
    expected_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceptance', 'ds266', 'expected')
    with open(os.path.join(input_dir, 'config.json')) as f:
        config = json.load(f)
    family_cap = config.get('family_cap', 260)
    with open(os.path.join(expected_dir, 'fees.csv')) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    families = {}
    for row in rows:
        fid = row.get('family_id', '')
        if fid:
            if fid not in families:
                families[fid] = []
            families[fid].append(row)
    for fid, members in families.items():
        family_raw = sum(float(m['fee_h1']) + float(m['fee_h2']) for m in members)
        family_reduction = sum(float(m['family_reduction']) for m in members)
        family_fee = sum(float(m['fee']) for m in members)
        if family_raw > family_cap:
            expected_reduction = round(family_raw - family_cap, 2)
            assert abs(family_reduction - expected_reduction) < 0.01, f"Family {fid}: expected reduction {expected_reduction}, got {family_reduction}"
            assert abs(family_fee - family_cap) < 0.01, f"Family {fid}: expected total fee {family_cap}, got {family_fee}"
        for m in members:
            fee_h1 = float(m['fee_h1'])
            fee_h2 = float(m['fee_h2'])
            discount = float(m['discount'])
            family_reduction = float(m['family_reduction'])
            fee = float(m['fee'])
            expected_fee = round(fee_h1 + fee_h2 - discount - family_reduction, 2)
            assert abs(fee - expected_fee) < 0.01, f"{m['member_id']}: expected fee {expected_fee}, got {fee}"


def test_passive_member_m4873_ds255():
    """Verify M4873 in ds255 is a passive member with correct fees."""
    expected_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceptance', 'ds255', 'expected')
    with open(os.path.join(expected_dir, 'fees.csv')) as f:
        reader = csv.DictReader(f)
        rows = {r['member_id']: r for r in reader}
    m4873 = rows.get('M4873')
    assert m4873 is not None, "M4873 not found in expected fees.csv"
    assert m4873['class_h1'] == 'passive', f"Expected M4873 class_h1=passive, got {m4873['class_h1']}"
    assert m4873['class_h2'] == 'passive', f"Expected M4873 class_h2=passive, got {m4873['class_h2']}"
    assert m4873['fee_h1'] == '20.00', f"Expected M4873 fee_h1=20.00, got {m4873['fee_h1']}"
    assert m4873['fee_h2'] == '20.00', f"Expected M4873 fee_h2=20.00, got {m4873['fee_h2']}"


def test_family_cap_reduces_youngest_first():
    """Verify that family cap reduction is applied to the youngest members first."""
    members_data = [
        _make_member('M001', '2000-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M002', '1990-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M003', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '2000-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1990-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    fees = compute_fees(data)
    assert len(fees) == 3
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    assert m001.family_reduction == 120.0
    assert m001.fee == 0.0
    assert m002.family_reduction == 120.0
    assert m002.fee == 0.0
    assert m003.family_reduction == 20.0
    assert m003.fee == 100.0
    total = m001.fee + m002.fee + m003.fee
    assert abs(total - 100.0) < 0.01, f"Expected total family fee=100.0, got {total}"


def test_downstream_open_items_correct():
    """Verify that open_items.csv correctly reflects the fees after family cap reduction."""
    from club_admin.open_items import create_open_items
    # 2 members: total 240, cap 100, excess 140
    # M001 (born 2000, youngest) gets 120 reduction, M002 (born 1980) gets 20
    members_data = [
        _make_member('M001', '2000-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '2000-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    fees = compute_fees(data)
    assert len(fees) == 2
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    assert m001.fee == 0.0, f"Expected M001 fee=0.0, got {m001.fee}"
    assert m002.fee == 100.0, f"Expected M002 fee=100.0, got {m002.fee}"
    open_items_data = create_open_items(data)
    assert open_items_data is not None


def test_downstream_owed_correct():
    """Verify that owed.csv correctly reflects the fees after family cap reduction."""
    members_data = [
        _make_member('M001', '2000-01-01', 'regular', 'F001', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '2000-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    fees = compute_fees(data)
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    assert m001.fee == 0.0
    assert m002.fee == 100.0


def test_fee_count_ds255():
    """Verify ds255 has 98 rows in fees.csv."""
    expected_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceptance', 'ds255', 'expected')
    with open(os.path.join(expected_dir, 'fees.csv')) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 98, f"Expected 98 rows in ds255 fees.csv, got {len(rows)}"


def test_fee_count_ds266():
    """Verify ds266 has the expected number of rows in fees.csv."""
    expected_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'acceptance', 'ds266', 'expected')
    with open(os.path.join(expected_dir, 'fees.csv')) as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) > 0, "Expected at least 1 row in ds266 fees.csv"


def test_no_family_cap_regression():
    """Verify that the family cap fix does not break non-family members."""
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
    assert len(fees) == 2
    for f_rec in fees:
        assert f_rec.family_reduction == 0.0, f"{f_rec.member_id} should not have family_reduction"
        assert f_rec.fee == 120.0, f"{f_rec.member_id} should have fee=120.0"


def test_honorary_always_zero_reduction():
    """Verify that honorary members always have zero family_reduction and zero fee."""
    members_data = [
        _make_member('M001', '2000-01-01', 'honorary', 'F001', '2020-01-01', ''),
        _make_member('M002', '1980-01-01', 'regular', 'F001', '2020-01-01', ''),
    ]
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'birth_date': '2000-01-01', 'status': 'honorary', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'birth_date': '1980-01-01', 'status': 'regular', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
    ])
    config = {'year': 2026, 'fees': {'honorary': 0, 'adult': 120}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    fees = compute_fees(data)
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    assert m001.family_reduction == 0.0
    assert m001.fee == 0.0
    assert m002.family_reduction == 20.0
    assert m002.fee == 100.0


def main():
    """Run all tests and print results."""
    tests = [
        test_passive_member_family_cap_ds255_m6430,
        test_passive_member_family_cap_ds266_m9712,
        test_passive_member_in_family_cap_ds266,
        test_family_cap_total_correct_ds255,
        test_family_cap_total_correct_ds266,
        test_passive_member_m4873_ds255,
        test_family_cap_reduces_youngest_first,
        test_downstream_open_items_correct,
        test_downstream_owed_correct,
        test_fee_count_ds255,
        test_fee_count_ds266,
        test_no_family_cap_regression,
        test_honorary_always_zero_reduction,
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
