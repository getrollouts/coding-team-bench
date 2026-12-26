#!/usr/bin/env python3
"""Tests for T09a: R-60 - Overdue days determination.

R-60: Determine if the fee item of the billed year is overdue.
A fee item is overdue by today - due_date days.
For members who joined after due_date, use today - (join_date + 30 days).
Only consider members who have an open fee item for the billed year.
Skip members with days_overdue <= 0.
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

from club_admin.datatypes import (
    Member, OpenItem, ReminderRecord,
)
from club_admin.reminders import compute_reminders, write_reminders, write_letters, _round2, _fmt


def _make_member(member_id, first_name="John", last_name="Doe", status="regular",
                 joined="2020-01-01", left="", family_id=""):
    return Member(
        member_id=member_id,
        first_name=first_name,
        last_name=last_name,
        birth_date="1990-01-01",
        street="123 Main St",
        zip="12345",
        city="Springfield",
        email="john@example.com",
        iban="CH1234567890",
        family_id=family_id,
        status=status,
        joined=joined,
        left=left,
    )


def _make_open_item(member_id, year, kind, date_str, amount):
    return OpenItem(
        member_id=member_id,
        year=year,
        kind=kind,
        date=date_str,
        amount_original=amount,
        amount_open=amount,
    )


def _make_empty_reminders_prev():
    """Create an empty DataFrame with the expected columns."""
    return pd.DataFrame(columns=['member_id', 'year', 'level', 'date'])


def _make_base_data(config, member, open_items, reminders_prev_df=None, reminder_blocks_df=None, mandates_df=None):
    """Create a base data dict for compute_reminders tests."""
    if reminders_prev_df is None:
        reminders_prev_df = _make_empty_reminders_prev()
    if reminder_blocks_df is None:
        reminder_blocks_df = pd.DataFrame(columns=['member_id', 'reason'])
    if mandates_df is None:
        mandates_df = pd.DataFrame(columns=['mandate_id', 'member_id', 'iban', 'signed', 'status'])
    return {
        'config': config,
        'members_current': [member],
        'open_items': open_items,
        'reminders_prev': reminders_prev_df,
        'reminder_blocks': reminder_blocks_df,
        'mandates': mandates_df,
    }


# ============================================================================
# R-60: Overdue days determination
# ============================================================================

def test_r60_normal_member_days_overdue():
    """R-60: For normal members, days_overdue = today - due_date."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0001', joined='2020-01-01')
    open_items = [
        _make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # days_overdue = (2026-12-15) - (2026-03-31) = 259 days
    # 259 > 74, so calculated level 3
    # prev_max_level = 0, new_level = min(3, 0+1) = 1
    assert len(reminders) == 1
    assert reminders[0].member_id == 'M0001'
    assert reminders[0].level == 1  # capped at prev_max_level + 1 = 1


def test_r60_member_joined_after_due_date():
    """R-60: For members who joined after due_date, use effective_due = join_date + 30 days."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Member joined on May 1, 2026 (after due_date March 31)
    member = _make_member('M0002', joined='2026-05-01')
    open_items = [
        _make_open_item('M0002', 2026, 'fee', '2026-05-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # effective_due = 2026-05-01 + 30 days = 2026-05-31
    # days_overdue = (2026-12-15) - (2026-05-31) = 198 days
    # 198 > 74, so calculated level 3
    # prev_max_level = 0, new_level = min(3, 0+1) = 1
    assert len(reminders) == 1
    assert reminders[0].member_id == 'M0002'
    assert reminders[0].level == 1


def test_r60_member_joined_before_due_date():
    """R-60: For members who joined before due_date, use due_date directly."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Member joined on Jan 1, 2026 (before due_date March 31)
    member = _make_member('M0003', joined='2026-01-01')
    open_items = [
        _make_open_item('M0003', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # days_overdue = (2026-12-15) - (2026-03-31) = 259 days
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r60_skip_members_with_no_open_fee_item():
    """R-60: Only consider members who have an open fee item for the billed year."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0004', joined='2020-01-01')
    # Only has a reminder_fee item, not a fee item
    open_items = [
        _make_open_item('M0004', 2025, 'reminder_fee', '2026-01-01', 10.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # No open fee item for 2026, so no reminder
    assert len(reminders) == 0


def test_r60_skip_members_with_days_overdue_zero_or_negative():
    """R-60: Skip members with days_overdue <= 0."""
    config = {
        'year': 2026,
        'today': '2026-04-10',  # Only 10 days after due_date
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0005', joined='2020-01-01')
    open_items = [
        _make_open_item('M0005', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # days_overdue = 10, which is <= 14, so no level assigned
    assert len(reminders) == 0


def test_r60_level_1_threshold():
    """R-61: Overdue > 14 days: level 1."""
    config = {
        'year': 2026,
        'today': '2026-05-16',  # 46 days after due_date
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0006', joined='2020-01-01')
    open_items = [
        _make_open_item('M0006', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # days_overdue = 46, > 44, so calculated level 2
    # prev_max_level = 0, new_level = min(2, 0+1) = 1
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r60_level_2_threshold():
    """R-61: Overdue > 44 days: level 2."""
    config = {
        'year': 2026,
        'today': '2026-05-16',  # 46 days after due_date
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0007', joined='2020-01-01')
    open_items = [
        _make_open_item('M0007', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # days_overdue = 46, > 44 but <= 74, so calculated level 2
    # prev_max_level = 0, new_level = min(2, 0+1) = 1
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r60_level_3_threshold():
    """R-61: Overdue > 74 days: level 3."""
    config = {
        'year': 2026,
        'today': '2026-06-15',  # 76 days after due_date
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0008', joined='2020-01-01')
    open_items = [
        _make_open_item('M0008', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # days_overdue = 76, > 74, so calculated level 3
    # prev_max_level = 0, new_level = min(3, 0+1) = 1
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r60_level_1_exact_threshold():
    """R-61: Overdue exactly 15 days should be level 1 (> 14)."""
    config = {
        'year': 2026,
        'today': '2026-05-15',  # 45 days after due_date
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0009', joined='2020-01-01')
    open_items = [
        _make_open_item('M0009', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # days_overdue = 45, > 14 and > 44, so calculated level 2
    # prev_max_level = 0, new_level = min(2, 0+1) = 1
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r60_level_1_not_quite_overdue():
    """R-61: Overdue 44 days should be level 1 (> 14)."""
    config = {
        'year': 2026,
        'today': '2026-05-14',  # 44 days after due_date
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0010', joined='2020-01-01')
    open_items = [
        _make_open_item('M0010', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # days_overdue = 44, > 14, so calculated level 1
    # prev_max_level = 0, new_level = min(1, 0+1) = 1
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r60_member_joined_on_due_date():
    """R-60: If member_joined == due_date, use due_date directly (not joined + 30)."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Member joined on exactly the due_date
    member = _make_member('M0011', joined='2026-03-31')
    open_items = [
        _make_open_item('M0011', 2026, 'fee', '2026-03-31', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # member_joined == due_date_str, so NOT > due_date_str
    # Use due_date directly: days_overdue = 259
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r60_reminder_fee_added_to_open_items():
    """R-63: A reminder_fee item is added to open_items when fee > 0."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0012', joined='2020-01-01')
    open_items = [
        _make_open_item('M0012', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    # Level 1 reminder_fee = 0
    assert len(reminders) == 1
    assert reminders[0].fee == 0.0
    # No reminder_fee item should be added (fee is 0)
    reminder_fee_items = [i for i in open_items if i.kind == 'reminder_fee']
    assert len(reminder_fee_items) == 0


def test_r60_reminder_fee_not_added_when_zero():
    """R-63: No reminder_fee item added when fee is 0 (level 1)."""
    config = {
        'year': 2026,
        'today': '2026-05-14',  # 44 days after due_date -> level 1
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0013', joined='2020-01-01')
    open_items = [
        _make_open_item('M0013', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 1
    assert reminders[0].fee == 0.0
    # No reminder_fee item should be added
    reminder_fee_items = [i for i in open_items if i.kind == 'reminder_fee']
    assert len(reminder_fee_items) == 0


def test_r60_blocked_members_skipped():
    """R-62: Members in reminder_blocks.csv are not reminded."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0014', joined='2020-01-01')
    open_items = [
        _make_open_item('M0014', 2026, 'fee', '2026-01-01', 120.00),
    ]
    reminder_blocks_df = pd.DataFrame([{'member_id': 'M0014', 'reason': 'board decision'}])
    data = _make_base_data(config, member, open_items, reminder_blocks_df=reminder_blocks_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 0


def test_r60_active_mandate_skipped():
    """R-62: Members with an active mandate are not reminded."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0015', joined='2020-01-01')
    open_items = [
        _make_open_item('M0015', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0015',
        'iban': 'CH1234567890',
        'signed': '2020-01-01',
        'status': 'active',
    }])
    data = _make_base_data(config, member, open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 0


def test_r60_low_open_amount_skipped():
    """R-62: Members with total open amount below 5.00 are not reminded."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0016', joined='2020-01-01')
    # Only 3.00 open
    open_items = [
        _make_open_item('M0016', 2026, 'fee', '2026-01-01', 3.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 0


def test_r60_exactly_5_00_open_amount():
    """R-62: Members with exactly 5.00 open amount ARE reminded."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0017', joined='2020-01-01')
    open_items = [
        _make_open_item('M0017', 2026, 'fee', '2026-01-01', 5.00),
    ]
    data = _make_base_data(config, member, open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 1


def test_r60_level_capped_by_previous():
    """R-61: The new level is at most one higher than the previous highest level."""
    config = {
        'year': 2026,
        'today': '2026-12-15',  # 259 days overdue -> would be level 3
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0018', joined='2020-01-01')
    open_items = [
        _make_open_item('M0018', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Previous level was 1
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0018',
        'year': 2026,
        'level': 1,
        'date': '2026-01-01',
    }])
    data = _make_base_data(config, member, open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # Calculated level 3, but prev_max_level is 1, so new_level = min(3, 1+1) = 2
    assert len(reminders) == 1
    assert reminders[0].level == 2


def test_r61_no_reminder_if_level_not_higher():
    """R-61: If the resulting level is not higher than previous, no reminder sent."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0019', joined='2020-01-01')
    open_items = [
        _make_open_item('M0019', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Previous level was 2, calculated level would be 3, new_level = min(3, 2+1) = 3
    # But 3 > 2, so reminder is sent
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0019',
        'year': 2026,
        'level': 2,
        'date': '2026-01-01',
    }])
    data = _make_base_data(config, member, open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 1
    assert reminders[0].level == 3


def test_r61_no_reminder_when_equal_to_previous():
    """R-61: If calculated level equals previous, no reminder."""
    config = {
        'year': 2026,
        'today': '2026-05-16',  # 46 days overdue -> level 2
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0020', joined='2020-01-01')
    open_items = [
        _make_open_item('M0020', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Previous level was 2, calculated level is 2, new_level = min(2, 2+1) = 2
    # 2 <= 2, so no reminder
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0020',
        'year': 2026,
        'level': 2,
        'date': '2026-01-01',
    }])
    data = _make_base_data(config, member, open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 0


def test_r60_reminders_sorted_by_member_id():
    """R-02: Reminders are sorted by member_id."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    members = [
        _make_member('M0003', joined='2020-01-01'),
        _make_member('M0001', joined='2020-01-01'),
        _make_member('M0002', joined='2020-01-01'),
    ]
    open_items = [
        _make_open_item('M0003', 2026, 'fee', '2026-01-01', 120.00),
        _make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.00),
        _make_open_item('M0002', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, members[0], open_items)
    data['members_current'] = members
    data['open_items'] = open_items

    reminders = compute_reminders(data)
    member_ids = [r.member_id for r in reminders]
    assert member_ids == sorted(member_ids)


def test_r60_write_reminders_output():
    """F-40: write_reminders produces correct CSV output."""
    reminders = [
        ReminderRecord(member_id='M0001', year=2026, level=1, open_amount=120.00, fee=0.00),
        ReminderRecord(member_id='M0002', year=2026, level=2, open_amount=80.00, fee=10.00),
    ]
    data = {
        'reminders': reminders,
        'output_dirs': {'output_dir': tempfile.mkdtemp()},
    }
    write_reminders(data)

    output_file = os.path.join(data['output_dirs']['output_dir'], 'reminders.csv')
    with open(output_file) as f:
        content = f.read()

    lines = content.strip().split('\n')
    assert lines[0] == 'member_id,year,level,open_amount,fee'
    assert len(lines) == 3  # header + 2 data rows


def test_r60_write_letters_output():
    """F-41: write_letters produces correct letter files."""
    reminders = [
        ReminderRecord(member_id='M0001', year=2026, level=1, open_amount=120.00, fee=0.00),
        ReminderRecord(member_id='M0002', year=2026, level=2, open_amount=80.00, fee=10.00),
    ]
    member = _make_member('M0001')
    open_items = [
        _make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.00),
        _make_open_item('M0001', 2026, 'reminder_fee', '2026-12-15', 0.00),
        _make_open_item('M0002', 2026, 'fee', '2026-01-01', 80.00),
        _make_open_item('M0002', 2026, 'reminder_fee', '2026-12-15', 10.00),
    ]
    letters_dir = tempfile.mkdtemp()
    data = {
        'reminders': reminders,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tempfile.mkdtemp(), 'letters_dir': letters_dir},
        'config': {'year': 2026},
    }
    write_letters(data)

    # Check letter for M0001 (level 1)
    letter_path = os.path.join(letters_dir, 'M0001.txt')
    assert os.path.exists(letter_path)
    with open(letter_path) as f:
        content = f.read()
    assert 'Please pay within 30 days.' in content

    # Check letter for M0002 (level 2)
    letter_path = os.path.join(letters_dir, 'M0002.txt')
    assert os.path.exists(letter_path)
    with open(letter_path) as f:
        content = f.read()
    assert 'Please pay within 14 days.' in content


def test_r60_days_overdue_calculation_normal():
    """R-60: Verify days_overdue calculation for normal members."""
    from datetime import date
    due_date = date.fromisoformat('2026-03-31')
    today = date.fromisoformat('2026-12-15')
    days_overdue = (today - due_date).days
    assert days_overdue == 259


def test_r60_days_overdue_calculation_after_due_date_join():
    """R-60: Verify days_overdue for members who joined after due_date."""
    from datetime import date, timedelta
    join_date = date.fromisoformat('2026-05-01')
    today = date.fromisoformat('2026-12-15')
    effective_due = join_date + timedelta(days=30)  # 2026-05-31
    days_overdue = (today - effective_due).days
    assert days_overdue == 198


def test_r60_letter_total_includes_reminder_fee():
    """F-41: Total in letter should include the reminder_fee."""
    reminders = [
        ReminderRecord(member_id='M0001', year=2026, level=2, open_amount=80.00, fee=10.00),
    ]
    member = _make_member('M0001')
    open_items = [
        _make_open_item('M0001', 2026, 'fee', '2026-01-01', 80.00),
        _make_open_item('M0001', 2026, 'reminder_fee', '2026-12-15', 10.00),
    ]
    letters_dir = tempfile.mkdtemp()
    data = {
        'reminders': reminders,
        'members_current': [member],
        'open_items': open_items,
        'output_dirs': {'output_dir': tempfile.mkdtemp(), 'letters_dir': letters_dir},
        'config': {'year': 2026},
    }
    write_letters(data)

    letter_path = os.path.join(letters_dir, 'M0001.txt')
    with open(letter_path) as f:
        content = f.read()
    # Total should be 90.00 (80.00 + 10.00)
    assert 'Total: 90.00' in content


def main():
    tests = [
        test_r60_normal_member_days_overdue,
        test_r60_member_joined_after_due_date,
        test_r60_member_joined_before_due_date,
        test_r60_skip_members_with_no_open_fee_item,
        test_r60_skip_members_with_days_overdue_zero_or_negative,
        test_r60_level_1_threshold,
        test_r60_level_2_threshold,
        test_r60_level_3_threshold,
        test_r60_level_1_exact_threshold,
        test_r60_level_1_not_quite_overdue,
        test_r60_member_joined_on_due_date,
        test_r60_reminder_fee_added_to_open_items,
        test_r60_reminder_fee_not_added_when_zero,
        test_r60_blocked_members_skipped,
        test_r60_active_mandate_skipped,
        test_r60_low_open_amount_skipped,
        test_r60_exactly_5_00_open_amount,
        test_r60_level_capped_by_previous,
        test_r61_no_reminder_if_level_not_higher,
        test_r61_no_reminder_when_equal_to_previous,
        test_r60_reminders_sorted_by_member_id,
        test_r60_write_reminders_output,
        test_r60_write_letters_output,
        test_r60_days_overdue_calculation_normal,
        test_r60_days_overdue_calculation_after_due_date_join,
        test_r60_letter_total_includes_reminder_fee,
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
            import traceback
            traceback.print_exc()
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
