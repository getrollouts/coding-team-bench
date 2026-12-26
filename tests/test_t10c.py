"""Tests for T10c: Add reminder_fee items (R-63) and generate letter files (F-41)."""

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


def test_r63_reminder_fee_item_created():
    """R-63: A reminder_fee item is created when fee > 0."""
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
    assert len(reminder_items) == 1
    item = reminder_items[0]
    assert item['member_id'] == 'M0001'
    assert item['year'] == 2026
    assert item['kind'] == 'reminder_fee'
    assert item['date'] == '2026-05-16'
    assert item['amount_original'] == 10.0
    assert item['amount_open'] == 10.0


def test_r63_no_fee_item_when_fee_is_zero():
    """R-63: No reminder_fee item is created when fee is 0."""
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
    assert len(reminder_items) == 0


def test_r63_level_3_fee():
    """R-63: Level 3 reminder_fee item with fee 20."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-06-14',  # level 3, fee = 20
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
    assert len(reminder_items) == 1
    assert reminder_items[0]['amount_open'] == 20.0


def test_f41_letter_template_basic():
    """F-41: Letter file follows the exact template."""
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
    lines = letter.split('\n')
    assert lines[0] == 'Alice Test'
    assert lines[1] == 'Main St'
    assert lines[2] == '1234 City'
    assert lines[3] == ''
    assert lines[4] == 'Reminder 1 for the membership fee 2026'
    assert lines[5] == ''
    assert lines[6] == 'Dear Alice Test,'
    assert lines[7] == ''
    assert lines[8] == 'according to our records the following amounts are still open:'
    assert lines[9] == '  2026 fee 120.00'
    assert lines[10] == ''
    assert lines[11] == 'Total: 120.00'
    assert lines[12] == ''
    assert lines[13] == 'Please pay within 30 days.'
    assert lines[14] == ''
    assert lines[15] == 'SC Example, treasurer'
    # Letter ends with a newline
    assert letter.endswith('\n')


def test_f41_letter_with_reminder_fee():
    """F-41: Letter includes reminder_fee line when fee > 0."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', 'Main St', '1234',
                     'City', '', '', '', 'regular', '2020-01-01', ''),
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

    assert 'M0001.txt' in letters
    letter = letters['M0001.txt']
    lines = letter.split('\n')
    # Should have fee and reminder_fee lines
    assert '  2026 fee 120.00' in letter
    assert '  2026 reminder_fee 10.00' in letter
    # Total should include the fee
    assert 'Total: 130.00' in letter
    assert 'Please pay within 14 days.' in letter


def test_f41_letter_level_3():
    """F-41: Level 3 letter has the final notice text."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', 'Main St', '1234',
                     'City', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-06-14',  # level 3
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
    assert 'This is our final notice. Please pay within 10 days.' in letter


def test_f41_letter_multiple_open_items():
    """F-41: Letter lists all open items in R-30 order."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', 'Main St', '1234',
                     'City', '', '', '', 'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 40.0, 15.0, '2026-01-01'),
        _make_open_item('M0001', 2026, 'event', 35.0, 35.0, '2026-06-11'),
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
    lines = letter.split('\n')
    # Items should be in R-30 order: fee before event
    fee_line_idx = None
    event_line_idx = None
    for i, line in enumerate(lines):
        if '2026 fee 15.00' in line:
            fee_line_idx = i
        if '2026 event 35.00' in line:
            event_line_idx = i
    assert fee_line_idx is not None
    assert event_line_idx is not None
    assert fee_line_idx < event_line_idx
    # Total should be 50.00
    assert 'Total: 50.00' in letter


def test_f41_letter_no_reminder_fee_line_when_fee_is_zero():
    """F-41: Letter does not include reminder_fee line when fee is 0."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', 'Main St', '1234',
                     'City', '', '', '', 'regular', '2020-01-01', ''),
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

    assert 'M0001.txt' in letters
    letter = letters['M0001.txt']
    assert 'reminder_fee' not in letter
    assert 'Total: 120.00' in letter


def test_r63_reminder_fee_items_returned_for_integration():
    """R-63: reminder_fee items are returned for integration with open_items pipeline."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
        _make_member('M0002', 'Bob', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
        _make_open_item('M0002', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
    ]
    config = {
        'year': 2026,
        'today': '2026-05-16',  # level 2 for both, fee = 10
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

    # Both members get reminders
    assert len(reminders) == 2
    # Both get reminder_fee items
    assert len(reminder_items) == 2
    for item in reminder_items:
        assert item['kind'] == 'reminder_fee'
        assert item['amount_open'] == 10.0
        assert item['date'] == '2026-05-16'


def test_f41_letter_file_naming():
    """F-41: Letter files use .txt extension with member_id."""
    members = [
        _make_member('M0001', 'Alice', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
        _make_member('M0042', 'Bob', 'Test', '1990-01-01', '', '', '', '', '', '',
                     'regular', '2020-01-01', ''),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
        _make_open_item('M0042', 2026, 'fee', 120.0, 120.0, '2026-01-01'),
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
    assert 'M0042.txt' in letters
    assert len(letters) == 2


def test_f41_letter_content_structure():
    """F-41: Letter has the correct structure with all required sections."""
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

    letter = letters['M0001.txt']

    # Check all required sections
    assert 'Alice Test' in letter  # name
    assert 'Main St' in letter  # street
    assert '1234 City' in letter  # zip city
    assert 'Reminder 1 for the membership fee 2026' in letter  # header
    assert 'Dear Alice Test,' in letter  # salutation
    assert 'according to our records the following amounts are still open:' in letter
    assert '  2026 fee 120.00' in letter  # open items
    assert 'Total: 120.00' in letter  # total
    assert 'Please pay within 30 days.' in letter  # payment instruction
    assert 'SC Example, treasurer' in letter  # signature
    assert letter.endswith('\n')  # ends with newline
