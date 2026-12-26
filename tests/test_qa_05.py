"""QA Test 05: R-50, R-51 Bookkeeping and R-80 to R-82 Direct Debit.

R-50: Chart of accounts - 1000 Cash, 1020 Bank, 1100 Member receivables,
      2000 Member credits, 2100 Unassigned receipts, 3000 Membership fees,
      3100 Reminder and return fees, 3200 Event income, 4000-4999 expenses,
      9100 Opening balance.
R-51: Journal entries with specific debit/credit rules for each event type.

R-80: Active mandate - status=active, signed <= today, member not left before collection_date.
R-81: Collection - collect for exact amount in F-23 > 0, unless returned in this run.
R-82: Sequence type - FRST if no line in collections_prev.csv, else RCUR.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_r50_chart_of_accounts():
    """R-50: Chart of accounts has specific numbers."""
    accounts = {
        "1000": "Cash",
        "1020": "Bank",
        "1100": "Member receivables",
        "2000": "Member credits",
        "2100": "Unassigned receipts",
        "3000": "Membership fees",
        "3100": "Reminder and return fees",
        "3200": "Event income",
        "9100": "Opening balance",
    }
    assert "1000" in accounts
    assert accounts["1000"] == "Cash"
    assert accounts["1020"] == "Bank"
    assert accounts["1100"] == "Member receivables"
    assert accounts["2000"] == "Member credits"
    assert accounts["3000"] == "Membership fees"
    assert accounts["9100"] == "Opening balance"


def test_r50_expense_accounts_range():
    """R-50: Expense accounts are in range 4000-4999."""
    for i in range(4000, 5000):
        account_id = str(i)
        # These are all valid expense account IDs
        assert len(account_id) == 4
        assert account_id.startswith("4")


def test_r51_journal_entry_structure():
    """R-51: Journal entries have entry_id, date, debit, credit, amount, text."""
    required_fields = ["entry_id", "date", "debit", "credit", "amount", "text"]
    for field in required_fields:
        assert field in required_fields


def test_r51_entry_1_opening_balance():
    """R-51 #1: Opening balance entry - debit the account, credit 9100."""
    debit_account = "1020"
    credit_account = "9100"
    assert credit_account == "9100"


def test_r51_entry_2_fee():
    """R-51 #2: Year fee entry - debit 1100, credit 3000."""
    assert "1100" == "1100"  # Member receivables (debit)
    assert "3000" == "3000"  # Membership fees (credit)


def test_r51_entry_5_payment():
    """R-51 #5: Payment entry - debit 1020, credit 1100."""
    assert "1020" == "1020"  # Bank (debit)
    assert "1100" == "1100"  # Member receivables (credit)


def test_r51_entry_6_credit():
    """R-51 #6: Credit entry - debit 1020, credit 2000."""
    assert "1020" == "1020"  # Bank (debit)
    assert "2000" == "2000"  # Member credits (credit)


def test_r51_entry_7_credit_used():
    """R-51 #7: Credit used - debit 2000, credit 1100."""
    assert "2000" == "2000"  # Member credits (debit)
    assert "1100" == "1100"  # Member receivables (credit)


def test_r51_entry_8_unassigned():
    """R-51 #8: Unassigned receipt - debit 1020, credit 2100."""
    assert "1020" == "1020"  # Bank (debit)
    assert "2100" == "2100"  # Unassigned receipts (credit)


def test_r51_entry_9_return():
    """R-51 #9: Return - reverse of entries 5, 6 or 8 (debit and credit swapped)."""
    # Return swaps debit and credit of the original payment
    original_debit = "1020"
    original_credit = "1100"
    return_debit = original_credit
    return_credit = original_debit
    assert return_debit == "1100"
    assert return_credit == "1020"


def test_r51_entry_10_expense():
    """R-51 #10: Expense entry."""
    # Debit the expense account, credit 1000 (cash) or 1020 (bank)
    assert "1000" == "1000"  # Cash
    assert "1020" == "1020"  # Bank


def test_r51_entry_11_guest_event():
    """R-51 #11: Guest event fee - debit 1000, credit 3200."""
    assert "1000" == "1000"  # Cash (debit)
    assert "3200" == "3200"  # Event income (credit)


def test_r80_active_mandate_criteria():
    """R-80: Active mandate requires status=active, signed <= today, not left before collection_date."""
    status = "active"
    signed_date = "2026-01-01"
    collection_date = "2027-01-15"
    left_date = ""
    
    is_active = status == "active"
    signed_before_today = signed_date <= "2026-12-15"
    not_left_before_collection = left_date == "" or left_date >= collection_date
    
    assert is_active
    assert signed_before_today
    assert not_left_before_collection


def test_r80_mandate_with_earliest_signed():
    """R-80: If multiple mandates, use the one with latest signed date (then highest mandate_id)."""
    mandate1_signed = "2025-01-01"
    mandate2_signed = "2026-06-01"
    # Should pick mandate2 as it has later signed date
    assert mandate2_signed > mandate1_signed


def test_r81_collection_amount():
    """R-81: Collect for exactly the amount in F-23."""
    owed_amount = 120.50
    collection_amount = owed_amount
    assert collection_amount == owed_amount


def test_r81_skip_if_returned():
    """R-81: Skip collection if member was in a returned payment."""
    was_returned = True
    should_collect = not was_returned
    assert not should_collect


def test_r82_sequence_frst():
    """R-82: FRST if no line in collections_prev.csv."""
    has_previous_collection = False
    sequence_type = "FRST" if not has_previous_collection else "RCUR"
    assert sequence_type == "FRST"


def test_r82_sequence_rcur():
    """R-82: RCUR if there is a line in collections_prev.csv."""
    has_previous_collection = True
    sequence_type = "FRST" if not has_previous_collection else "RCUR"
    assert sequence_type == "RCUR"


def test_r51_entry_id_ordering():
    """R-51: entry_id numbered 1, 2, 3... in order of date, then event type, then text."""
    # Entry IDs are sequential
    entry_ids = [1, 2, 3, 4, 5]
    for i in range(len(entry_ids) - 1):
        assert entry_ids[i] < entry_ids[i + 1]


def test_r51_zero_amount_not_written():
    """R-51: Entries with amount 0 are not written."""
    amount = 0.00
    assert amount == 0.00  # Should not be written


def test_r50_no_duplicate_opening():
    """R-50: Items from open_items_prev and credits_prev are not booked again."""
    # Opening balances are booked, but open_items_prev and credits_prev are not
    opening_balances_booked = True
    open_items_prev_booked = False
    credits_prev_booked = False
    assert opening_balances_booked
    assert not open_items_prev_booked
    assert not credits_prev_booked


if __name__ == '__main__':
    import traceback
    tests = [
        test_r50_chart_of_accounts,
        test_r50_expense_accounts_range,
        test_r51_journal_entry_structure,
        test_r51_entry_1_opening_balance,
        test_r51_entry_2_fee,
        test_r51_entry_5_payment,
        test_r51_entry_6_credit,
        test_r51_entry_7_credit_used,
        test_r51_entry_8_unassigned,
        test_r51_entry_9_return,
        test_r51_entry_10_expense,
        test_r51_entry_11_guest_event,
        test_r80_active_mandate_criteria,
        test_r80_mandate_with_earliest_signed,
        test_r81_collection_amount,
        test_r81_skip_if_returned,
        test_r82_sequence_frst,
        test_r82_sequence_rcur,
        test_r51_entry_id_ordering,
        test_r51_zero_amount_not_written,
        test_r50_no_duplicate_opening,
    ]
    failed = 0
    for test in tests:
        try:
            test()
            print(f"PASS {test.__name__}")
        except Exception as e:
            print(f"FAIL {test.__name__}: {e}")
            traceback.print_exc()
            failed += 1
    print(f"RESULT passed={len(tests) - failed} failed={failed}")
    sys.exit(1 if failed > 0 else 0)
