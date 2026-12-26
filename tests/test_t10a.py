"""Tests for T10a: Determine overdue fee items (R-60) and skip conditions (R-62)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.reminders import identify_overdue_items


def _make_member(member_id, first_name, last_name, birth_date, street, zip_code,
                 city, email, iban, family_id, status, joined, left):
    return {
        'member_id': member_id,
        'first_name': first_name,
        'last_name': last_name,
        'birth_date': birth_date,
        'street': street,
        'zip': zip_code,
        'city': city,
        'email': email,
        'iban': iban,
        'family_id': family_id,
        'status': status,
        'joined': joined,
        'left': left,
    }


def _make_open_item(member_id, year, kind, amount_original, amount_open, date=None):
    item = {
        'member_id': member_id,
        'year': year,
        'kind': kind,
        'amount_original': amount_original,
        'amount_open': amount_open,
    }
    if date:
        item['date'] = date
    return item


def test_r60_overdue_basic():
    """R-60: A fee item is overdue if today - due_date > 0 days."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # M0001 should be identified as overdue
    # today (2026-12-15) - due_date (2026-03-31) = 259 days > 0
    assert len(result) == 1
    assert result[0]['member_id'] == 'M0001'
    assert float(result[0]['open_amount']) == 120.0


def test_r60_joined_after_due_date():
    """R-60: For members who joined after due_date, overdue = today - (join_date + 30 days)."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2026-05-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 60.0, 60.0, '2026-05-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-07-15',  # 2026-05-01 + 30 = 2026-05-31, 2026-07-15 - 2026-05-31 = 45 days
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # joined_date (2026-05-01) > due_date (2026-03-31), so reference = 2026-05-01 + 30 = 2026-05-31
    # today (2026-07-15) - 2026-05-31 = 45 days > 0
    assert len(result) == 1
    assert result[0]['member_id'] == 'M0001'
    assert float(result[0]['open_amount']) == 60.0


def test_r60_not_overdue():
    """R-60: If today - due_date <= 0, the item is not overdue."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-03-30',  # one day before due_date
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # today (2026-03-30) - due_date (2026-03-31) = -1 day, not overdue
    assert len(result) == 0


def test_r60_no_fee_items():
    """R-60: Only year-fee items of the billed year are considered."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2025, 'fee', 60.0, 60.0, '2025-01-01'),  # previous year
        _make_open_item('M0001', 2026, 'event', 20.0, 20.0, '2026-06-01'),  # event, not fee
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # No year-fee items of 2026, so no overdue items
    assert len(result) == 0


def test_r62_blocked_member():
    """R-62: Skip members in reminder_blocks.csv."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
    }
    reminder_blocks = [
        {'member_id': 'M0001', 'reason': 'paid_in_advance'},
    ]
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # M0001 is blocked, should not be in result
    assert len(result) == 0


def test_r62_active_mandate():
    """R-62: Skip members with an active mandate (R-80)."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
    }
    reminder_blocks = []
    mandates = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'iban': 'CH12345678901234567', 'signed': '2026-01-01', 'status': 'active'},
    ]

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # M0001 has an active mandate, should not be in result
    assert len(result) == 0


def test_r62_mandate_not_signed_yet():
    """R-62: A mandate not yet signed is not active."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
    }
    reminder_blocks = []
    mandates = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'iban': 'CH12345678901234567', 'signed': '2027-01-01', 'status': 'active'},
    ]

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # Mandate signed in the future, not active yet
    assert len(result) == 1
    assert result[0]['member_id'] == 'M0001'


def test_r62_mandate_member_left():
    """R-62: A mandate is not active if the member has left before collection_date."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', '2026-06-30'),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 60.0, 60.0, '2026-07-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
    }
    reminder_blocks = []
    mandates = [
        {'mandate_id': 'MD0001', 'member_id': 'M0001', 'iban': 'CH12345678901234567', 'signed': '2026-01-01', 'status': 'active'},
    ]

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # Member left on 2026-06-30, before collection_date 2027-01-15
    # So mandate is not active, member should be in result
    assert len(result) == 1
    assert result[0]['member_id'] == 'M0001'


def test_r62_open_amount_below_threshold():
    """R-62: Skip members whose total open amount is below 5.00."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 3.0, 3.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # Total open amount is 3.00, below 5.00 threshold
    assert len(result) == 0


def test_r62_open_amount_at_threshold():
    """R-62: Members with open amount exactly 5.00 are NOT skipped."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 5.0, 5.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # Total open amount is 5.00, not below 5.00
    assert len(result) == 1
    assert result[0]['member_id'] == 'M0001'


def test_r62_open_amount_above_threshold():
    """R-62: Members with open amount above 5.00 qualify."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 5.01, 5.01, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # Total open amount is 5.01, above 5.00
    assert len(result) == 1
    assert result[0]['member_id'] == 'M0001'


def test_r62_multiple_conditions():
    """R-62: Multiple skip conditions can apply."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),  # blocked
        _make_open_item('M0002', 2026, 'fee', 120.0, 120.0, '2026-01-01'),  # active mandate
        _make_open_item('M0003', 2026, 'fee', 120.0, 120.0, '2026-01-01'),  # qualifies
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
    }
    reminder_blocks = [
        {'member_id': 'M0001', 'reason': 'blocked'},
    ]
    mandates = [
        {'mandate_id': 'MD0001', 'member_id': 'M0002', 'iban': 'CH12345678901234567', 'signed': '2026-01-01', 'status': 'active'},
    ]

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # Only M0003 qualifies
    assert len(result) == 1
    assert result[0]['member_id'] == 'M0003'


def test_r62_member_with_no_joined_date():
    """R-60: Members without a joined date use due_date as reference."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # No joined date, use due_date as reference
    # today (2026-12-15) - due_date (2026-03-31) = 259 days > 0
    assert len(result) == 1
    assert result[0]['member_id'] == 'M0001'


def test_r62_empty_input():
    """Test with empty inputs."""
    result = identify_overdue_items([], [], {'year': 2026, 'today': '2026-12-15', 'due_date': '2026-03-31'}, [], [])
    assert len(result) == 0


def test_r62_multiple_members_qualify():
    """Test that multiple members can qualify."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
        _make_open_item('M0002', 2026, 'fee', 80.0, 80.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # Both members qualify
    assert len(result) == 2
    member_ids = {r['member_id'] for r in result}
    assert 'M0001' in member_ids
    assert 'M0002' in member_ids


def test_r62_result_contains_open_amount():
    """Test that the result contains the correct open_amount."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 80.0, '2026-01-01'),  # 40 already paid
        _make_open_item('M0001', 2025, 'fee', 60.0, 60.0, '2025-01-01'),  # previous year, still open
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # open_amount should be total open amount (80.0 + 60.0 = 140.0)
    assert len(result) == 1
    assert float(result[0]['open_amount']) == 140.0


def test_r62_result_sorted_by_member_id():
    """Test that results are sorted by member_id."""
    members = [
        _make_member('M0003', 'Charlie', 'Test', '1980-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1985-01-01', '', '', '', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0003', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
        _make_open_item('M0002', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
    }
    reminder_blocks = []
    mandates = []

    result = identify_overdue_items(members, open_items, config, reminder_blocks, mandates)

    # Results should be sorted by member_id
    assert result[0]['member_id'] == 'M0001'
    assert result[1]['member_id'] == 'M0002'
    assert result[2]['member_id'] == 'M0003'
