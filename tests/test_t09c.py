"""Tests for T09c: R-63 (reminder_fee item) and F-40 (reminders.csv output).

R-63: A reminder of level L adds a reminder_fee item of reminder_fees[L] (if > 0)
dated today.

F-40: Write reminders.csv with columns member_id, year, level, open_amount, fee.
open_amount = total open amount of the member before the new fee.
Sort by member_id per R-02.
The reminder_fee items must be added to the open_items list for downstream processing.
"""

import os
import sys
import tempfile
import csv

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


def _make_open_item(member_id, year, kind, date_str, amount, event_id=""):
    return OpenItem(
        member_id=member_id,
        year=year,
        kind=kind,
        date=date_str,
        amount_original=amount,
        amount_open=amount,
        event_id=event_id,
    )


def _make_empty_reminders_prev():
    """Create an empty DataFrame with the expected columns."""
    return pd.DataFrame(columns=['member_id', 'year', 'level', 'date'])


def _make_base_data(config, members, open_items, reminders_prev_df=None,
                    reminder_blocks_df=None, mandates_df=None):
    """Create a base data dict for compute_reminders tests."""
    if reminders_prev_df is None:
        reminders_prev_df = _make_empty_reminders_prev()
    if reminder_blocks_df is None:
        reminder_blocks_df = pd.DataFrame(columns=['member_id', 'reason'])
    if mandates_df is None:
        mandates_df = pd.DataFrame(columns=['mandate_id', 'member_id', 'iban', 'signed', 'status'])
    return {
        'config': config,
        'members_current': members,
        'open_items': open_items,
        'reminders_prev': reminders_prev_df,
        'reminder_blocks': reminder_blocks_df,
        'mandates': mandates_df,
    }


# ============================================================================
# R-63: Reminder fee item
# ============================================================================

def test_r63_level_2_fee_added_to_open_items():
    """R-63: A level 2 reminder adds a reminder_fee item of 10.00."""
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
    # Set previous level 1 so new level can be 2
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0001',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # days_overdue = 259, calculated level 3
    # prev_max_level = 1, new_level = min(3, 1+1) = 2
    assert len(reminders) == 1
    assert reminders[0].level == 2
    assert reminders[0].fee == 10.00

    # Check that a reminder_fee item was added to open_items
    reminder_fee_items = [i for i in open_items if i.kind == 'reminder_fee']
    assert len(reminder_fee_items) == 1
    ri = reminder_fee_items[0]
    assert ri.member_id == 'M0001'
    assert ri.year == 2026
    assert ri.kind == 'reminder_fee'
    assert ri.amount_original == 10.00
    assert ri.amount_open == 10.00


def test_r63_level_3_fee_added_to_open_items():
    """R-63: A level 3 reminder adds a reminder_fee item of 20.00."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0002', joined='2020-01-01')
    open_items = [
        _make_open_item('M0002', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Set previous level 2 so new level can be 3
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0002',
        'year': 2026,
        'level': 2,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # days_overdue = 259, calculated level 3
    # prev_max_level = 2, new_level = min(3, 2+1) = 3
    assert len(reminders) == 1
    assert reminders[0].level == 3
    assert reminders[0].fee == 20.00

    # Check that a reminder_fee item was added to open_items
    reminder_fee_items = [i for i in open_items if i.kind == 'reminder_fee']
    assert len(reminder_fee_items) == 1
    ri = reminder_fee_items[0]
    assert ri.member_id == 'M0002'
    assert ri.year == 2026
    assert ri.kind == 'reminder_fee'
    assert ri.amount_original == 20.00
    assert ri.amount_open == 20.00


def test_r63_level_1_fee_not_added_when_zero():
    """R-63: No reminder_fee item is added when fee is 0 (level 1)."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0003', joined='2020-01-01')
    open_items = [
        _make_open_item('M0003', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    # Level 1 reminder_fee = 0
    assert len(reminders) == 1
    assert reminders[0].level == 1
    assert reminders[0].fee == 0.00

    # No reminder_fee item should be added (fee is 0)
    reminder_fee_items = [i for i in open_items if i.kind == 'reminder_fee']
    assert len(reminder_fee_items) == 0


def test_r63_reminder_fee_date_is_today():
    """R-63: The reminder_fee item is dated today."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0004', joined='2020-01-01')
    open_items = [
        _make_open_item('M0004', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Set previous level 1 so new level can be 2
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0004',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)

    # Check that the reminder_fee item is dated today
    reminder_fee_items = [i for i in open_items if i.kind == 'reminder_fee']
    assert len(reminder_fee_items) == 1
    assert reminder_fee_items[0].date == '2026-12-15'


def test_r63_reminder_fee_item_in_open_items_for_downstream():
    """R-63: The reminder_fee item is added to the open_items list for downstream processing."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0005', joined='2020-01-01')
    open_items = [
        _make_open_item('M0005', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Set previous level 1 so new level can be 2
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0005',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)

    # The open_items list should contain the reminder_fee item
    assert any(i.kind == 'reminder_fee' for i in open_items)
    # And it should be in the data dict as well (compute_reminders stores reminders)
    assert 'reminders' in data


# ============================================================================
# F-40: reminders.csv output
# ============================================================================

def test_f40_reminders_csv_columns():
    """F-40: reminders.csv has the correct columns."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0006', joined='2020-01-01')
    open_items = [
        _make_open_item('M0006', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    
    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_reminders(output_data)

    csv_path = os.path.join(tmpdir, 'reminders.csv')
    with open(csv_path, 'r') as f:
        reader = csv.reader(f)
        header = next(reader)
        assert header == ['member_id', 'year', 'level', 'open_amount', 'fee'], \
            f"Expected columns ['member_id', 'year', 'level', 'open_amount', 'fee'], got {header}"


def test_f40_reminders_csv_content():
    """F-40: reminders.csv has correct content."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0007', joined='2020-01-01')
    open_items = [
        _make_open_item('M0007', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    
    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_reminders(output_data)

    csv_path = os.path.join(tmpdir, 'reminders.csv')
    with open(csv_path, 'r') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)
        assert len(rows) == 1
        row = rows[0]
        assert row[0] == 'M0007'  # member_id
        assert row[1] == '2026'   # year
        assert row[2] == '1'      # level
        assert row[3] == '120.00' # open_amount (before fee)
        assert row[4] == '0.00'   # fee (level 1 = 0)


def test_f40_open_amount_is_before_fee():
    """F-40: open_amount is the total open amount before the new fee."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0008', joined='2020-01-01')
    open_items = [
        _make_open_item('M0008', 2026, 'fee', '2026-01-01', 120.00),
        _make_open_item('M0008', 2025, 'fee', '2025-01-01', 50.00),
    ]
    # Set previous level 1 so new level can be 2
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0008',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    
    # open_amount should be 170.00 (120.00 + 50.00), not including the 10.00 fee
    assert len(reminders) == 1
    assert reminders[0].open_amount == 170.00
    assert reminders[0].fee == 10.00


def test_f40_reminders_sorted_by_member_id():
    """F-40: reminders.csv is sorted by member_id (R-02)."""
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
    data = _make_base_data(config, members, open_items)

    reminders = compute_reminders(data)

    # Should be sorted by member_id
    member_ids = [r.member_id for r in reminders]
    assert member_ids == sorted(member_ids)


def test_f40_reminders_csv_empty_when_no_reminders():
    """F-40: reminders.csv is empty (just headers) when there are no reminders."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0009', joined='2020-01-01')
    open_items = []  # No open items
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 0
    
    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_reminders(output_data)

    csv_path = os.path.join(tmpdir, 'reminders.csv')
    with open(csv_path, 'r') as f:
        content = f.read()
        lines = content.strip().split('\n')
        assert len(lines) == 1  # Only header
        assert lines[0] == 'member_id,year,level,open_amount,fee'


def test_f40_fee_formatted_with_two_decimals():
    """F-40: fee column is formatted with exactly 2 decimal places."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0010', joined='2020-01-01')
    open_items = [
        _make_open_item('M0010', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Set previous level 1 so new level can be 2
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0010',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    
    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_reminders(output_data)

    csv_path = os.path.join(tmpdir, 'reminders.csv')
    with open(csv_path, 'r') as f:
        reader = csv.reader(f)
        next(reader)  # skip header
        rows = list(reader)
        assert len(rows) == 1
        # fee should be "10.00" not "10"
        assert rows[0][4] == '10.00'
        # open_amount should be "120.00"
        assert rows[0][3] == '120.00'


# ============================================================================
# Integration: R-63 + F-40 together
# ============================================================================

def test_integration_r63_f40_reminder_fee_in_open_items():
    """Integration: R-63 reminder_fee items are correctly added to open_items."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    members = [
        _make_member('M0001', joined='2020-01-01'),
        _make_member('M0002', joined='2020-01-01'),
        _make_member('M0003', joined='2020-01-01'),
    ]
    open_items = [
        _make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.00),
        _make_open_item('M0002', 2026, 'fee', '2026-01-01', 80.00),
        _make_open_item('M0003', 2026, 'fee', '2026-01-01', 60.00),
    ]
    # M0001: prev level 1 -> new level 2, fee 10.00
    # M0002: prev level 2 -> new level 3, fee 20.00
    # M0003: no prev -> new level 1, fee 0.00
    reminders_prev_df = pd.DataFrame([
        {'member_id': 'M0001', 'year': 2026, 'level': 1, 'date': '2026-06-01'},
        {'member_id': 'M0002', 'year': 2026, 'level': 2, 'date': '2026-06-01'},
    ])
    data = _make_base_data(config, members, open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)

    # 3 reminders
    assert len(reminders) == 3
    # Sort by member_id
    member_ids = [r.member_id for r in reminders]
    assert member_ids == ['M0001', 'M0002', 'M0003']
    
    # M0001: level 2, fee 10.00
    m0001 = [r for r in reminders if r.member_id == 'M0001'][0]
    assert m0001.level == 2
    assert m0001.fee == 10.00
    
    # M0002: level 3, fee 20.00
    m0002 = [r for r in reminders if r.member_id == 'M0002'][0]
    assert m0002.level == 3
    assert m0002.fee == 20.00
    
    # M0003: level 1, fee 0.00
    m0003 = [r for r in reminders if r.member_id == 'M0003'][0]
    assert m0003.level == 1
    assert m0003.fee == 0.00

    # Only M0001 and M0002 should have reminder_fee items added (fee > 0)
    reminder_fee_items = [i for i in open_items if i.kind == 'reminder_fee']
    assert len(reminder_fee_items) == 2
    
    # Check M0001's reminder_fee item
    m0001_items = [i for i in reminder_fee_items if i.member_id == 'M0001']
    assert len(m0001_items) == 1
    assert m0001_items[0].amount_original == 10.00
    assert m0001_items[0].amount_open == 10.00
    
    # Check M0002's reminder_fee item
    m0002_items = [i for i in reminder_fee_items if i.member_id == 'M0002']
    assert len(m0002_items) == 1
    assert m0002_items[0].amount_original == 20.00
    assert m0002_items[0].amount_open == 20.00


def test_f40_reminders_csv_multi_member():
    """F-40: reminders.csv with multiple members."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    members = [
        _make_member('M0002', joined='2020-01-01'),
        _make_member('M0001', joined='2020-01-01'),
    ]
    open_items = [
        _make_open_item('M0002', 2026, 'fee', '2026-01-01', 80.00),
        _make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # M0001: prev level 1 -> new level 2, fee 10.00
    # M0002: no prev -> new level 1, fee 0.00
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0001',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, members, open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    
    tmpdir = tempfile.mkdtemp()
    output_data = {
        'config': config,
        'output_dirs': {'output_dir': tmpdir, 'letters_dir': os.path.join(tmpdir, 'letters')},
        'reminders': reminders,
    }
    os.makedirs(os.path.join(tmpdir, 'letters'), exist_ok=True)
    write_reminders(output_data)

    csv_path = os.path.join(tmpdir, 'reminders.csv')
    with open(csv_path, 'r') as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)
        
        # Should be 2 rows, sorted by member_id
        assert len(rows) == 2
        # M0001 first (sorted)
        assert rows[0][0] == 'M0001'
        assert rows[0][2] == '2'  # level 2
        assert rows[0][3] == '120.00'  # open_amount
        assert rows[0][4] == '10.00'  # fee
        # M0002 second
        assert rows[1][0] == 'M0002'
        assert rows[1][2] == '1'  # level 1
        assert rows[1][3] == '80.00'  # open_amount
        assert rows[1][4] == '0.00'  # fee


def main():
    tests = [
        test_r63_level_2_fee_added_to_open_items,
        test_r63_level_3_fee_added_to_open_items,
        test_r63_level_1_fee_not_added_when_zero,
        test_r63_reminder_fee_date_is_today,
        test_r63_reminder_fee_item_in_open_items_for_downstream,
        test_f40_reminders_csv_columns,
        test_f40_reminders_csv_content,
        test_f40_open_amount_is_before_fee,
        test_f40_reminders_sorted_by_member_id,
        test_f40_reminders_csv_empty_when_no_reminders,
        test_f40_fee_formatted_with_two_decimals,
        test_integration_r63_f40_reminder_fee_in_open_items,
        test_f40_reminders_csv_multi_member,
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
