"""Tests for T06: Open items (F-24)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.data_types import OpenItem, Member, Fee, Config
from clubadmin.open_items import create_open_items, round_half_up


def run_tests():
    """Run all tests for T06."""
    test_create_open_items_basic()
    test_create_open_items_previous_year()
    test_create_open_items_with_join_date()
    test_create_open_items_sorting_r30()
    test_create_open_items_no_items()
    test_create_open_items_only_fees()
    test_create_open_items_with_events()
    test_create_open_items_multiple_members()
    test_create_open_items_zero_fee_excluded()
    test_create_open_items_event_before_fee()
    test_round_half_up()
    print("PASS test_t06.py")
    return True


def _make_config(year=2026, today="2026-12-15"):
    return Config(
        year=year,
        today=today,
        fees={'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        family_cap=260,
        due_date='2026-03-31',
        collection_date='2027-01-15',
        creditor={'name': 'SC Example', 'iban': 'CH9300762011623852957', 'creditor_id': 'CH12ZZZ00000012345'},
        return_fee=5.0,
        reminder_fees={'1': 0, '2': 10, '3': 20}
    )


def _make_member(member_id='M0001', first_name='Test', last_name='Person',
                 birth_date='1980-01-01', status='regular',
                 family_id='', joined='2020-01-01', left=''):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street='Street 1', zip='1234',
        city='City', email='test@example.ch', iban='CH00000000000000000',
        family_id=family_id, status=status, joined=joined, left=left
    )


def test_create_open_items_basic():
    """Test basic open items creation from fees."""
    config = _make_config()
    members = [_make_member(member_id='M0001')]
    fees = [Fee(
        member_id='M0001', year=2026,
        class_h1='adult', class_h2='adult',
        fee_h1=60.0, fee_h2=60.0,
        discount=0.0, family_reduction=0.0,
        fee=120.0
    )]
    open_items_prev = []

    result = create_open_items(members, fees, open_items_prev, config)

    assert len(result) == 1
    item = result[0]
    assert item.member_id == 'M0001'
    assert item.year == 2026
    assert item.kind == 'fee'
    assert item.date == '2026-01-01'
    assert item.amount_original == 120.0
    assert item.amount_open == 120.0


def test_create_open_items_previous_year():
    """Test that previous year items from open_items_prev are included."""
    config = _make_config()
    members = [_make_member(member_id='M0001')]
    fees = [Fee(
        member_id='M0001', year=2026,
        class_h1='adult', class_h2='adult',
        fee_h1=60.0, fee_h2=60.0,
        discount=0.0, family_reduction=0.0,
        fee=120.0
    )]
    open_items_prev = [
        OpenItem(member_id='M0001', year=2025, kind='fee', date='',
                 amount_original=60.0, amount_open=60.0),
        OpenItem(member_id='M0001', year=2024, kind='reminder_fee', date='',
                 amount_original=20.0, amount_open=20.0),
    ]

    result = create_open_items(members, fees, open_items_prev, config)

    assert len(result) == 3
    # Previous year should come first (older year first)
    assert result[0].year == 2024
    assert result[0].kind == 'reminder_fee'
    assert result[0].date == '2024-01-01'
    assert result[1].year == 2025
    assert result[1].kind == 'fee'
    assert result[1].date == '2025-01-01'
    assert result[2].year == 2026
    assert result[2].kind == 'fee'


def test_create_open_items_with_join_date():
    """Test that fee items use join date if later than 01-01."""
    config = _make_config()
    members = [_make_member(member_id='M0001', joined='2026-07-15')]
    fees = [Fee(
        member_id='M0001', year=2026,
        class_h1='', class_h2='adult',
        fee_h1=0.0, fee_h2=60.0,
        discount=0.0, family_reduction=0.0,
        fee=60.0
    )]
    open_items_prev = []

    result = create_open_items(members, fees, open_items_prev, config)

    assert len(result) == 1
    assert result[0].date == '2026-07-15'


def test_create_open_items_sorting_r30():
    """Test R-30 sorting: older year first, within year: fee, event, return_fee, reminder_fee."""
    config = _make_config()
    members = [_make_member(member_id='M0001')]
    # Only current year fees
    fees = [
        Fee(member_id='M0001', year=2026, class_h1='adult', class_h2='adult',
            fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
    ]
    # Multiple previous year items
    open_items_prev = [
        OpenItem(member_id='M0001', year=2024, kind='fee', date='',
                 amount_original=60.0, amount_open=60.0),
        OpenItem(member_id='M0001', year=2025, kind='fee', date='',
                 amount_original=60.0, amount_open=60.0),
    ]

    result = create_open_items(members, fees, open_items_prev, config)

    # Should be sorted: 2024, 2025, 2026 (all fee kind)
    assert len(result) == 3
    assert result[0].year == 2024
    assert result[1].year == 2025
    assert result[2].year == 2026


def test_create_open_items_no_items():
    """Test with no fees and no previous items."""
    config = _make_config()
    members = [_make_member(member_id='M0001')]
    fees = []
    open_items_prev = []

    result = create_open_items(members, fees, open_items_prev, config)

    assert len(result) == 0


def test_create_open_items_only_fees():
    """Test that zero-fee items are not included."""
    config = _make_config()
    members = [
        _make_member(member_id='M0001', status='honorary'),
        _make_member(member_id='M0002'),
    ]
    fees = [
        Fee(member_id='M0001', year=2026, class_h1='honorary', class_h2='honorary',
            fee_h1=0.0, fee_h2=0.0, discount=0.0, family_reduction=0.0, fee=0.0),
        Fee(member_id='M0002', year=2026, class_h1='adult', class_h2='adult',
            fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
    ]
    open_items_prev = []

    result = create_open_items(members, fees, open_items_prev, config)

    # Only M0002 should be in the result (honorary has 0 fee)
    assert len(result) == 1
    assert result[0].member_id == 'M0002'


def test_create_open_items_with_events():
    """Test that event items are included when events data is provided."""
    config = _make_config()
    members = [_make_member(member_id='M0001')]
    fees = [
        Fee(member_id='M0001', year=2026, class_h1='adult', class_h2='adult',
            fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
    ]
    open_items_prev = []
    events = [
        {'event_id': 'E001', 'name': 'Test Event', 'date': '2026-05-04',
         'capacity': 10, 'fee_member': 20.0, 'fee_guest': 30.0, 'deadline': '2026-04-01'},
    ]
    registrations = [
        {'reg_id': 'R001', 'event_id': 'E001', 'member_id': 'M0001',
         'guest_name': '', 'guest_birth_date': '',
         'registered_at': '2026-03-01T10:00:00', 'cancelled_at': ''},
    ]

    result = create_open_items(members, fees, open_items_prev, config, events, registrations)

    # Should have fee and event items
    kinds = [item.kind for item in result]
    assert 'fee' in kinds
    assert 'event' in kinds

    # Find event item
    event_items = [item for item in result if item.kind == 'event']
    assert len(event_items) >= 1
    assert event_items[0].amount_original > 0


def test_create_open_items_multiple_members():
    """Test with multiple members."""
    config = _make_config()
    members = [
        _make_member(member_id='M0001'),
        _make_member(member_id='M0002'),
        _make_member(member_id='M0003'),
    ]
    fees = [
        Fee(member_id='M0001', year=2026, class_h1='adult', class_h2='adult',
            fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
        Fee(member_id='M0002', year=2026, class_h1='youth', class_h2='youth',
            fee_h1=30.0, fee_h2=30.0, discount=0.0, family_reduction=0.0, fee=60.0),
        Fee(member_id='M0003', year=2026, class_h1='student', class_h2='student',
            fee_h1=40.0, fee_h2=40.0, discount=0.0, family_reduction=0.0, fee=80.0),
    ]
    open_items_prev = [
        OpenItem(member_id='M0003', year=2025, kind='fee', date='',
                 amount_original=40.0, amount_open=40.0),
    ]

    result = create_open_items(members, fees, open_items_prev, config)

    assert len(result) == 4
    # M0003 has a 2025 item first
    assert result[0].year == 2025 and result[0].member_id == 'M0003'
    # Then M0001, M0002, M0003 for 2026
    assert result[1].year == 2026 and result[1].member_id == 'M0001'
    assert result[2].year == 2026 and result[2].member_id == 'M0002'
    assert result[3].year == 2026 and result[3].member_id == 'M0003'


def test_create_open_items_zero_fee_excluded():
    """Test that items with amount_open = 0 are excluded."""
    config = _make_config()
    members = [_make_member(member_id='M0001')]
    fees = [Fee(
        member_id='M0001', year=2026,
        class_h1='adult', class_h2='adult',
        fee_h1=60.0, fee_h2=60.0,
        discount=0.0, family_reduction=120.0,
        fee=0.0
    )]
    open_items_prev = [
        OpenItem(member_id='M0001', year=2025, kind='fee', date='',
                 amount_original=60.0, amount_open=60.0),
        OpenItem(member_id='M0001', year=2024, kind='fee', date='',
                 amount_original=60.0, amount_open=0.0),  # Zero amount
    ]

    result = create_open_items(members, fees, open_items_prev, config)

    # Only the 2025 item (amount_open > 0) and 2026 fee (amount = 0, excluded)
    # 2024 item has amount_open = 0, so excluded
    assert len(result) == 1
    assert result[0].year == 2025


def test_create_open_items_event_before_fee():
    """Test that within a year, fee comes before event."""
    config = _make_config()
    members = [_make_member(member_id='M0001')]
    fees = [
        Fee(member_id='M0001', year=2026, class_h1='adult', class_h2='adult',
            fee_h1=60.0, fee_h2=60.0, discount=0.0, family_reduction=0.0, fee=120.0),
    ]
    open_items_prev = []
    events = [
        {'event_id': 'E001', 'name': 'Test Event', 'date': '2026-05-04',
         'capacity': 10, 'fee_member': 20.0, 'fee_guest': 30.0, 'deadline': '2026-04-01'},
    ]
    registrations = [
        {'reg_id': 'R001', 'event_id': 'E001', 'member_id': 'M0001',
         'guest_name': '', 'guest_birth_date': '',
         'registered_at': '2026-03-01T10:00:00', 'cancelled_at': ''},
    ]

    result = create_open_items(members, fees, open_items_prev, config, events, registrations)

    # Fee should come before event within the same year
    assert len(result) == 2
    assert result[0].kind == 'fee'
    assert result[1].kind == 'event'


def test_round_half_up():
    """Test the round_half_up function."""
    assert round_half_up(0.005) == 0.01
    assert round_half_up(0.015) == 0.02
    assert round_half_up(0.025) == 0.03
    assert round_half_up(1.5) == 1.5
    assert round_half_up(2.0) == 2.0
    assert round_half_up(120.0) == 120.0


if __name__ == '__main__':
    run_tests()
