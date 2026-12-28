# Tests for R-21, R-22, R-23: Fees
from datetime import date
from processor import compute_fees, round2


def test_basic_fee():
    """R-21: Basic fee for an adult member for a full year"""
    members = [{'member_id': 'M0001', 'status': 'regular', '_original_status': 'regular',
                '_status_changes': [], 'birth_date': '1990-01-01',
                'street': '', 'zip': '', 'city': '', 'email': '', 'iban': '',
                'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
              'family_cap': 260}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['member_id'] == 'M0001'
    assert fees[0]['class_h1'] == 'adult'
    assert fees[0]['class_h2'] == 'adult'
    assert fees[0]['fee_h1'] == 60.0
    assert fees[0]['fee_h2'] == 60.0
    assert fees[0]['fee'] == 120.0


def test_half_year_fee():
    """R-21: Fee for a member joining mid-year"""
    members = [{'member_id': 'M0001', 'status': 'regular', '_original_status': 'regular',
                '_status_changes': [], 'birth_date': '1990-01-01',
                'street': '', 'zip': '', 'city': '', 'email': '', 'iban': '',
                'family_id': '', 'joined': '2026-07-01', 'left': ''}]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
              'family_cap': 260}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['class_h1'] == ''
    assert fees[0]['fee_h1'] == 0.0
    assert fees[0]['class_h2'] == 'adult'
    assert fees[0]['fee_h2'] == 60.0
    assert fees[0]['fee'] == 60.0


def test_left_member():
    """R-21: Member who left mid-year"""
    members = [{'member_id': 'M0001', 'status': 'regular', '_original_status': 'regular',
                '_status_changes': [], 'birth_date': '1990-01-01',
                'street': '', 'zip': '', 'city': '', 'email': '', 'iban': '',
                'family_id': '', 'joined': '2020-01-01', 'left': '2026-06-30'}]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
              'family_cap': 260}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['class_h1'] == 'adult'
    assert fees[0]['fee_h1'] == 60.0
    assert fees[0]['class_h2'] == ''
    assert fees[0]['fee_h2'] == 0.0
    assert fees[0]['fee'] == 60.0


def test_discount():
    """R-22: Discount applied"""
    members = [{'member_id': 'M0001', 'status': 'regular', '_original_status': 'regular',
                '_status_changes': [], 'birth_date': '1990-01-01',
                'street': '', 'zip': '', 'city': '', 'email': '', 'iban': '',
                'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
              'family_cap': 260}
    discounts = {'M0001': {2026: 20.0}}
    fees = compute_fees(members, config, discounts)
    assert len(fees) == 1
    assert fees[0]['discount'] == 24.0  # 20% of 120
    assert fees[0]['fee'] == 96.0


def test_honorary_fee():
    """R-20/R-21: Honorary members have 0 fee"""
    members = [{'member_id': 'M0001', 'status': 'honorary', '_original_status': 'honorary',
                '_status_changes': [], 'birth_date': '1990-01-01',
                'street': '', 'zip': '', 'city': '', 'email': '', 'iban': '',
                'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
              'family_cap': 260}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['fee'] == 0.0


def test_youth_fee():
    """R-20: Youth fee"""
    members = [{'member_id': 'M0001', 'status': 'regular', '_original_status': 'regular',
                '_status_changes': [], 'birth_date': '2010-06-15',
                'street': '', 'zip': '', 'city': '', 'email': '', 'iban': '',
                'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
              'family_cap': 260}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['class_h1'] == 'youth'
    assert fees[0]['class_h2'] == 'youth'
    assert fees[0]['fee'] == 60.0


def test_pensioner_fee():
    """R-20: Pensioner fee"""
    members = [{'member_id': 'M0001', 'status': 'pensioner', '_original_status': 'pensioner',
                '_status_changes': [], 'birth_date': '1960-01-01',
                'street': '', 'zip': '', 'city': '', 'email': '', 'iban': '',
                'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
              'family_cap': 260}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['class_h1'] == 'pensioner'
    assert fees[0]['class_h2'] == 'pensioner'
    assert fees[0]['fee'] == 80.0


def test_student_fee():
    """R-20: Student fee"""
    members = [{'member_id': 'M0001', 'status': 'student', '_original_status': 'student',
                '_status_changes': [], 'birth_date': '1990-01-01',
                'street': '', 'zip': '', 'city': '', 'email': '', 'iban': '',
                'family_id': '', 'joined': '2020-01-01', 'left': ''}]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
              'family_cap': 260}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['class_h1'] == 'student'
    assert fees[0]['class_h2'] == 'student'
    assert fees[0]['fee'] == 80.0


def test_no_fee_for_member_not_in_year():
    """R-21: Member who joined after the year"""
    members = [{'member_id': 'M0001', 'status': 'regular', '_original_status': 'regular',
                '_status_changes': [], 'birth_date': '1990-01-01',
                'street': '', 'zip': '', 'city': '', 'email': '', 'iban': '',
                'family_id': '', 'joined': '2027-01-01', 'left': ''}]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
              'family_cap': 260}
    fees = compute_fees(members, config, {})
    assert len(fees) == 0


def test_no_fee_for_member_left_before_year():
    """R-21: Member who left before the year"""
    members = [{'member_id': 'M0001', 'status': 'regular', '_original_status': 'regular',
                '_status_changes': [], 'birth_date': '1990-01-01',
                'street': '', 'zip': '', 'city': '', 'email': '', 'iban': '',
                'family_id': '', 'joined': '2020-01-01', 'left': '2025-12-31'}]
    config = {'year': 2026, 'fees': {'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
              'family_cap': 260}
    fees = compute_fees(members, config, {})
    assert len(fees) == 0
