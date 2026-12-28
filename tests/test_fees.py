# tests/test_fees.py - Tests for fees module

import csv
import os
import tempfile
from fees import load_discounts, get_fee_class_for_date, compute_fee_for_half, compute_fees
from utils import parse_date


def test_compute_fee_for_half_adult_full():
    """R-21: Full year adult member pays half fee per half."""
    member = {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular',
              'joined': '2020-01-01', 'left': ''}
    config = {'fees': {'adult': 120}}
    cls, fee = compute_fee_for_half(member, config, (2026, 1, 1), (2026, 6, 30))
    assert cls == 'adult'
    assert fee == 60.0


def test_compute_fee_for_half_pensioner():
    """R-21: Pensioner pays half pensioner fee."""
    member = {'member_id': 'M002', 'birth_date': '1950-01-01', 'status': 'pensioner',
              'joined': '2020-01-01', 'left': ''}
    config = {'fees': {'pensioner': 40}}
    cls, fee = compute_fee_for_half(member, config, (2026, 1, 1), (2026, 6, 30))
    assert cls == 'pensioner'
    assert fee == 20.0


def test_compute_fee_for_half_left_before():
    """R-21: Member left before half start pays nothing."""
    member = {'member_id': 'M003', 'birth_date': '1990-01-01', 'status': 'regular',
              'joined': '2020-01-01', 'left': '2025-06-30'}
    config = {'fees': {'adult': 120}}
    cls, fee = compute_fee_for_half(member, config, (2026, 1, 1), (2026, 6, 30))
    assert cls == ''
    assert fee == 0.0


def test_compute_fee_for_half_joined_after():
    """R-21: Member joined after half end pays nothing."""
    member = {'member_id': 'M004', 'birth_date': '1990-01-01', 'status': 'regular',
              'joined': '2026-07-01', 'left': ''}
    config = {'fees': {'adult': 120}}
    cls, fee = compute_fee_for_half(member, config, (2026, 1, 1), (2026, 6, 30))
    assert cls == ''
    assert fee == 0.0


def test_load_discounts_basic():
    """Load discounts from a simple CSV."""
    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        f.write('member_id,year,percent\nM001,2026,10\nM002,2026,20\n')
        f.flush()
        discounts = load_discounts(f.name)
    assert discounts[('M001', 2026)] == 10
    assert discounts[('M002', 2026)] == 20
    os.unlink(f.name)


def test_load_discounts_missing_file():
    """Missing discount file returns empty dict."""
    discounts = load_discounts('/tmp/nonexistent_file.csv')
    assert discounts == {}


def test_fee_class_adult():
    """R-20: Regular adult under 65 gets adult class."""
    member = {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular'}
    cls = get_fee_class_for_date(member, (2026, 1, 1), {}, [])
    assert cls == 'adult'


def test_fee_class_youth():
    """R-20: Under 18 gets youth class."""
    member = {'member_id': 'M001', 'birth_date': '2010-06-15', 'status': 'regular'}
    cls = get_fee_class_for_date(member, (2026, 1, 1), {}, [])
    assert cls == 'youth'


def test_fee_class_student():
    """R-20: Student status gets student class."""
    member = {'member_id': 'M001', 'birth_date': '2000-01-01', 'status': 'student'}
    cls = get_fee_class_for_date(member, (2026, 1, 1), {}, [])
    assert cls == 'student'


def test_fee_class_pensioner_by_status():
    """R-20: Status=pensioner gets pensioner class."""
    member = {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'pensioner'}
    cls = get_fee_class_for_date(member, (2026, 1, 1), {}, [])
    assert cls == 'pensioner'


def test_fee_class_pensioner_by_age():
    """R-20: Age >= 65 gets pensioner class."""
    member = {'member_id': 'M001', 'birth_date': '1960-01-01', 'status': 'regular'}
    cls = get_fee_class_for_date(member, (2026, 1, 1), {}, [])
    assert cls == 'pensioner'


def test_fee_class_honorary():
    """R-20: Honorary members get honorary class."""
    member = {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'honorary'}
    cls = get_fee_class_for_date(member, (2026, 1, 1), {}, [])
    assert cls == 'honorary'


def test_fee_class_status_change_before_half():
    """R-20: Status change before half start applies."""
    member = {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular'}
    changes = [{'member_id': 'M001', 'field': 'status', 'new_value': 'pensioner', 'date': '2025-01-01'}]
    cls = get_fee_class_for_date(member, (2026, 1, 1), {}, changes)
    assert cls == 'pensioner'


def test_fee_class_status_change_after_half():
    """R-20: Status change after half start does not apply."""
    member = {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular'}
    changes = [{'member_id': 'M001', 'field': 'status', 'new_value': 'pensioner', 'date': '2026-07-01'}]
    cls = get_fee_class_for_date(member, (2026, 1, 1), {}, changes)
    assert cls == 'adult'


def test_fee_class_status_change_on_half_start():
    """R-20: Status change ON half start date applies."""
    member = {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular'}
    changes = [{'member_id': 'M001', 'field': 'status', 'new_value': 'pensioner', 'date': '2026-01-01'}]
    cls = get_fee_class_for_date(member, (2026, 1, 1), {}, changes)
    assert cls == 'pensioner'


def test_fee_class_status_change_before_half_early():
    """R-20: Status change before half start date applies."""
    member = {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular'}
    changes = [{'member_id': 'M001', 'field': 'status', 'new_value': 'pensioner', 'date': '2025-06-30'}]
    cls = get_fee_class_for_date(member, (2026, 7, 1), {}, changes)
    assert cls == 'pensioner'


def test_compute_fees_single_adult():
    """R-21: Full year adult pays full fee."""
    members = [{'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular',
                 'joined': '2020-01-01', 'left': '', 'family_id': ''}]
    config = {'year': 2026, 'today': '2026-12-31', 'fees': {'adult': 120}, 'family_cap': 200}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['member_id'] == 'M001'
    assert fees[0]['fee_h1'] == '60.00'
    assert fees[0]['fee_h2'] == '60.00'
    assert fees[0]['fee'] == '120.00'


def test_compute_fees_youth():
    """R-21: Youth pays youth fee."""
    members = [{'member_id': 'M001', 'birth_date': '2010-01-01', 'status': 'regular',
                 'joined': '2020-01-01', 'left': '', 'family_id': ''}]
    config = {'year': 2026, 'today': '2026-12-31', 'fees': {'youth': 30}, 'family_cap': 200}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['fee'] == '30.00'


def test_compute_fees_pensioner():
    """R-21: Pensioner pays pensioner fee."""
    members = [{'member_id': 'M001', 'birth_date': '1960-01-01', 'status': 'regular',
                 'joined': '2020-01-01', 'left': '', 'family_id': ''}]
    config = {'year': 2026, 'today': '2026-12-31', 'fees': {'pensioner': 40}, 'family_cap': 200}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['fee'] == '40.00'


def test_compute_fees_discount():
    """R-22: 10% discount on total."""
    members = [{'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular',
                 'joined': '2020-01-01', 'left': '', 'family_id': ''}]
    config = {'year': 2026, 'today': '2026-12-31', 'fees': {'adult': 120}, 'family_cap': 200}
    discounts = {('M001', 2026): 10}
    fees = compute_fees(members, config, discounts)
    assert len(fees) == 1
    assert fees[0]['discount'] == '12.00'
    assert fees[0]['fee'] == '108.00'


def test_compute_fees_family_cap():
    """R-23: Family cap limits total family fee."""
    members = [
        {'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular',
         'joined': '2020-01-01', 'left': '', 'family_id': 'F001'},
        {'member_id': 'M002', 'birth_date': '1992-01-01', 'status': 'regular',
         'joined': '2020-01-01', 'left': '', 'family_id': 'F001'},
    ]
    config = {'year': 2026, 'today': '2026-12-31', 'fees': {'adult': 120}, 'family_cap': 200}
    fees = compute_fees(members, config, {})
    assert len(fees) == 2
    # Total would be 240, cap is 200, youngest gets reduced
    assert float(fees[0]['fee']) + float(fees[1]['fee']) == 200.0


def test_compute_fees_left_during_year():
    """R-21: Member leaving mid-year only pays for periods they were a member."""
    members = [{'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular',
                 'joined': '2020-01-01', 'left': '2026-06-30', 'family_id': ''}]
    config = {'year': 2026, 'today': '2026-12-31', 'fees': {'adult': 120}, 'family_cap': 200}
    fees = compute_fees(members, config, {})
    assert len(fees) == 1
    assert fees[0]['fee_h1'] == '60.00'
    assert fees[0]['fee_h2'] == '0.00'


def test_compute_fees_no_fee_left_before_year():
    """R-21: Member left before year starts, no fee."""
    members = [{'member_id': 'M001', 'birth_date': '1990-01-01', 'status': 'regular',
                 'joined': '2020-01-01', 'left': '2025-12-31', 'family_id': ''}]
    config = {'year': 2026, 'today': '2026-12-31', 'fees': {'adult': 120}, 'family_cap': 200}
    fees = compute_fees(members, config, {})
    assert len(fees) == 0
