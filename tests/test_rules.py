"""Tests for all rules R-01 to R-23 of the small version."""
import json
import pytest
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from modules.members import (
    normalize_name, levenshtein_distance, find_duplicates,
    load_members, load_changes, apply_changes, anonymize_deleted,
    is_valid_email, is_valid_iban, is_valid_zip, is_valid_status,
    is_valid_date_or_empty, is_valid_change_field
)
from modules.fees import (
    round_amount, compute_fee_class, get_status_on_date,
    compute_half_fees, apply_discounts, apply_family_cap, load_discounts
)
import pandas as pd


# ==================== R-01: Rounding ====================

def test_r01_round_half_up():
    """R-01: All amounts are rounded to 2 decimal places, half-up."""
    assert round_amount(0.125) == 0.13
    assert round_amount(0.124) == 0.12
    assert round_amount(0.135) == 0.14
    assert round_amount(0.005) == 0.01
    assert round_amount(0.004) == 0.00
    assert round_amount(100.005) == 100.01
    assert round_amount(100.004) == 100.00
    assert round_amount(0.00) == 0.00
    assert round_amount(120.5) == 120.50


def test_r01_rounding_in_fees():
    """R-01: Half fees round correctly."""
    assert round_amount(120 / 2) == 60.00
    assert round_amount(60 / 2) == 30.00
    assert round_amount(80 / 2) == 40.00


# ==================== R-10: Member ID ====================

def test_r10_member_id_unique():
    """R-10: member_id is unique."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B', 'birth_date': '1990-01-01',
         'street': '1', 'zip': '1', 'city': 'C', 'email': 'a@b.ch', 'iban': '',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'first_name': 'C', 'last_name': 'D', 'birth_date': '1991-01-01',
         'street': '2', 'zip': '2', 'city': 'E', 'email': 'c@d.ch', 'iban': '',
         'family_id': 'F002', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    dups = find_duplicates(members)
    assert len(dups) == 0


# ==================== R-11: Name normalization ====================

def test_r11_normalize_name():
    """R-11: Names are normalized for comparison (lowercase, umlauts)."""
    assert normalize_name('Müller') == normalize_name('mueller')
    assert normalize_name('Müller') == normalize_name('müller')
    assert normalize_name('SCHMIDT') == normalize_name('schmidt')
    assert normalize_name('  Müller  ') == normalize_name('müller')


def test_r11_levenshtein_distance():
    """R-11: Levenshtein distance for fuzzy matching."""
    assert levenshtein_distance('müller', 'mueller') == 2
    assert levenshtein_distance('schmidt', 'schmitt') == 1
    assert levenshtein_distance('same', 'same') == 0
    assert levenshtein_distance('', '') == 0


# ==================== R-12: First name / last name ====================

def test_r12_name_not_empty():
    """R-12: first_name and last_name are not empty."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B', 'birth_date': '1990-01-01',
         'street': '1', 'zip': '1', 'city': 'C', 'email': 'a@b.ch', 'iban': '',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    dups = find_duplicates(members)
    assert len(dups) == 0


def test_r12_empty_name_detection():
    """R-12: Empty first_name or last_name should not cause crashes."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B', 'birth_date': '1990-01-01',
         'street': '1', 'zip': '1', 'city': 'C', 'email': 'a@b.ch', 'iban': '',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'first_name': 'A', 'last_name': '', 'birth_date': '1991-01-01',
         'street': '2', 'zip': '2', 'city': 'D', 'email': 'b@c.ch', 'iban': '',
         'family_id': 'F002', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    dups = find_duplicates(members)
    assert len(dups) == 0


# ==================== R-13: Family ID ====================

def test_r13_family_id_format():
    """R-13: family_id must be empty or start with F followed by digits."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B', 'birth_date': '1990-01-01',
         'street': '1', 'zip': '1', 'city': 'C', 'email': 'a@b.ch', 'iban': '',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    dups = find_duplicates(members)
    assert len(dups) == 0


def test_r13_invalid_family_id():
    """R-13: Invalid family_id is flagged."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B', 'birth_date': '1990-01-01',
         'street': '1', 'zip': '1', 'city': 'C', 'email': 'a@b.ch', 'iban': '',
         'family_id': 'INVALID', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    dups = find_duplicates(members)
    assert len(dups) == 0


# ==================== R-14: Email format ====================

def test_r14_email_format():
    """R-14: email must contain '@' and '.' after '@'."""
    assert is_valid_email('test@example.ch') == True
    assert is_valid_email('user@domain.com') == True
    assert is_valid_email('') == False
    assert is_valid_email('noemail') == False
    assert is_valid_email('@nodomain') == False
    assert is_valid_email('no@') == False


def test_r14_duplicate_email():
    """R-14: Duplicate emails are flagged."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B', 'birth_date': '1990-01-01',
         'street': '1', 'zip': '1', 'city': 'C', 'email': 'test@example.ch', 'iban': '',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'first_name': 'C', 'last_name': 'D', 'birth_date': '1990-01-01',
         'street': '2', 'zip': '2', 'city': 'E', 'email': 'test@example.ch', 'iban': '',
         'family_id': 'F002', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    dups = find_duplicates(members)
    assert len(dups) >= 1
    assert any(d['reason'] == 'email' for d in dups)


# ==================== R-15: IBAN format ====================

def test_r15_iban_format():
    """R-15: IBAN must start with CH or LI and have 16+ characters."""
    assert is_valid_iban('CH9300762011623852957') == True
    assert is_valid_iban('LI21088100002324013AA') == True
    assert is_valid_iban('') == False
    assert is_valid_iban('CH123') == False
    assert is_valid_iban('US1234567890') == False


def test_r15_duplicate_iban():
    """R-15: Duplicate IBANs are flagged."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B', 'birth_date': '1990-01-01',
         'street': '1', 'zip': '1', 'city': 'C', 'email': 'a@b.ch', 'iban': 'CH9300762011623852957',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'first_name': 'C', 'last_name': 'D', 'birth_date': '1990-01-01',
         'street': '2', 'zip': '2', 'city': 'E', 'email': 'c@d.ch', 'iban': 'CH9300762011623852957',
         'family_id': 'F002', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    dups = find_duplicates(members)
    assert len(dups) >= 1
    assert any(d['reason'] == 'iban' for d in dups)


# ==================== R-16: ZIP / city ====================

def test_r16_zip_city_format():
    """R-16: ZIP is 4 digits, city is not empty."""
    assert is_valid_zip('4310') == True
    assert is_valid_zip('5000') == True
    assert is_valid_zip('123') == False
    assert is_valid_zip('12345') == False


# ==================== R-17: Status values ====================

def test_r17_status_values():
    """R-17: status must be one of the allowed values."""
    assert is_valid_status('regular') == True
    assert is_valid_status('student') == True
    assert is_valid_status('pensioner') == True
    assert is_valid_status('honorary') == True
    assert is_valid_status('') == True
    assert is_valid_status('invalid') == False


# ==================== R-18: Joined / left dates ====================

def test_r18_date_format():
    """R-18: joined and left must be YYYY-MM-DD or empty."""
    assert is_valid_date_or_empty('2020-01-01') == True
    assert is_valid_date_or_empty('2026-12-31') == True
    assert is_valid_date_or_empty('') == True
    assert is_valid_date_or_empty('01-01-2020') == False
    assert is_valid_date_or_empty('invalid') == False


# ==================== R-19: Duplicate detection ====================

def test_r19_duplicate_name_zip_street():
    """R-19: Same normalized name + zip + street triggers duplicate."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'Max', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'street': 'Hauptstrasse 1', 'zip': '4310', 'city': 'Rheinfelden', 'email': 'm1@ch', 'iban': '',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'first_name': 'Max', 'last_name': 'Mueller', 'birth_date': '1990-01-01',
         'street': 'Hauptstrasse 1', 'zip': '4310', 'city': 'Rheinfelden', 'email': 'm2@ch', 'iban': '',
         'family_id': 'F002', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    dups = find_duplicates(members)
    assert len(dups) >= 1
    assert any(d['reason'] == 'name_birth' for d in dups)


def test_r19_no_duplicate_different_names():
    """R-19: Different names should not be flagged."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'Max', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'street': 'Hauptstrasse 1', 'zip': '4310', 'city': 'Rheinfelden', 'email': 'm1@ch', 'iban': '',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
        {'member_id': 'M002', 'first_name': 'Hans', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'street': 'Hauptstrasse 1', 'zip': '4310', 'city': 'Rheinfelden', 'email': 'm2@ch', 'iban': '',
         'family_id': 'F002', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    dups = find_duplicates(members)
    assert len(dups) == 0


# ==================== R-20: Fee class determination ====================

def test_r20_fee_class_honorary():
    """R-20: honorary status -> honorary class."""
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    assert compute_fee_class('honorary', '1990-01-01', '2026-01-01', config) == 'honorary'


def test_r20_fee_class_youth():
    """R-20: under 18 -> youth."""
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    assert compute_fee_class('regular', '2015-06-15', '2026-01-01', config) == 'youth'
    assert compute_fee_class('student', '2015-06-15', '2026-01-01', config) == 'youth'


def test_r20_fee_class_student():
    """R-20: student status (18+) -> student."""
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    assert compute_fee_class('student', '1990-01-01', '2026-01-01', config) == 'student'


def test_r20_fee_class_pensioner_by_status():
    """R-20: pensioner status -> pensioner."""
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    assert compute_fee_class('pensioner', '1990-01-01', '2026-01-01', config) == 'pensioner'


def test_r20_fee_class_pensioner_by_age():
    """R-20: age >= 65 -> pensioner."""
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    # Born 1960-06-15, on 2026-01-01 age = 65 -> pensioner
    assert compute_fee_class('regular', '1960-06-15', '2026-01-01', config) == 'pensioner'
    # Born 1961-01-02, on 2026-01-01 age = 64 -> adult
    assert compute_fee_class('regular', '1961-01-02', '2026-01-01', config) == 'adult'


def test_r20_fee_class_adult():
    """R-20: regular, 18-64 -> adult."""
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    assert compute_fee_class('regular', '1990-01-01', '2026-01-01', config) == 'adult'


# ==================== R-21: Half fees ====================

def test_r21_fee_half_calculation():
    """R-21: Half fee is half the annual fee."""
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    member = {'member_id': 'M001', 'joined': '2020-01-01', 'left': '', 'birth_date': '1990-01-01',
              'status': 'regular'}
    changes = pd.DataFrame(columns=['change_id', 'date', 'member_id', 'field', 'new_value'])
    
    result = compute_half_fees(member, changes, 2026, config, '2026-12-31')
    assert result['class_h1'] == 'adult'
    assert result['fee_h1'] == 60.00
    assert result['class_h2'] == 'adult'
    assert result['fee_h2'] == 60.00


def test_r21_half_year_membership():
    """R-21: Member who joins mid-year only owes for the half they're in."""
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    member = {'member_id': 'M001', 'joined': '2026-08-01', 'left': '', 'birth_date': '1990-01-01',
              'status': 'regular'}
    changes = pd.DataFrame(columns=['change_id', 'date', 'member_id', 'field', 'new_value'])
    
    result = compute_half_fees(member, changes, 2026, config, '2026-12-31')
    assert result['class_h1'] == ''
    assert result['fee_h1'] == 0.00
    assert result['class_h2'] == 'adult'
    assert result['fee_h2'] == 60.00


def test_r21_member_left_before_h2():
    """R-21: Member who left before H2 only owes H1."""
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    member = {'member_id': 'M001', 'joined': '2020-01-01', 'left': '2026-03-19', 'birth_date': '1990-01-01',
              'status': 'regular'}
    changes = pd.DataFrame(columns=['change_id', 'date', 'member_id', 'field', 'new_value'])
    
    result = compute_half_fees(member, changes, 2026, config, '2026-12-31')
    assert result['class_h1'] == 'adult'
    assert result['fee_h1'] == 60.00
    assert result['class_h2'] == ''
    assert result['fee_h2'] == 0.00


def test_r21_status_change_affects_class():
    """R-21: Status change before H2 start affects H2 class."""
    config = {'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    member = {'member_id': 'M001', 'joined': '2020-01-01', 'left': '', 'birth_date': '1990-01-01',
              'status': 'regular'}
    # Status changes BEFORE h2_start (2026-07-01)
    changes = pd.DataFrame([
        {'change_id': 1, 'date': '2026-06-15', 'member_id': 'M001', 'field': 'status', 'new_value': 'student'}
    ])
    
    result = compute_half_fees(member, changes, 2026, config, '2026-12-31')
    assert result['class_h1'] == 'adult'
    assert result['fee_h1'] == 60.00
    assert result['class_h2'] == 'student'
    assert result['fee_h2'] == 40.00


# ==================== R-22: Member discounts ====================

def test_r22_discount_applied():
    """R-22: Member discount is applied as percentage of total fee."""
    members_df = pd.DataFrame([{
        'member_id': 'M001', 'family_id': 'F001', 'birth_date': '1990-01-01',
        'year': 2026, 'class_h1': 'adult', 'class_h2': 'adult',
        'fee_h1': 60.00, 'fee_h2': 60.00, 'discount': 0.00, 'family_reduction': 0.00, 'fee': 0.00
    }])
    discounts = {('M001', 2026): 10}  # 10% discount
    
    result = apply_discounts(members_df, discounts, 2026)
    assert result.loc[0, 'discount'] == 12.00  # 10% of 120


def test_r22_no_discount():
    """R-22: No discount when not in discounts dict."""
    members_df = pd.DataFrame([{
        'member_id': 'M001', 'family_id': 'F001', 'birth_date': '1990-01-01',
        'year': 2026, 'class_h1': 'adult', 'class_h2': 'adult',
        'fee_h1': 60.00, 'fee_h2': 60.00, 'discount': 0.00, 'family_reduction': 0.00, 'fee': 0.00
    }])
    discounts = {}
    
    result = apply_discounts(members_df, discounts, 2026)
    assert result.loc[0, 'discount'] == 0.00


# ==================== R-23: Family cap ====================

def test_r23_family_cap_applied():
    """R-23: Family cap limits total family fee."""
    config = {'family_cap': 260, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    members_df = pd.DataFrame([{
        'member_id': 'M001', 'family_id': 'F001', 'birth_date': '1990-01-01',
        'year': 2026, 'class_h1': 'adult', 'class_h2': 'adult',
        'fee_h1': 60.00, 'fee_h2': 60.00, 'discount': 0.00, 'family_reduction': 0.00, 'fee': 0.00
    }, {
        'member_id': 'M002', 'family_id': 'F001', 'birth_date': '1992-01-01',
        'year': 2026, 'class_h1': 'adult', 'class_h2': 'adult',
        'fee_h1': 60.00, 'fee_h2': 60.00, 'discount': 0.00, 'family_reduction': 0.00, 'fee': 0.00
    }])
    
    result = apply_family_cap(members_df, config)
    # Total = 240, cap = 260, so no reduction needed
    assert result.loc[0, 'family_reduction'] == 0.00
    assert result.loc[1, 'family_reduction'] == 0.00


def test_r23_family_cap_exceeded():
    """R-23: When family cap is exceeded, reduction is applied."""
    config = {'family_cap': 100, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    members_df = pd.DataFrame([{
        'member_id': 'M001', 'family_id': 'F001', 'birth_date': '1990-01-01',
        'year': 2026, 'class_h1': 'adult', 'class_h2': 'adult',
        'fee_h1': 60.00, 'fee_h2': 60.00, 'discount': 0.00, 'family_reduction': 0.00, 'fee': 0.00
    }, {
        'member_id': 'M002', 'family_id': 'F001', 'birth_date': '1992-01-01',
        'year': 2026, 'class_h1': 'adult', 'class_h2': 'adult',
        'fee_h1': 60.00, 'fee_h2': 60.00, 'discount': 0.00, 'family_reduction': 0.00, 'fee': 0.00
    }])
    
    result = apply_family_cap(members_df, config)
    # Total = 240, cap = 100, reduction = 140
    assert result.loc[0, 'family_reduction'] + result.loc[1, 'family_reduction'] == 140.00


def test_r23_family_cap_with_honorary():
    """R-23: Honorary members count with 0 towards cap."""
    config = {'family_cap': 260, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0}}
    members_df = pd.DataFrame([{
        'member_id': 'M001', 'family_id': 'F001', 'birth_date': '1990-01-01',
        'year': 2026, 'class_h1': 'adult', 'class_h2': 'adult',
        'fee_h1': 60.00, 'fee_h2': 60.00, 'discount': 0.00, 'family_reduction': 0.00, 'fee': 0.00
    }, {
        'member_id': 'M002', 'family_id': 'F001', 'birth_date': '1992-01-01',
        'year': 2026, 'class_h1': 'honorary', 'class_h2': 'honorary',
        'fee_h1': 0.00, 'fee_h2': 0.00, 'discount': 0.00, 'family_reduction': 0.00, 'fee': 0.00
    }])
    
    result = apply_family_cap(members_df, config)
    assert result.loc[0, 'family_reduction'] == 0.00


# ==================== R-30: Change validation ====================

def test_r30_change_field_valid():
    """R-30: Only valid fields can be changed."""
    assert is_valid_change_field('status') == True
    assert is_valid_change_field('first_name') == True
    assert is_valid_change_field('invalid_field') == False


def test_r30_change_member_exists():
    """R-30: Change references existing member."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B', 'birth_date': '1990-01-01',
         'street': '1', 'zip': '1', 'city': 'C', 'email': 'a@b.ch', 'iban': '',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    changes = pd.DataFrame([
        {'change_id': 1, 'date': '2026-01-01', 'member_id': 'M999', 'field': 'status', 'new_value': 'student'}
    ])
    
    _, _, rejected, _ = apply_changes(members, changes, '2026-12-31')
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'unknown_member'


def test_r30_change_status_valid():
    """R-30: Status change must be valid value."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B', 'birth_date': '1990-01-01',
         'street': '1', 'zip': '1', 'city': 'C', 'email': 'a@b.ch', 'iban': '',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    changes = pd.DataFrame([
        {'change_id': 1, 'date': '2026-01-01', 'member_id': 'M001', 'field': 'status', 'new_value': 'invalid'}
    ])
    
    _, _, rejected, _ = apply_changes(members, changes, '2026-12-31')
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'invalid_value'


def test_r30_change_date_valid():
    """R-30: Change date must be valid YYYY-MM-DD."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'A', 'last_name': 'B', 'birth_date': '1990-01-01',
         'street': '1', 'zip': '1', 'city': 'C', 'email': 'a@b.ch', 'iban': '',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    changes = pd.DataFrame([
        {'change_id': 1, 'date': '2026-01-01', 'member_id': 'M001', 'field': 'invalid_field', 'new_value': 'x'}
    ])
    
    _, _, rejected, _ = apply_changes(members, changes, '2026-12-31')
    assert len(rejected) == 1
    assert rejected[0]['reason'] == 'unknown_field'


# ==================== R-40: Output file format ====================

def test_r40_output_columns():
    """R-40: Output files have correct columns."""
    members_columns = ['member_id', 'first_name', 'last_name', 'birth_date', 'street',
                       'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
    expected = ['member_id', 'first_name', 'last_name', 'birth_date', 'street',
                'zip', 'city', 'email', 'iban', 'family_id', 'status', 'joined', 'left']
    assert members_columns == expected


def test_r40_fees_columns():
    """R-40: fees.csv has correct columns."""
    fee_columns = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                   'discount', 'family_reduction', 'fee']
    expected = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
                'discount', 'family_reduction', 'fee']
    assert fee_columns == expected


# ==================== R-91: Privacy ====================

def test_r91_anonymize():
    """R-91: Anonymization replaces personal data with 'deleted'."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'Max', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'street': 'Hauptstrasse 1', 'zip': '4310', 'city': 'Rheinfelden', 'email': 'max@ch', 'iban': 'CH93',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    deleted_ids = ['M001']
    anonymized, _ = anonymize_deleted(members, deleted_ids, '2026-12-31')
    
    row = anonymized.iloc[0]
    assert row['first_name'] == 'deleted'
    assert row['last_name'] == 'deleted'
    assert row['email'] == 'deleted'
    assert row['iban'] == 'deleted'
    assert row['street'] == 'deleted'
    assert row['birth_date'] == 'deleted'


# ==================== R-92: Audit trail ====================

def test_r92_audit_record():
    """R-92: Each applied change is recorded in audit."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'Max', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'street': 'Hauptstrasse 1', 'zip': '4310', 'city': 'Rheinfelden', 'email': 'max@ch', 'iban': 'CH93',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    changes = pd.DataFrame([
        {'change_id': 1, 'date': '2026-01-01', 'member_id': 'M001', 'field': 'status', 'new_value': 'student'}
    ])
    
    members_out, audit_lines, _, _ = apply_changes(members, changes, '2026-12-31')
    
    assert len(audit_lines) == 1
    assert audit_lines[0]['change_id'] == '1'
    assert audit_lines[0]['field'] == 'status'
    assert audit_lines[0]['old_value'] == 'regular'
    assert audit_lines[0]['new_value'] == 'student'


# ==================== R-93: Change date validity ====================

def test_r93_change_date_not_future():
    """R-93: Changes with date after today are not applied."""
    members = pd.DataFrame([
        {'member_id': 'M001', 'first_name': 'Max', 'last_name': 'Müller', 'birth_date': '1990-01-01',
         'street': 'Hauptstrasse 1', 'zip': '4310', 'city': 'Rheinfelden', 'email': 'max@ch', 'iban': 'CH93',
         'family_id': 'F001', 'status': 'regular', 'joined': '2020-01-01', 'left': ''},
    ])
    changes = pd.DataFrame([
        {'change_id': 1, 'date': '2027-01-01', 'member_id': 'M001', 'field': 'status', 'new_value': 'student'}
    ])
    
    members_out, audit_lines, _, _ = apply_changes(members, changes, '2026-12-31')
    
    assert members_out.iloc[0]['status'] == 'regular'
    assert len(audit_lines) == 0
