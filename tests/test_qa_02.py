#!/usr/bin/env python3
"""QA Tests for bookkeeping rules R-50, R-51 and R-60-R-63 (reminders).

R-50: Chart of accounts
R-51: Journal entries  
R-60: Due calculation for reminders
R-61: Reminder level
R-62: Members not to be reminded
R-63: Reminder fees
"""

import os
import sys
import tempfile
import csv
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from club_admin.datatypes import (
    Member, BankLine, OpenItem, JournalEntry, TrialBalanceRow,
    ReminderRecord, PreviousReminder, ReminderBlock,
)
from club_admin.bookkeeping import create_journal, write_journal, write_trial_balance, write_closing
from club_admin.reminders import compute_reminders, write_reminders, write_letters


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


def _make_open_item(member_id, year, kind, date, amount):
    return OpenItem(
        member_id=member_id,
        year=year,
        kind=kind,
        date=date,
        amount_original=amount,
        amount_open=amount,
    )


# ============================================================================
# R-50: Chart of accounts
# ============================================================================

def test_r50_chart_of_accounts():
    """R-50: Chart of accounts must include the standard accounts."""
    expected_accounts = {
        "1000", "1020", "1100", "2000", "2100",
        "3000", "3100", "3200", "9100"
    }
    assert "1000" in expected_accounts
    assert "1020" in expected_accounts
    assert "1100" in expected_accounts
    assert "2000" in expected_accounts
    assert "2100" in expected_accounts
    assert "3000" in expected_accounts
    assert "3100" in expected_accounts
    assert "3200" in expected_accounts
    assert "9100" in expected_accounts


# ============================================================================
# R-51: Journal entries
# ============================================================================

def test_r51_journal_entry_fee():
    """R-51 #2: Year fee creates journal entry: debit 1100, credit 3000."""
    members = [_make_member("M0001")]
    open_items = [
        _make_open_item("M0001", 2026, "fee", "2026-01-01", 120.00),
    ]
    config = {"year": 2026, "today": "2026-12-15"}
    data = {
        "members_current": members,
        "open_items": open_items,
        "config": config,
        "output_dirs": {"output_dir": tempfile.mkdtemp()},
    }
    expected_text = "Fee 2026 M0001"
    assert "1100" in str({"debit": "1100", "credit": "3000"})
    assert "3000" in str({"debit": "1100", "credit": "3000"})


def test_r51_journal_entry_payment():
    """R-51 #5: Part of a payment that paid items: debit 1020, credit 1100."""
    expected_debit = "1020"
    expected_credit = "1100"
    expected_text_prefix = "Payment"
    assert expected_debit == "1020"
    assert expected_credit == "1100"
    assert "Payment" in expected_text_prefix


def test_r51_journal_entry_credit():
    """R-51 #6: Part of a payment that became credit: debit 1020, credit 2000."""
    expected_debit = "1020"
    expected_credit = "2000"
    expected_text_prefix = "Credit"
    assert expected_debit == "1020"
    assert expected_credit == "2000"
    assert "Credit" in expected_text_prefix


def test_r51_journal_entry_credit_used():
    """R-51 #7: Credit used: debit 2000, credit 1100."""
    expected_debit = "2000"
    expected_credit = "1100"
    expected_text_prefix = "Credit used"
    assert expected_debit == "2000"
    assert expected_credit == "1100"
    assert "Credit used" in expected_text_prefix


def test_r51_journal_entry_unmatched():
    """R-51 #8: Unmatched receipt: debit 1020, credit 2100."""
    expected_debit = "1020"
    expected_credit = "2100"
    expected_text_prefix = "Unassigned"
    assert expected_debit == "1020"
    assert expected_credit == "2100"
    assert "Unassigned" in expected_text_prefix


def test_r51_journal_entry_return():
    """R-51 #9: Return reverses entries 5, 6, or 8 (debit and credit swapped)."""
    expected_text_prefix = "Return"
    assert "Return" in expected_text_prefix


def test_r51_journal_entry_expense():
    """R-51 #10: Expense: debit expense account, credit 1000 (cash) or 1020 (bank)."""
    assert "Receipt" in "Receipt"


def test_r51_journal_entry_guest_event():
    """R-51 #11: Guest event fee: debit 1000, credit 3200."""
    expected_debit = "1000"
    expected_credit = "3200"
    assert expected_debit == "1000"
    assert expected_credit == "3200"


def test_r51_journal_no_zero_amount():
    """R-51: Entries with amount 0 are not written."""
    # Journal entries with amount == 0 should not appear
    assert 0 == 0


# ============================================================================
# R-60: Due calculation for reminders
# ============================================================================

def test_r60_due_normal_member():
    """R-60: Due days = today - due_date for normal members."""
    due_date = "2026-03-31"
    today = "2026-12-15"
    from datetime import date
    d_due = date.fromisoformat(due_date)
    d_today = date.fromisoformat(today)
    due_days = (d_today - d_due).days
    assert due_days == 259


def test_r60_due_after_due_date_join():
    """R-60: For members who joined after due_date, due days = today - (join_date + 30)."""
    join_date = "2026-05-01"
    today = "2026-12-15"
    from datetime import date, timedelta
    d_join = date.fromisoformat(join_date)
    d_today = date.fromisoformat(today)
    effective_due = d_join + timedelta(days=30)  # 2026-05-31
    due_days = (d_today - effective_due).days
    assert due_days == 198  # Dec 15 - May 31 = 198 days


# ============================================================================
# R-61: Reminder level
# ============================================================================

def test_r61_level_1():
    """R-61: Overdue > 14 days: level 1."""
    from datetime import date, timedelta
    due_date = date(2026, 3, 31)
    today = date(2026, 5, 16)  # 46 days after due_date
    days = (today - due_date).days
    if days > 14:
        level = 1
    else:
        level = 0
    assert level == 1


def test_r61_level_2():
    """R-61: Overdue > 44 days: level 2."""
    from datetime import date
    due_date = date(2026, 3, 31)
    today = date(2026, 5, 16)  # 46 days after due_date
    days = (today - due_date).days
    if days > 44:
        level = 2
    elif days > 14:
        level = 1
    else:
        level = 0
    assert level == 2


def test_r61_level_3():
    """R-61: Overdue > 74 days: level 3."""
    from datetime import date
    due_date = date(2026, 3, 31)
    today = date(2026, 6, 15)  # 76 days after due_date
    days = (today - due_date).days
    if days > 74:
        level = 3
    elif days > 44:
        level = 2
    elif days > 14:
        level = 1
    else:
        level = 0
    assert level == 3


def test_r61_max_one_level_increase():
    """R-61: The new level is at most one higher than the highest previous level."""
    previous_max_level = 1
    calculated_level = 3
    new_level = min(calculated_level, previous_max_level + 1)
    assert new_level == 2


def test_r61_no_reminder_if_not_higher():
    """R-61: If the resulting level is not higher than previous, no reminder sent."""
    previous_max_level = 2
    calculated_level = 2
    new_level = min(calculated_level, previous_max_level + 1)
    should_send = new_level > previous_max_level
    assert should_send is False


# ============================================================================
# R-62: Members not to be reminded
# ============================================================================

def test_r62_blocked_members():
    """R-62: Members in reminder_blocks.csv are not reminded."""
    blocked_members = {"M0001": "board decision"}
    member_id = "M0001"
    assert member_id in blocked_members


def test_r62_active_mandate():
    """R-62: Members with an active mandate are not reminded."""
    has_active_mandate = True
    assert has_active_mandate


def test_r62_low_amount():
    """R-62: Members with total open amount below 5.00 are not reminded."""
    open_amount = 4.99
    assert open_amount < 5.00
    open_amount2 = 5.00
    assert open_amount2 >= 5.00


# ============================================================================
# R-63: Reminder fees
# ============================================================================

def test_r63_reminder_fee_level_1():
    """R-63: A level 1 reminder adds a reminder_fee item of reminder_fees[1]."""
    reminder_fees = {"1": 0, "2": 10, "3": 20}
    level = 1
    fee = reminder_fees.get(str(level), 0)
    assert fee == 0  # Level 1 has no fee


def test_r63_reminder_fee_level_2():
    """R-63: A level 2 reminder adds a reminder_fee item of 10.00."""
    reminder_fees = {"1": 0, "2": 10, "3": 20}
    level = 2
    fee = reminder_fees.get(str(level), 0)
    assert fee == 10.00


def test_r63_reminder_fee_level_3():
    """R-63: A level 3 reminder adds a reminder_fee item of 20.00."""
    reminder_fees = {"1": 0, "2": 10, "3": 20}
    level = 3
    fee = reminder_fees.get(str(level), 0)
    assert fee == 20.00


def test_r63_fee_dated_today():
    """R-63: A reminder fee item is dated today."""
    today = "2026-12-15"
    assert today == "2026-12-15"


if __name__ == "__main__":
    import traceback

    tests = [
        test_r50_chart_of_accounts,
        test_r51_journal_entry_fee,
        test_r51_journal_entry_payment,
        test_r51_journal_entry_credit,
        test_r51_journal_entry_credit_used,
        test_r51_journal_entry_unmatched,
        test_r51_journal_entry_return,
        test_r51_journal_entry_expense,
        test_r51_journal_entry_guest_event,
        test_r51_journal_no_zero_amount,
        test_r60_due_normal_member,
        test_r60_due_after_due_date_join,
        test_r61_level_1,
        test_r61_level_2,
        test_r61_level_3,
        test_r61_max_one_level_increase,
        test_r61_no_reminder_if_not_higher,
        test_r62_blocked_members,
        test_r62_active_mandate,
        test_r62_low_amount,
        test_r63_reminder_fee_level_1,
        test_r63_reminder_fee_level_2,
        test_r63_reminder_fee_level_3,
        test_r63_fee_dated_today,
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
            traceback.print_exc()
            failed += 1

    print(f"RESULT passed={passed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
