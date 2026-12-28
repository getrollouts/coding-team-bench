# Tests for R-20: Fee class
from datetime import date
from processor import compute_fee_class_on_date, get_effective_status


def test_honorary():
    """R-20: Honorary status"""
    m = {'status': 'honorary', '_original_status': 'honorary', '_status_changes': [],
         'birth_date': '1990-01-01'}
    assert compute_fee_class_on_date(m, date(2026, 1, 1)) == 'honorary'


def test_youth():
    """R-20: Youth - younger than 18"""
    m = {'status': 'regular', '_original_status': 'regular', '_status_changes': [],
         'birth_date': '2010-06-15'}
    assert compute_fee_class_on_date(m, date(2026, 1, 1)) == 'youth'
    # 18th birthday
    assert compute_fee_class_on_date(m, date(2028, 6, 14)) == 'youth'
    assert compute_fee_class_on_date(m, date(2028, 6, 15)) == 'adult'


def test_student():
    """R-20: Student status"""
    m = {'status': 'student', '_original_status': 'student', '_status_changes': [],
         'birth_date': '1990-01-01'}
    assert compute_fee_class_on_date(m, date(2026, 1, 1)) == 'student'


def test_pensioner_status():
    """R-20: Pensioner status"""
    m = {'status': 'pensioner', '_original_status': 'pensioner', '_status_changes': [],
         'birth_date': '1960-01-01'}
    assert compute_fee_class_on_date(m, date(2026, 1, 1)) == 'pensioner'


def test_pensioner_age():
    """R-20: Pensioner by age (65+)"""
    m = {'status': 'regular', '_original_status': 'regular', '_status_changes': [],
         'birth_date': '1961-01-01'}
    # On 65th birthday
    assert compute_fee_class_on_date(m, date(2026, 1, 1)) == 'pensioner'
    # Before 65th birthday
    assert compute_fee_class_on_date(m, date(2025, 12, 31)) == 'adult'


def test_adult():
    """R-20: Adult"""
    m = {'status': 'regular', '_original_status': 'regular', '_status_changes': [],
         'birth_date': '1990-01-01'}
    assert compute_fee_class_on_date(m, date(2026, 1, 1)) == 'adult'


def test_status_change_mid_year():
    """R-20: Status change affects fee class from the change date"""
    m = {'status': 'student', '_original_status': 'regular', '_status_changes': [(date(2026, 7, 19), 'student')],
         'birth_date': '1962-01-24'}
    # Before change: regular, age 64 -> adult
    assert compute_fee_class_on_date(m, date(2026, 1, 1)) == 'adult'
    # After change: student
    assert compute_fee_class_on_date(m, date(2026, 7, 19)) == 'student'
    assert compute_fee_class_on_date(m, date(2026, 7, 20)) == 'student'


def test_status_change_pensioner():
    """R-20: Status change to pensioner"""
    m = {'status': 'pensioner', '_original_status': 'regular', '_status_changes': [(date(2026, 3, 28), 'pensioner')],
         'birth_date': '1979-11-03'}
    # Before change: regular, age 46 -> adult
    assert compute_fee_class_on_date(m, date(2026, 1, 1)) == 'adult'
    # After change: pensioner
    assert compute_fee_class_on_date(m, date(2026, 3, 28)) == 'pensioner'
