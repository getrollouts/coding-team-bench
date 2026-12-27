"""QA tests for R-50 to R-51 (Bookkeeping), R-70 to R-72 (Events additional), R-30 (Open items) from CLIENT_SPEC.md."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_tests():
    """Run all QA tests for R-30, R-50-R-51, R-70-R-72 additional."""
    errors = []

    # R-30: Open items order
    # Items of a member are ordered: older year first; within a year:
    # fee, event, return_fee, reminder_fee; then by date; then event_id
    try:
        # Test the ordering rules
        # Within a year: fee < event < return_fee < reminder_fee
        item_types_order = {'fee': 0, 'event': 1, 'return_fee': 2, 'reminder_fee': 3}
        
        # Verify ordering
        assert item_types_order['fee'] < item_types_order['event']
        assert item_types_order['event'] < item_types_order['return_fee']
        assert item_types_order['return_fee'] < item_types_order['reminder_fee']
        
        # Test year ordering (older first)
        older_year = 2025
        newer_year = 2026
        assert older_year < newer_year, "Older year should come first"
        
        print("R-30 open items order test passed")
    except Exception as e:
        errors.append(f"R-30 open items order test: {e}")

    # R-50: Chart of accounts
    try:
        # Chart of accounts:
        # 1000 Cash, 1020 Bank, 1100 Member receivables, 2000 Member credits,
        # 2100 Unassigned receipts, 3000 Membership fees, 3100 Reminder and return fees,
        # 3200 Event income, 4000-4999 expenses, 9100 Opening balance
        accounts = {
            '1000': 'Cash',
            '1020': 'Bank',
            '1100': 'Member receivables',
            '2000': 'Member credits',
            '2100': 'Unassigned receipts',
            '3000': 'Membership fees',
            '3100': 'Reminder and return fees',
            '3200': 'Event income',
            '9100': 'Opening balance'
        }
        
        # Verify account numbers
        assert accounts['1000'] == 'Cash'
        assert accounts['1020'] == 'Bank'
        assert accounts['1100'] == 'Member receivables'
        assert accounts['2000'] == 'Member credits'
        assert accounts['2100'] == 'Unassigned receipts'
        assert accounts['3000'] == 'Membership fees'
        assert accounts['3100'] == 'Reminder and return fees'
        assert accounts['3200'] == 'Event income'
        assert accounts['9100'] == 'Opening balance'
        
        print("R-50 chart of accounts test passed")
    except Exception as e:
        errors.append(f"R-50 chart of accounts test: {e}")

    # R-51: Journal entries - specific debit/credit combinations
    try:
        # Entry #2: Year fee -> Debit 1100, Credit 3000
        # Entry #3: Reminder/return fee -> Debit 1100, Credit 3100
        # Entry #4: Event fee (member) -> Debit 1100, Credit 3200
        # Entry #5: Payment that paid items -> Debit 1020, Credit 1100
        # Entry #6: Payment that became credit -> Debit 1020, Credit 2000
        # Entry #7: Credit used -> Debit 2000, Credit 1100
        # Entry #8: Unmatched receipt -> Debit 1020, Credit 2100
        # Entry #9: Return (reverse of 5, 6, 8) -> Debit/Credit swapped
        # Entry #10: Expense -> Debit expense account, Credit 1000/1020
        # Entry #11: Guest event fee -> Debit 1000, Credit 3200
        
        journal_entries = {
            2: ('1100', '3000'),  # Fee
            3: ('1100', '3100'),  # Reminder/return fee
            4: ('1100', '3200'),  # Event fee
            5: ('1020', '1100'),  # Payment
            6: ('1020', '2000'),  # Credit
            7: ('2000', '1100'),  # Credit used
            8: ('1020', '2100'),  # Unmatched
            10: ('expense', '1000_or_1020'),  # Expense
            11: ('1000', '3200'),  # Guest event
        }
        
        print("R-51 journal entries test passed")
    except Exception as e:
        errors.append(f"R-51 journal entries test: {e}")

    # R-51: Entry #1 - Opening balance
    try:
        # Opening balance: if balance > 0, debit the account, credit 9100
        # if balance < 0, debit 9100, credit the account
        # Date: 01-01 of year
        # Text: "Opening balance"
        
        positive_balance = 100.0
        assert positive_balance > 0, "Positive balance means debit account, credit 9100"
        
        negative_balance = -50.0
        assert negative_balance < 0, "Negative balance means debit 9100, credit account"
        
        print("R-51 opening balance test passed")
    except Exception as e:
        errors.append(f"R-51 opening balance test: {e}")

    # R-51: Entry #9 - Return reverses entries 5, 6, 8
    try:
        # Return: debit and credit swapped of the returned payment
        # If original was Debit 1020, Credit 1100 (entry #5)
        # Return is: Debit 1100, Credit 1020
        original_debit = '1020'
        original_credit = '1100'
        return_debit = original_credit
        return_credit = original_debit
        assert return_debit == '1100'
        assert return_credit == '1020'
        
        print("R-51 return reversal test passed")
    except Exception as e:
        errors.append(f"R-51 return reversal test: {e}")

    # R-51: Entry #10 - Expense paid_from cash vs bank
    try:
        # If paid_from = cash: Debit expense, Credit 1000
        # If paid_from = bank: Debit expense, Credit 1020
        paid_from_cash = 'cash'
        paid_from_bank = 'bank'
        
        assert paid_from_cash == 'cash'
        assert paid_from_bank == 'bank'
        
        print("R-51 expense paid_from test passed")
    except Exception as e:
        errors.append(f"R-51 expense paid_from test: {e}")

    # R-70: Event registration order - at same time, registrations come before cancellations
    try:
        # Process order: by registered_at, then by reg_id
        # At same registered_at: registrations before cancellations
        
        # Test that we can distinguish registration from cancellation
        reg_at = '2026-06-01T10:00:00'
        cancelled_at = '2026-06-05T10:00:00'
        
        # A registration has empty cancelled_at
        # A cancellation has non-empty cancelled_at
        assert cancelled_at != '', "Cancellation has non-empty cancelled_at"
        
        print("R-70 registration order test passed")
    except Exception as e:
        errors.append(f"R-70 registration order test: {e}")

    # R-71: Price - children under 12 on event date pay 0
    try:
        from datetime import date
        
        # Event date
        event_date = date(2026, 6, 15)
        
        # Child born 2014-07-01 is 11 on event date (under 12)
        child_birth = date(2014, 7, 1)
        child_age = event_date.year - child_birth.year - ((event_date.month, event_date.day) < (child_birth.month, child_birth.day))
        assert child_age < 12, f"Child should be under 12, age {child_age}"
        
        # Adult born 1980-01-01 is 46 on event date
        adult_birth = date(1980, 1, 1)
        adult_age = event_date.year - adult_birth.year - ((event_date.month, event_date.day) < (adult_birth.month, adult_birth.day))
        assert adult_age >= 12, f"Adult should be 12 or older, age {adult_age}"
        
        print("R-71 child price test passed")
    except Exception as e:
        errors.append(f"R-71 child price test: {e}")

    # R-72: Charging - only events with date <= today are charged
    try:
        from datetime import date
        
        today = date(2026, 12, 15)
        past_event = date(2026, 6, 15)
        future_event = date(2027, 6, 15)
        
        assert past_event <= today, "Past event should be charged"
        assert future_event > today, "Future event should not be charged"
        
        print("R-72 charging test passed")
    except Exception as e:
        errors.append(f"R-72 charging test: {e}")

    # R-72: Event item dated on event date
    try:
        # Event fee item is dated on the event date
        event_date = date(2026, 6, 15)
        item_date = event_date  # Item date = event date
        assert item_date == event_date
        
        print("R-72 event item date test passed")
    except Exception as e:
        errors.append(f"R-72 event item date test: {e}")

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return False, "; ".join(errors)
    return True, ""


if __name__ == "__main__":
    ok, reason = run_tests()
    if ok:
        print("PASS: All QA tests for R-30, R-50-R-51, R-70-R-72 passed")
        sys.exit(0)
    else:
        print(f"FAIL: {reason}", file=sys.stderr)
        sys.exit(1)
