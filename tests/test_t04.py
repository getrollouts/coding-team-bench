#!/usr/bin/env python3
"""Tests for T04: Open items - combining previous items, fees, and event fees."""

import os
import sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.open_items import create_open_items, write_open_items, _round2, _fmt
from club_admin.datatypes import OpenItem, FeeRecord


def test_round2():
    """Test half-up rounding to 2 decimal places."""
    assert _round2(1.005) == 1.01, f"Expected 1.01, got {_round2(1.005)}"
    assert _round2(1.004) == 1.00, f"Expected 1.00, got {_round2(1.004)}"
    assert _round2(60 / 2) == 30.0
    assert _round2(120 / 2) == 60.0
    assert _round2(0.0) == 0.0


def test_fmt():
    """Test formatting floats to 2 decimal places."""
    assert _fmt(60.0) == "60.00"
    assert _fmt(0.0) == "0.00"
    assert _fmt(30.5) == "30.50"
    assert _fmt(120.00) == "120.00"


def test_create_open_items_empty():
    """Test create_open_items with no data."""
    data = {
        'config': {'year': 2026},
        'open_items_prev': pd.DataFrame(),
        'fees': [],
        'members_current': pd.DataFrame(),
    }
    items = create_open_items(data)
    assert len(items) == 0


def test_create_open_items_prev_only():
    """Test create_open_items with only previous items."""
    prev_df = pd.DataFrame([
        {'member_id': 'M001', 'year': 2025, 'kind': 'fee', 'amount': 120.00},
        {'member_id': 'M002', 'year': 2024, 'kind': 'fee', 'amount': 60.00},
    ])
    data = {
        'config': {'year': 2026},
        'open_items_prev': prev_df,
        'fees': [],
        'members_current': pd.DataFrame(),
    }
    items = create_open_items(data)
    assert len(items) == 2
    # R-02: sorted by member_id first
    # Within each member, R-30: older year first
    assert items[0].member_id == 'M001'
    assert items[0].year == 2025
    assert items[1].member_id == 'M002'
    assert items[1].year == 2024
    # Check dates
    assert items[0].date == '2025-01-01'
    assert items[1].date == '2024-01-01'
    # Check amounts
    assert items[0].amount_original == 120.00
    assert items[0].amount_open == 120.00
    assert items[1].amount_original == 60.00
    assert items[1].amount_open == 60.00


def test_create_open_items_fees_only():
    """Test create_open_items with only fee items."""
    fees = [
        FeeRecord(member_id='M001', year=2026, class_h1='adult', class_h2='adult',
                  fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
        FeeRecord(member_id='M002', year=2026, class_h1='youth', class_h2='youth',
                  fee_h1=30.0, fee_h2=30.0, discount=0.0, family_reduction=0.0, fee=60.0),
    ]
    data = {
        'config': {'year': 2026},
        'open_items_prev': pd.DataFrame(),
        'fees': fees,
        'members_current': pd.DataFrame(),
    }
    items = create_open_items(data)
    assert len(items) == 2
    assert items[0].member_id == 'M001'
    assert items[0].kind == 'fee'
    assert items[0].date == '2026-01-01'
    assert items[0].amount_original == 120.0
    assert items[0].amount_open == 120.0


def test_create_open_items_combined():
    """Test create_open_items with both previous and fee items."""
    prev_df = pd.DataFrame([
        {'member_id': 'M001', 'year': 2025, 'kind': 'fee', 'amount': 120.00},
    ])
    fees = [
        FeeRecord(member_id='M001', year=2026, class_h1='adult', class_h2='adult',
                  fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
    ]
    data = {
        'config': {'year': 2026},
        'open_items_prev': prev_df,
        'fees': fees,
        'members_current': pd.DataFrame(),
    }
    items = create_open_items(data)
    assert len(items) == 2
    # R-30: older year first within member
    assert items[0].year == 2025
    assert items[1].year == 2026


def test_r30_sorting():
    """Test R-30 ordering: older year first, within year: fee, event, return_fee, reminder_fee."""
    prev_df = pd.DataFrame([
        {'member_id': 'M001', 'year': 2025, 'kind': 'fee', 'amount': 60.00},
    ])
    fees = [
        FeeRecord(member_id='M001', year=2026, class_h1='adult', class_h2='adult',
                  fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
    ]
    data = {
        'config': {'year': 2026},
        'open_items_prev': prev_df,
        'fees': fees,
        'members_current': pd.DataFrame(),
    }
    items = create_open_items(data)
    # R-30: older year first
    assert items[0].year == 2025
    assert items[1].year == 2026


def test_r30_sorting_within_year():
    """Test R-30 within year: fee before event before return_fee before reminder_fee."""
    prev_df = pd.DataFrame([
        {'member_id': 'M001', 'year': 2026, 'kind': 'reminder_fee', 'amount': 20.00},
        {'member_id': 'M001', 'year': 2026, 'kind': 'return_fee', 'amount': 5.00},
    ])
    fees = [
        FeeRecord(member_id='M001', year=2026, class_h1='adult', class_h2='adult',
                  fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
    ]
    data = {
        'config': {'year': 2026},
        'open_items_prev': prev_df,
        'fees': fees,
        'members_current': pd.DataFrame(),
    }
    items = create_open_items(data)
    assert len(items) == 3
    # Within year 2026: fee (0), return_fee (2), reminder_fee (3)
    assert items[0].kind == 'fee'
    assert items[1].kind == 'return_fee'
    assert items[2].kind == 'reminder_fee'


def test_r02_sorting():
    """Test R-02: sort by member_id ascending."""
    prev_df = pd.DataFrame([
        {'member_id': 'M003', 'year': 2025, 'kind': 'fee', 'amount': 60.00},
        {'member_id': 'M001', 'year': 2025, 'kind': 'fee', 'amount': 120.00},
        {'member_id': 'M002', 'year': 2025, 'kind': 'fee', 'amount': 80.00},
    ])
    data = {
        'config': {'year': 2026},
        'open_items_prev': prev_df,
        'fees': [],
        'members_current': pd.DataFrame(),
    }
    items = create_open_items(data)
    assert items[0].member_id == 'M001'
    assert items[1].member_id == 'M002'
    assert items[2].member_id == 'M003'


def test_fee_date_with_join_date():
    """Test that fee item date is join date if later than 01-01 of year."""
    prev_df = pd.DataFrame()
    fees = [
        FeeRecord(member_id='M001', year=2026, class_h1='adult', class_h2='adult',
                  fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
    ]
    members_df = pd.DataFrame([
        {'member_id': 'M001', 'joined': '2026-03-15'},
    ])
    data = {
        'config': {'year': 2026},
        'open_items_prev': prev_df,
        'fees': fees,
        'members_current': members_df,
    }
    items = create_open_items(data)
    assert len(items) == 1
    # Join date 2026-03-15 > 2026-01-01, so use join date
    assert items[0].date == '2026-03-15'


def test_fee_date_default():
    """Test that fee item date is 01-01 of year when no join date."""
    prev_df = pd.DataFrame()
    fees = [
        FeeRecord(member_id='M001', year=2026, class_h1='adult', class_h2='adult',
                  fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
    ]
    members_df = pd.DataFrame([
        {'member_id': 'M001', 'joined': ''},
    ])
    data = {
        'config': {'year': 2026},
        'open_items_prev': prev_df,
        'fees': fees,
        'members_current': members_df,
    }
    items = create_open_items(data)
    assert len(items) == 1
    assert items[0].date == '2026-01-01'


def test_zero_fee_not_included():
    """Test that zero fee items are not included."""
    fees = [
        FeeRecord(member_id='M001', year=2026, class_h1='honorary', class_h2='honorary',
                  fee_h1=0.0, fee_h2=0.0, discount=0.0, family_reduction=0.0, fee=0.0),
        FeeRecord(member_id='M002', year=2026, class_h1='adult', class_h2='adult',
                  fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
    ]
    data = {
        'config': {'year': 2026},
        'open_items_prev': pd.DataFrame(),
        'fees': fees,
        'members_current': pd.DataFrame(),
    }
    items = create_open_items(data)
    assert len(items) == 1
    assert items[0].member_id == 'M002'


def test_multiple_previous_kinds():
    """Test multiple kinds from previous items."""
    prev_df = pd.DataFrame([
        {'member_id': 'M001', 'year': 2025, 'kind': 'fee', 'amount': 120.00},
        {'member_id': 'M001', 'year': 2025, 'kind': 'reminder_fee', 'amount': 10.00},
        {'member_id': 'M001', 'year': 2025, 'kind': 'return_fee', 'amount': 5.00},
    ])
    data = {
        'config': {'year': 2026},
        'open_items_prev': prev_df,
        'fees': [],
        'members_current': pd.DataFrame(),
    }
    items = create_open_items(data)
    assert len(items) == 3
    # All same year, same member, ordered by kind
    assert items[0].kind == 'fee'
    assert items[1].kind == 'return_fee'
    assert items[2].kind == 'reminder_fee'


def test_multiple_members_sorting():
    """Test that items from different members are sorted by member_id."""
    prev_df = pd.DataFrame([
        {'member_id': 'M002', 'year': 2025, 'kind': 'fee', 'amount': 80.00},
        {'member_id': 'M001', 'year': 2025, 'kind': 'fee', 'amount': 120.00},
        {'member_id': 'M003', 'year': 2025, 'kind': 'fee', 'amount': 60.00},
    ])
    data = {
        'config': {'year': 2026},
        'open_items_prev': prev_df,
        'fees': [],
        'members_current': pd.DataFrame(),
    }
    items = create_open_items(data)
    assert items[0].member_id == 'M001'
    assert items[1].member_id == 'M002'
    assert items[2].member_id == 'M003'


def test_items_from_ds44():
    """Test with a subset of ds44 data to verify the sorting is correct."""
    # M04745 has a previous reminder_fee from 2025
    prev_df = pd.DataFrame([
        {'member_id': 'M4745', 'year': 2025, 'kind': 'reminder_fee', 'amount': 120.00},
        {'member_id': 'M4233', 'year': 2025, 'kind': 'fee', 'amount': 60.00},
    ])
    fees = [
        FeeRecord(member_id='M4233', year=2026, class_h1='adult', class_h2='adult',
                  fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
        FeeRecord(member_id='M4745', year=2026, class_h1='student', class_h2='student',
                  fee_h1=40.0, fee_h2=0.0, discount=0.0, family_reduction=0.0, fee=40.0),
    ]
    members_df = pd.DataFrame([
        {'member_id': 'M4233', 'joined': '1994-10-28'},
        {'member_id': 'M4745', 'joined': '2024-12-04'},
    ])
    data = {
        'config': {'year': 2026},
        'open_items_prev': prev_df,
        'fees': fees,
        'members_current': members_df,
    }
    items = create_open_items(data)
    # M4233: 2025 fee, 2026 fee (join date 1994-10-28, so date = 2026-01-01)
    # M4745: 2025 reminder_fee, 2026 fee (join date 2024-12-04, so date = 2026-01-01 since 2024-12-04 < 2026-01-01)
    assert len(items) == 4
    # Sorted by member_id, then year
    assert items[0].member_id == 'M4233'
    assert items[0].year == 2025
    assert items[1].member_id == 'M4233'
    assert items[1].year == 2026
    assert items[2].member_id == 'M4745'
    assert items[2].year == 2025
    assert items[3].member_id == 'M4745'
    assert items[3].year == 2026


if __name__ == '__main__':
    tests = [
        test_round2, test_fmt,
        test_create_open_items_empty,
        test_create_open_items_prev_only,
        test_create_open_items_fees_only,
        test_create_open_items_combined,
        test_r30_sorting,
        test_r30_sorting_within_year,
        test_r02_sorting,
        test_fee_date_with_join_date,
        test_fee_date_default,
        test_zero_fee_not_included,
        test_multiple_previous_kinds,
        test_multiple_members_sorting,
        test_items_from_ds44,
    ]
    passed = 0
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
            passed += 1
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            failed += 1
    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
