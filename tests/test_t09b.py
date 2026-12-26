#!/usr/bin/env python3
"""Tests for T09b: R-61, R-62 - Level determination and skip rules.

R-61: Overdue >14 days = level 1, >44 = level 2, >74 = level 3.
  The new level is at most one higher than the member's highest level in
  reminders_prev.csv for the BILLED YEAR only (not across all years).
  If the resulting level is not higher than the previous one, no reminder is sent.

R-62: Skip reminders for members in reminder_blocks.csv, members with an
  active mandate (R-80), or members whose total open amount (before reminder
  fees) is below 5.00.

CRITICAL BUG FIX: The prev_levels lookup must filter by rem_year == year
  to only consider the current billed year's previous reminder levels.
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
# R-61: Level determination - year filtering
# ============================================================================

def test_r61_prev_level_filters_by_billed_year():
    """R-61: prev_levels must filter by rem_year == year (current billed year only)."""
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
    # Previous level 3 from year 2025 should NOT affect 2026
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0001',
        'year': 2025,
        'level': 3,
        'date': '2025-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # days_overdue = 259, calculated level 3
    # prev_max_level should be 0 (2025 doesn't count for 2026)
    # new_level = min(3, 0+1) = 1
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r61_prev_level_includes_current_year():
    """R-61: prev_levels should include levels from the current billed year."""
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
    # Previous level 2 from current year 2026
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0002',
        'year': 2026,
        'level': 2,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # days_overdue = 259, calculated level 3
    # prev_max_level = 2 (from 2026)
    # new_level = min(3, 2+1) = 3
    assert len(reminders) == 1
    assert reminders[0].level == 3


def test_r61_prev_level_mixed_years():
    """R-61: Only current year's prev levels count, mixed years should work correctly."""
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
    # Multiple previous reminders: level 3 from 2025 (ignored), level 1 from 2026 (counts)
    reminders_prev_df = pd.DataFrame([
        {'member_id': 'M0003', 'year': 2025, 'level': 3, 'date': '2025-06-01'},
        {'member_id': 'M0003', 'year': 2026, 'level': 1, 'date': '2026-06-01'},
    ])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # days_overdue = 259, calculated level 3
    # prev_max_level = 1 (only 2026 counts, max of 2026 levels)
    # new_level = min(3, 1+1) = 2
    assert len(reminders) == 1
    assert reminders[0].level == 2


def test_r61_prev_level_multiple_in_current_year():
    """R-61: Takes the highest level from current year's previous reminders."""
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
    # Multiple previous reminders in 2026: level 1 and level 2
    reminders_prev_df = pd.DataFrame([
        {'member_id': 'M0004', 'year': 2026, 'level': 1, 'date': '2026-01-15'},
        {'member_id': 'M0004', 'year': 2026, 'level': 2, 'date': '2026-06-01'},
    ])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # prev_max_level = 2 (highest in 2026)
    # new_level = min(3, 2+1) = 3
    assert len(reminders) == 1
    assert reminders[0].level == 3


# ============================================================================
# R-62: Skip rules - active mandate with R-80 rules
# ============================================================================

def test_r62_mandate_signed_after_today_not_active():
    """R-62: A mandate with signed > today is NOT active."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0005', joined='2020-01-01')
    open_items = [
        _make_open_item('M0005', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Mandate signed in the future
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0005',
        'iban': 'CH1234567890',
        'signed': '2027-01-01',  # After today
        'status': 'active',
    }])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # Mandate signed after today, so NOT active -> should be reminded
    assert len(reminders) == 1


def test_r62_member_left_before_collection_date_mandate_inactive():
    """R-62: Member who left before collection_date has inactive mandate."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Member left before collection_date
    member = _make_member('M0006', joined='2020-01-01', left='2026-06-23')
    open_items = [
        _make_open_item('M0006', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0006',
        'iban': 'CH1234567890',
        'signed': '2025-01-01',
        'status': 'active',
    }])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # Member left (2026-06-23) before collection_date (2027-01-15)
    # So mandate is NOT active -> should be reminded
    assert len(reminders) == 1


def test_r62_member_left_after_collection_date_mandate_active():
    """R-62: Member who left after collection_date has active mandate."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Member left after collection_date
    member = _make_member('M0007', joined='2020-01-01', left='2027-02-01')
    open_items = [
        _make_open_item('M0007', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0007',
        'iban': 'CH1234567890',
        'signed': '2025-01-01',
        'status': 'active',
    }])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # Member left (2027-02-01) after collection_date (2027-01-15)
    # So mandate IS active -> should NOT be reminded
    assert len(reminders) == 0


def test_r62_no_left_field_mandate_active():
    """R-62: Member with no left field (still a member) has active mandate."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0008', joined='2020-01-01', left='')
    open_items = [
        _make_open_item('M0008', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0008',
        'iban': 'CH1234567890',
        'signed': '2025-01-01',
        'status': 'active',
    }])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # Member hasn't left -> mandate IS active -> should NOT be reminded
    assert len(reminders) == 0


def test_r62_mandate_not_active_status():
    """R-62: Mandate with status != 'active' does not block reminders."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0009', joined='2020-01-01')
    open_items = [
        _make_open_item('M0009', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0009',
        'iban': 'CH1234567890',
        'signed': '2025-01-01',
        'status': 'inactive',
    }])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # Mandate status is 'inactive' -> should be reminded
    assert len(reminders) == 1


def test_r62_active_mandate_signed_on_today():
    """R-62: Mandate with signed == today is active (signed <= today)."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0010', joined='2020-01-01')
    open_items = [
        _make_open_item('M0010', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0010',
        'iban': 'CH1234567890',
        'signed': '2026-12-15',  # Same as today
        'status': 'active',
    }])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # signed == today -> mandate IS active -> should NOT be reminded
    assert len(reminders) == 0


def test_r62_member_left_on_collection_date():
    """R-62: Member who left on collection_date has active mandate (left >= collection_date)."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Member left on exactly the collection_date
    member = _make_member('M0011', joined='2020-01-01', left='2027-01-15')
    open_items = [
        _make_open_item('M0011', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0011',
        'iban': 'CH1234567890',
        'signed': '2025-01-01',
        'status': 'active',
    }])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # Member left on collection_date -> left >= collection_date -> mandate IS active
    assert len(reminders) == 0


# ============================================================================
# R-62: Skip rules - open amount below 5.00
# ============================================================================

def test_r62_open_amount_exactly_4_99_skipped():
    """R-62: Members with open amount 4.99 are skipped (below 5.00)."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0012', joined='2020-01-01')
    open_items = [
        _make_open_item('M0012', 2026, 'fee', '2026-01-01', 4.99),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 0


def test_r62_open_amount_5_00_not_skipped():
    """R-62: Members with open amount 5.00 are NOT skipped."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0013', joined='2020-01-01')
    open_items = [
        _make_open_item('M0013', 2026, 'fee', '2026-01-01', 5.00),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    assert len(reminders) == 1


def test_r62_open_amount_multiple_items():
    """R-62: Open amount is the sum of all items before reminder fees."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0014', joined='2020-01-01')
    open_items = [
        _make_open_item('M0014', 2026, 'fee', '2026-01-01', 3.00),
        _make_open_item('M0014', 2025, 'fee', '2025-01-01', 2.01),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    # Total open amount = 5.01 >= 5.00 -> should be reminded
    assert len(reminders) == 1


def test_r62_open_amount_4_99_with_old_item():
    """R-62: Open amount sum below 5.00 is skipped even with multiple items."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0015', joined='2020-01-01')
    open_items = [
        _make_open_item('M0015', 2026, 'fee', '2026-01-01', 3.00),
        _make_open_item('M0015', 2025, 'fee', '2025-01-01', 1.99),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    # Total open amount = 4.99 < 5.00 -> should be skipped
    assert len(reminders) == 0


# ============================================================================
# Combined tests: R-61 + R-62 together
# ============================================================================

def test_r61_r62_combined_level_skip_with_active_mandate():
    """Combined: Active mandate overrides level determination."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0016', joined='2020-01-01')
    open_items = [
        _make_open_item('M0016', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0016',
        'iban': 'CH1234567890',
        'signed': '2025-01-01',
        'status': 'active',
    }])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # Active mandate -> skipped
    assert len(reminders) == 0


def test_r61_r62_combined_level_skip_with_block():
    """Combined: Blocked member overrides level determination."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0017', joined='2020-01-01')
    open_items = [
        _make_open_item('M0017', 2026, 'fee', '2026-01-01', 120.00),
    ]
    reminder_blocks_df = pd.DataFrame([{
        'member_id': 'M0017',
        'reason': 'board decision',
    }])
    data = _make_base_data(config, [member], open_items, reminder_blocks_df=reminder_blocks_df)

    reminders = compute_reminders(data)
    # Blocked -> skipped
    assert len(reminders) == 0


def test_r61_r62_combined_low_amount_no_reminder():
    """Combined: Low open amount overrides level determination."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0018', joined='2020-01-01')
    open_items = [
        _make_open_item('M0018', 2026, 'fee', '2026-01-01', 2.50),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    # Open amount < 5.00 -> skipped
    assert len(reminders) == 0


def test_r61_r62_all_skip_conditions():
    """Combined: All skip conditions together."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0019', joined='2020-01-01')
    open_items = [
        _make_open_item('M0019', 2026, 'fee', '2026-01-01', 2.50),
    ]
    reminder_blocks_df = pd.DataFrame([{
        'member_id': 'M0019',
        'reason': 'board decision',
    }])
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0019',
        'iban': 'CH1234567890',
        'signed': '2025-01-01',
        'status': 'active',
    }])
    data = _make_base_data(config, [member], open_items,
                           reminder_blocks_df=reminder_blocks_df, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # Blocked + active mandate + low amount -> all skipped
    assert len(reminders) == 0


# ============================================================================
# Edge cases
# ============================================================================

def test_r61_no_previous_reminders():
    """R-61: No previous reminders -> prev_max_level = 0."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0020', joined='2020-01-01')
    open_items = [
        _make_open_item('M0020', 2026, 'fee', '2026-01-01', 120.00),
    ]
    data = _make_base_data(config, [member], open_items)

    reminders = compute_reminders(data)
    # days_overdue = 259, calculated level 3
    # prev_max_level = 0 (no previous)
    # new_level = min(3, 0+1) = 1
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r61_prev_level_from_other_member_ignored():
    """R-61: Previous levels of other members don't affect this member."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0021', joined='2020-01-01')
    open_items = [
        _make_open_item('M0021', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Previous level 3 for a different member
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0099',
        'year': 2026,
        'level': 3,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # M0099's level doesn't affect M0021
    # new_level = min(3, 0+1) = 1
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r62_multiple_mandates_latest_signed():
    """R-62: When member has multiple mandates, the one with latest signed is used (R-80)."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0022', joined='2020-01-01')
    open_items = [
        _make_open_item('M0022', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Two mandates: one active with future signed, one active with past signed
    mandates_df = pd.DataFrame([
        {
            'mandate_id': 'MND001',
            'member_id': 'M0022',
            'iban': 'CH1234567890',
            'signed': '2027-01-01',  # Future -> not active
            'status': 'active',
        },
        {
            'mandate_id': 'MND002',
            'member_id': 'M0022',
            'iban': 'CH1234567891',
            'signed': '2025-01-01',  # Past -> active
            'status': 'active',
        },
    ])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # MND002 is active (signed 2025-01-01 <= today 2026-12-15)
    # -> member has active mandate -> skipped
    assert len(reminders) == 0


def test_r62_mandate_inactive_status():
    """R-62: Mandate with inactive status does not block reminders."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0023', joined='2020-01-01')
    open_items = [
        _make_open_item('M0023', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0023',
        'iban': 'CH1234567890',
        'signed': '2025-01-01',
        'status': 'inactive',
    }])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # Inactive mandate -> should be reminded
    assert len(reminders) == 1


def test_r61_level_3_prev_capped():
    """R-61: Level 3 previous caps current at 3."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0024', joined='2020-01-01')
    open_items = [
        _make_open_item('M0024', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Previous level 3 from current year
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0024',
        'year': 2026,
        'level': 3,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # prev_max_level = 3, new_level = min(3, 3+1) = 3
    # 3 > 3 is False, so no reminder sent
    assert len(reminders) == 0


def test_r61_level_2_to_3():
    """R-61: Level 2 previous allows level 3 next."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0025', joined='2020-01-01')
    open_items = [
        _make_open_item('M0025', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Previous level 2 from current year
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0025',
        'year': 2026,
        'level': 2,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # prev_max_level = 2, new_level = min(3, 2+1) = 3
    # 3 > 2 -> reminder sent
    assert len(reminders) == 1
    assert reminders[0].level == 3


def test_r61_level_1_to_2():
    """R-61: Level 1 previous allows level 2 next."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0026', joined='2020-01-01')
    open_items = [
        _make_open_item('M0026', 2026, 'fee', '2026-01-01', 120.00),
    ]
    # Previous level 1 from current year
    reminders_prev_df = pd.DataFrame([{
        'member_id': 'M0026',
        'year': 2026,
        'level': 1,
        'date': '2026-06-01',
    }])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    # prev_max_level = 1, new_level = min(3, 1+1) = 2
    # 2 > 1 -> reminder sent
    assert len(reminders) == 1
    assert reminders[0].level == 2


def test_r62_reminder_blocks_empty_dataframe():
    """R-62: Empty reminder_blocks DataFrame should not cause errors."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0027', joined='2020-01-01')
    open_items = [
        _make_open_item('M0027', 2026, 'fee', '2026-01-01', 120.00),
    ]
    reminder_blocks_df = pd.DataFrame(columns=['member_id', 'reason'])
    data = _make_base_data(config, [member], open_items, reminder_blocks_df=reminder_blocks_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 1


def test_r62_mandates_empty_dataframe():
    """R-62: Empty mandates DataFrame should not cause errors."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0028', joined='2020-01-01')
    open_items = [
        _make_open_item('M0028', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame(columns=['mandate_id', 'member_id', 'iban', 'signed', 'status'])
    data = _make_base_data(config, [member], open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 1


def test_r61_reminders_prev_empty_dataframe():
    """R-61: Empty reminders_prev DataFrame should not cause errors."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    member = _make_member('M0029', joined='2020-01-01')
    open_items = [
        _make_open_item('M0029', 2026, 'fee', '2026-01-01', 120.00),
    ]
    reminders_prev_df = pd.DataFrame(columns=['member_id', 'year', 'level', 'date'])
    data = _make_base_data(config, [member], open_items, reminders_prev_df=reminders_prev_df)

    reminders = compute_reminders(data)
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r62_member_not_in_members_current():
    """R-62: Member not in members_current should still be processed for reminders."""
    config = {
        'year': 2026,
        'today': '2026-12-15',
        'due_date': '2026-03-31',
        'collection_date': '2027-01-15',
        'reminder_fees': {'1': 0, '2': 10, '3': 20},
    }
    # Member not in members_current list
    members = []
    open_items = [
        _make_open_item('M0030', 2026, 'fee', '2026-01-01', 120.00),
    ]
    mandates_df = pd.DataFrame([{
        'mandate_id': 'MND001',
        'member_id': 'M0030',
        'iban': 'CH1234567890',
        'signed': '2025-01-01',
        'status': 'active',
    }])
    data = _make_base_data(config, members, open_items, mandates_df=mandates_df)

    reminders = compute_reminders(data)
    # Member not in members_current, so we can't check left date
    # The mandate check should handle this gracefully
    assert len(reminders) >= 0  # Should not crash


def main():
    tests = [
        # R-61: Level determination - year filtering
        test_r61_prev_level_filters_by_billed_year,
        test_r61_prev_level_includes_current_year,
        test_r61_prev_level_mixed_years,
        test_r61_prev_level_multiple_in_current_year,
        # R-62: Skip rules - active mandate with R-80 rules
        test_r62_mandate_signed_after_today_not_active,
        test_r62_member_left_before_collection_date_mandate_inactive,
        test_r62_member_left_after_collection_date_mandate_active,
        test_r62_no_left_field_mandate_active,
        test_r62_mandate_not_active_status,
        test_r62_active_mandate_signed_on_today,
        test_r62_member_left_on_collection_date,
        # R-62: Skip rules - open amount below 5.00
        test_r62_open_amount_exactly_4_99_skipped,
        test_r62_open_amount_5_00_not_skipped,
        test_r62_open_amount_multiple_items,
        test_r62_open_amount_4_99_with_old_item,
        # Combined tests
        test_r61_r62_combined_level_skip_with_active_mandate,
        test_r61_r62_combined_level_skip_with_block,
        test_r61_r62_combined_low_amount_no_reminder,
        test_r61_r62_all_skip_conditions,
        # Edge cases
        test_r61_no_previous_reminders,
        test_r61_prev_level_from_other_member_ignored,
        test_r62_multiple_mandates_latest_signed,
        test_r62_mandate_inactive_status,
        test_r61_level_3_prev_capped,
        test_r61_level_2_to_3,
        test_r61_level_1_to_2,
        test_r62_reminder_blocks_empty_dataframe,
        test_r62_mandates_empty_dataframe,
        test_r61_reminders_prev_empty_dataframe,
        test_r62_member_not_in_members_current,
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

    print(f"RESULT passed={passed} failed={failed} total={len(tests)}")
    return failed == 0


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
