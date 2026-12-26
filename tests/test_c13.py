#!/usr/bin/env python3
"""Tests for C13: F-10 - Include passive class in fees output."""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.fees import compute_fees, write_fees
from club_admin.datatypes import FeeRecord
import pandas as pd


def _make_member(member_id, birth_date, status, family_id, joined, left):
    return type('Member', (), {
        'member_id': member_id,
        'birth_date': birth_date,
        'status': status,
        'family_id': family_id,
        'joined': joined,
        'left': left,
    })()


def test_passive_class_in_fees_output():
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'passive',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', '')]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'passive'
    assert fees[0].class_h2 == 'passive'
    assert fees[0].fee_h1 == 20.0
    assert fees[0].fee_h2 == 20.0
    assert fees[0].fee == 40.0


def test_passive_fee_from_config():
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
    assert fees[0].fee_h1 == 30.0
    assert fees[0].fee_h2 == 30.0
    assert fees[0].fee == 60.0


def test_passive_half_year_only():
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


def test_passive_mixed_with_other_classes():
    orig_df = pd.DataFrame([
        {'member_id': 'M001', 'status': 'passive', 'birth_date': '1980-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'status': 'regular', 'birth_date': '1985-06-15', 'family_id': 'F002', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M003', 'status': 'honorary', 'birth_date': '1940-01-01', 'family_id': 'F003', 'joined': '2020-01-01', 'left': ''},
    ])
    members_data = [
        _make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', ''),
        _make_member('M002', '1985-06-15', 'regular', 'F002', '2020-01-01', ''),
        _make_member('M003', '1940-01-01', 'honorary', 'F003', '2020-01-01', ''),
    ]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120, 'honorary': 0}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    fees = compute_fees(data)
    assert len(fees) == 3
    ids = [f.member_id for f in fees]
    assert ids == ['M001', 'M002', 'M003']
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    assert m001.class_h1 == 'passive'
    assert m001.fee == 40.0
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    assert m002.class_h1 == 'adult'
    assert m002.fee == 120.0
    m003 = [f for f in fees if f.member_id == 'M003'][0]
    assert m003.class_h1 == 'honorary'
    assert m003.fee == 0.0


def test_write_fees_with_passive():
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'passive',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', '')]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    fees = compute_fees(data)
    data['fees'] = fees
    with tempfile.TemporaryDirectory() as tmpdir:
        data['output_dirs'] = {'output_dir': tmpdir}
        write_fees(data)
        csv_path = os.path.join(tmpdir, 'fees.csv')
        with open(csv_path, 'r') as f:
            content = f.read()
        assert 'passive' in content
        lines = content.strip().split('\n')
        header = lines[0]
        assert 'class_h1' in header
        assert 'class_h2' in header
        data_row = lines[1].split(',')
        assert data_row[0] == 'M001'
        assert data_row[2] == 'passive'
        assert data_row[3] == 'passive'
        assert data_row[4] == '20.00'
        assert data_row[5] == '20.00'


def test_passive_status_change_output():
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'adult',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1980-01-01', 'adult', 'F001', '2020-01-01', '')]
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
    assert fees[0].class_h1 == 'adult'
    assert fees[0].class_h2 == 'passive'
    assert fees[0].fee_h1 == 60.0
    assert fees[0].fee_h2 == 20.0
    assert fees[0].fee == 80.0


def test_passive_with_discount():
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'passive',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [_make_member('M001', '1980-01-01', 'passive', 'F001', '2020-01-01', '')]
    discount_data = [{'member_id': 'M001', 'year': 2026, 'percent': 50}]
    config = {'year': 2026, 'fees': {'passive': 40, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': discount_data}
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'passive'
    assert fees[0].class_h2 == 'passive'
    assert fees[0].discount == 20.0
    assert fees[0].fee == 20.0


def test_fee_record_type():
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


def test_passive_class_sorting():
    orig_df = pd.DataFrame([
        {'member_id': 'M003', 'status': 'passive', 'birth_date': '1980-01-01', 'family_id': 'F003', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M001', 'status': 'regular', 'birth_date': '1980-01-01', 'family_id': 'F001', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'status': 'passive', 'birth_date': '1980-01-01', 'family_id': 'F002', 'joined': '2020-01-01', 'left': ''},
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
    tests = [
        test_passive_class_in_fees_output,
        test_passive_fee_from_config,
        test_passive_half_year_only,
        test_passive_mixed_with_other_classes,
        test_write_fees_with_passive,
        test_passive_status_change_output,
        test_passive_with_discount,
        test_fee_record_type,
        test_passive_class_sorting,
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
