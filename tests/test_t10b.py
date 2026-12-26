"""Tests for T10b: Calculate reminder levels (R-61) and produce reminders.csv (F-40)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.reminders import process_reminders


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


def _make_reminder_prev(member_id, year, level, date):
    return {
        'member_id': member_id,
        'year': year,
        'level': str(level),
        'date': date,
    }


def test_r61_level_1_basic():
    """R-61: Overdue > 14 days = level 1."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-04-20',  # 20 days after due_date (2026-03-31)
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    reminders_prev = []
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    assert len(reminders) == 1
    assert reminders[0]['level'] == '1'
    assert reminders[0]['open_amount'] == '120.00'
    assert reminders[0]['fee'] == '0.00'


def test_r61_level_2():
    """R-61: Overdue > 44 days = level 2."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-05-16',  # 46 days after due_date
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    reminders_prev = []
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    assert len(reminders) == 1
    assert reminders[0]['level'] == '2'
    assert reminders[0]['fee'] == '10.00'


def test_r61_level_3():
    """R-61: Overdue > 74 days = level 3."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-06-14',  # 75 days after due_date
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    reminders_prev = []
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    assert len(reminders) == 1
    assert reminders[0]['level'] == '3'
    assert reminders[0]['fee'] == '20.00'


def test_r61_max_level_increase():
    """R-61: New level at most one higher than previous level."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-06-14',  # 75 days overdue -> would be level 3
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Previous reminder was level 1
    reminders_prev = [
        _make_reminder_prev('M0001', 2026, 1, '2026-05-01'),
    ]
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    # Calculated level would be 3, but previous was 1, so max is 2
    assert len(reminders) == 1
    assert reminders[0]['level'] == '2'
    assert reminders[0]['fee'] == '10.00'


def test_r61_no_reminder_if_level_not_higher():
    """R-61: If resulting level is not higher than previous, no reminder."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-04-20',  # 20 days overdue -> level 1
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Previous reminder was already level 1
    reminders_prev = [
        _make_reminder_prev('M0001', 2026, 1, '2026-03-15'),
    ]
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    # Calculated level is 1, previous is 1, so no reminder
    assert len(reminders) == 0


def test_r61_higher_previous_level():
    """R-61: If previous level is higher than calculated, no reminder."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-04-20',  # 20 days overdue -> would be level 1
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Previous reminder was level 2 (from a different year or earlier)
    reminders_prev = [
        _make_reminder_prev('M0001', 2026, 2, '2026-03-01'),
    ]
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    # Calculated level is 1, previous is 2, 1 <= 2 so no reminder
    assert len(reminders) == 0


def test_r61_no_prev_reminder():
    """R-61: No previous reminder means level 0."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-04-20',  # 20 days overdue -> level 1
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    reminders_prev = []  # No previous reminders
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    # No previous reminder (level 0), calculated level 1 > 0, so reminder
    assert len(reminders) == 1
    assert reminders[0]['level'] == '1'


def test_r61_joined_after_due_date():
    """R-61: For members who joined after due_date, use join_date + 30."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2026-05-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 60.0, 60.0, '2026-05-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-07-15',  # 2026-05-01 + 30 = 2026-05-31, 2026-07-15 - 2026-05-31 = 45 days
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    reminders_prev = []
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    # 45 days overdue -> level 2
    assert len(reminders) == 1
    assert reminders[0]['level'] == '2'


def test_f40_reminders_csv_format():
    """F-40: Check the columns of reminders.csv."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-04-20',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    reminders_prev = []
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    assert len(reminders) == 1
    r = reminders[0]
    assert 'member_id' in r
    assert 'year' in r
    assert 'level' in r
    assert 'open_amount' in r
    assert 'fee' in r
    assert r['member_id'] == 'M0001'
    assert r['year'] == '2026'
    assert r['level'] == '1'
    assert r['open_amount'] == '120.00'
    assert r['fee'] == '0.00'


def test_r61_reminder_fee_item():
    """R-63: When fee > 0, create a reminder_fee item."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-05-16',  # level 2, fee = 10
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    reminders_prev = []
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    assert len(reminders) == 1
    assert reminders[0]['fee'] == '10.00'
    assert len(reminder_items) == 1
    item = reminder_items[0]
    assert item['kind'] == 'reminder_fee'
    assert item['amount_open'] == 10.0
    assert item['member_id'] == 'M0001'


def test_r61_no_fee_item_when_fee_is_zero():
    """R-63: When fee is 0, no reminder_fee item is created."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-04-20',  # level 1, fee = 0
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    reminders_prev = []
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    assert len(reminders) == 1
    assert reminders[0]['fee'] == '0.00'
    assert len(reminder_items) == 0


def test_f40_letters_have_txt_extension():
    """F-41: Letter files should have .txt extension."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', 'Main St', '1234',
                     'City', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-04-20',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    reminders_prev = []
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    assert 'M0001.txt' in letters
    letter = letters['M0001.txt']
    assert 'Alice Test' in letter
    assert 'Reminder 1' in letter


def test_r61_multiple_members():
    """R-61: Multiple members with different overdue periods."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
        _make_member('M0003', 'Charlie', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
        _make_open_item('M0002', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
        _make_open_item('M0003', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-06-15',  # 107 days overdue -> level 3
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # M0001 has prev level 1, M0002 has prev level 0, M0003 has prev level 2
    reminders_prev = [
        _make_reminder_prev('M0001', 2026, 1, '2026-05-01'),
        _make_reminder_prev('M0003', 2026, 2, '2026-05-01'),
    ]
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    # M0001: calculated 3, prev 1, max 2 -> level 2
    # M0002: calculated 3, prev 0, max 1 -> level 1
    # M0003: calculated 3, prev 2, max 3 -> level 3
    assert len(reminders) == 3

    by_id = {r['member_id']: r for r in reminders}
    assert by_id['M0001']['level'] == '2'
    assert by_id['M0002']['level'] == '1'
    assert by_id['M0003']['level'] == '3'


def test_r61_reminders_sorted_by_member_id():
    """R-02: Reminders are sorted by member_id."""
    members = [
        _make_member('M0003', 'Charlie', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0003', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
        _make_open_item('M0002', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-04-20',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    reminders_prev = []
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    assert len(reminders) == 3
    assert reminders[0]['member_id'] == 'M0001'
    assert reminders[1]['member_id'] == 'M0002'
    assert reminders[2]['member_id'] == 'M0003'


def test_r61_max_one_higher_with_higher_prev():
    """R-61: Level capped at prev + 1, even if calculated level is much higher."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-12-15',  # 259 days overdue -> would be level 3
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Previous level is 2
    reminders_prev = [
        _make_reminder_prev('M0001', 2026, 2, '2026-06-01'),
    ]
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    # Calculated 3, prev 2, so max is 3
    assert len(reminders) == 1
    assert reminders[0]['level'] == '3'
    assert reminders[0]['fee'] == '20.00'


def test_r61_prev_level_capped_at_one():
    """R-61: If prev is 2 and calculated would be 3, level 3 is allowed (2+1=3)."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-04-20',  # 20 days overdue -> calculated 1
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Previous level is 0
    reminders_prev = []
    reminder_blocks = []
    mandates = []

    reminders, letters, reminder_items = process_reminders(
        members, open_items, [], config, reminders_prev, reminder_blocks, mandates
    )

    # Calculated 1, prev 0, 1 > 0 so level 1
    assert len(reminders) == 1
    assert reminders[0]['level'] == '1'
