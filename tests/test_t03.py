#!/usr/bin/env python3
"""Tests for T03: Fee computation - classes, half-years, discounts, and family cap."""

import os
import sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.fees import compute_fees, _round2, _fmt, write_fees
from club_admin.datatypes import FeeRecord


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


def test_class_honorary():
    """Test R-20: Honorary members always get class 'honorary' and pay 0."""
    # Original members DataFrame with status
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'honorary',
        'birth_date': '1950-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1950-01-01',
                            'status': 'honorary', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    config = {'year': 2026, 'fees': {'honorary': 0, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'honorary'
    assert fees[0].class_h2 == 'honorary'
    assert fees[0].fee_h1 == 0.0
    assert fees[0].fee_h2 == 0.0
    assert fees[0].fee == 0.0


def test_class_youth():
    """Test R-20: Youth if younger than 18 on that day."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '2015-06-15', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '2015-06-15',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    config = {'year': 2026, 'fees': {'youth': 60, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'youth'
    assert fees[0].class_h2 == 'youth'
    assert fees[0].fee_h1 == 30.0
    assert fees[0].fee_h2 == 30.0


def test_class_student():
    """Test R-20: Student if status is student."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'student',
        'birth_date': '1990-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1990-01-01',
                            'status': 'student', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    config = {'year': 2026, 'fees': {'student': 80, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'student'
    assert fees[0].class_h2 == 'student'
    assert fees[0].fee == 80.0


def test_class_pensioner():
    """Test R-20: Pensioner if status is pensioner or 65+."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1955-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1955-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    config = {'year': 2026, 'fees': {'pensioner': 80, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'pensioner'
    assert fees[0].class_h2 == 'pensioner'


def test_class_adult():
    """Test R-20: Adult is default."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1980-06-15', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1980-06-15',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'adult'
    assert fees[0].class_h2 == 'adult'
    assert fees[0].fee == 120.0


def test_half_year_h1_only():
    """Test R-21: Member only in H1."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2026-01-01', 'left': '2026-06-30'
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1980-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2026-01-01', 'left': '2026-06-30'})()
    ]
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'adult'
    assert fees[0].class_h2 == ''
    assert fees[0].fee_h1 == 60.0
    assert fees[0].fee_h2 == 0.0
    assert fees[0].fee == 60.0


def test_half_year_h2_only():
    """Test R-21: Member only in H2."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2026-07-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1980-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2026-07-01', 'left': ''})()
    ]
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == ''
    assert fees[0].class_h2 == 'adult'
    assert fees[0].fee_h1 == 0.0
    assert fees[0].fee_h2 == 60.0
    assert fees[0].fee == 60.0


def test_discount():
    """Test R-22: Discount from discounts.csv."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1980-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    # Use dict for discounts
    discounts_data = [
        {'member_id': 'M001', 'year': 2026, 'percent': 50}
    ]
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': discounts_data}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].discount == 60.0  # 50% of 120
    assert fees[0].fee == 60.0  # 120 - 60


def test_family_cap():
    """Test R-23: Family cap limits total fees."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }, {
        'member_id': 'M002', 'status': 'regular',
        'birth_date': '1982-06-15', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1980-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''}),
        type('Member', (), {'member_id': 'M002', 'birth_date': '1982-06-15',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''}),
    ]
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 150}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 2
    total = sum(f.fee for f in fees)
    assert total == 150.0, f"Expected total 150.0, got {total}"


def test_family_cap_youngest_first():
    """Test R-23: Excess removed from youngest members first."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1970-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }, {
        'member_id': 'M002', 'status': 'regular',
        'birth_date': '2000-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1970-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''}),
        type('Member', (), {'member_id': 'M002', 'birth_date': '2000-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''}),
    ]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60}, 'family_cap': 100}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 2
    # M002 is younger (born 2000, age 26 -> adult), M001 is also adult
    # Both are adults: 120 each, total=240, cap=100, excess=140
    # Both are adults, so M002 (younger, later birth date) gets reduced first
    m002 = [f for f in fees if f.member_id == 'M002'][0]
    m001 = [f for f in fees if f.member_id == 'M001'][0]
    # Reduce M002 first: reduction = min(140, 120) = 120
    # Remaining excess = 20, reduce M001: reduction = min(20, 120) = 20
    assert m002.family_reduction == 120.0
    assert m001.family_reduction == 20.0
    assert m002.fee == 0.0
    assert m001.fee == 100.0


def test_sorting():
    """Test R-02: Sort by member_id ascending."""
    orig_df = pd.DataFrame([{
        'member_id': 'M003', 'status': 'regular',
        'birth_date': '1980-01-01', 'family_id': 'F003',
        'joined': '2020-01-01', 'left': ''
    }, {
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }, {
        'member_id': 'M002', 'status': 'regular',
        'birth_date': '1980-01-01', 'family_id': 'F002',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M003', 'birth_date': '1980-01-01',
                            'status': 'regular', 'family_id': 'F003',
                            'joined': '2020-01-01', 'left': ''}),
        type('Member', (), {'member_id': 'M001', 'birth_date': '1980-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''}),
        type('Member', (), {'member_id': 'M002', 'birth_date': '1980-01-01',
                            'status': 'regular', 'family_id': 'F002',
                            'joined': '2020-01-01', 'left': ''}),
    ]
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    ids = [f.member_id for f in fees]
    assert ids == ['M001', 'M002', 'M003'], f"Expected sorted order, got {ids}"


def test_no_member_changes():
    """Test with no member changes - should still work."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1980-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].class_h1 == 'adult'


def test_status_change():
    """Test R-20: Status change affects class in H2 but not H1."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'student',
        'birth_date': '1990-06-15', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1990-06-15',
                            'status': 'student', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    # Create member_changes DataFrame with status change
    changes_df = pd.DataFrame([{
        'change_id': 1, 'date': '2026-06-23',
        'member_id': 'M001', 'field': 'status', 'new_value': 'pensioner'
    }])
    config = {'year': 2026, 'fees': {'student': 80, 'pensioner': 80, 'adult': 120},
              'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': changes_df,
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    # H1: on 2026-01-01, status was still student
    # H2: on 2026-07-01, status changed to pensioner
    assert fees[0].class_h1 == 'student', f"Expected student, got {fees[0].class_h1}"
    assert fees[0].class_h2 == 'pensioner', f"Expected pensioner, got {fees[0].class_h2}"


def test_age_on_birthday():
    """Test R-20: Age changes on birthday (turns 18 on birthday)."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '2008-06-15', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '2008-06-15',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    config = {'year': 2026, 'fees': {'youth': 60, 'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    # Born 2008-06-15, turns 18 on 2026-06-15
    # H1: 2026-01-01, age 17 -> youth
    # H2: 2026-07-01, age 18 -> adult (not youth)
    assert fees[0].class_h1 == 'youth', f"Expected youth, got {fees[0].class_h1}"
    assert fees[0].class_h2 == 'adult', f"Expected adult, got {fees[0].class_h2}"


def test_empty_members():
    """Test with empty members list."""
    data = {'members_current': [], 'config': {}, 'members': pd.DataFrame(),
            'member_changes': pd.DataFrame(), 'discounts': pd.DataFrame()}
    fees = compute_fees(data)
    assert fees == []


def test_no_discounts():
    """Test with no discounts."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1980-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame(columns=['member_id', 'year', 'percent'])}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert fees[0].discount == 0.0


def test_fee_record_type():
    """Test that compute_fees returns FeeRecord objects."""
    orig_df = pd.DataFrame([{
        'member_id': 'M001', 'status': 'regular',
        'birth_date': '1980-01-01', 'family_id': 'F001',
        'joined': '2020-01-01', 'left': ''
    }])
    members_data = [
        type('Member', (), {'member_id': 'M001', 'birth_date': '1980-01-01',
                            'status': 'regular', 'family_id': 'F001',
                            'joined': '2020-01-01', 'left': ''})()
    ]
    config = {'year': 2026, 'fees': {'adult': 120}, 'family_cap': 999999}
    data = {'members_current': members_data, 'config': config,
            'members': orig_df, 'member_changes': pd.DataFrame(),
            'discounts': pd.DataFrame()}
    
    fees = compute_fees(data)
    assert len(fees) == 1
    assert isinstance(fees[0], FeeRecord)
    assert hasattr(fees[0], 'member_id')
    assert hasattr(fees[0], 'year')
    assert hasattr(fees[0], 'class_h1')
    assert hasattr(fees[0], 'class_h2')
    assert hasattr(fees[0], 'fee_h1')
    assert hasattr(fees[0], 'fee_h2')
    assert hasattr(fees[0], 'discount')
    assert hasattr(fees[0], 'family_reduction')
    assert hasattr(fees[0], 'fee')
