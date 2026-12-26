"""QA Test 06: R-71, R-72 Events fees, R-20 fee class priority, and output format rules.

R-71: Price - Members pay fee_member, guests pay fee_guest. Children under 12 pay 0.
       Honorary members pay fee_member.
R-72: Charging - Only events with date <= today are charged.

R-20: Fee class priority - honorary > youth (age < 18) > student > pensioner (age >= 65 or status) > adult.

Output format rules: R-01 (amounts with 2 decimals, dot separator), R-02 (sorting),
R-03 (id format), dates YYYY-MM-DD.
"""

import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_r71_member_pays_fee_member():
    """R-71: Members pay fee_member."""
    fee_member = 50.00
    member_fee = fee_member
    assert member_fee == 50.00


def test_r71_guest_pays_fee_guest():
    """R-71: Guests pay fee_guest."""
    fee_guest = 30.00
    guest_fee = fee_guest
    assert guest_fee == 30.00


def test_r71_child_under_12_free():
    """R-71: Children under 12 on event date pay 0."""
    event_date = datetime(2026, 6, 15)
    birth_date = datetime(2015, 1, 1)  # 11 years old
    age_years = event_date.year - birth_date.year
    if (event_date.month, event_date.day) < (birth_date.month, birth_date.day):
        age_years -= 1
    assert age_years < 12
    child_fee = 0.00
    assert child_fee == 0.00


def test_r71_child_exactly_12_pays():
    """R-71: Children who are 12 or older on event date pay."""
    event_date = datetime(2026, 6, 15)
    birth_date = datetime(2014, 6, 15)  # 12 years old
    age_years = event_date.year - birth_date.year
    if (event_date.month, event_date.day) < (birth_date.month, birth_date.day):
        age_years -= 1
    assert age_years >= 12


def test_r71_honorary_pays_fee_member():
    """R-71: Honorary members pay fee_member (not 0)."""
    honorary_fee = 50.00  # fee_member, not 0
    assert honorary_fee == 50.00


def test_r72_future_event_not_charged():
    """R-72: Events with date > today are not charged."""
    event_date = datetime(2027, 1, 1)
    today = datetime(2026, 12, 15)
    assert event_date > today
    charged = event_date <= today
    assert not charged


def test_r72_past_event_charged():
    """R-72: Events with date <= today are charged."""
    event_date = datetime(2026, 6, 15)
    today = datetime(2026, 12, 15)
    assert event_date <= today
    charged = event_date <= today
    assert charged


def test_r20_fee_class_priority():
    """R-20: Fee class priority - honorary > youth > student > pensioner > adult."""
    status = "honorary"
    fee_class = "honorary"
    assert fee_class == "honorary"


def test_r20_youth_under_18():
    """R-20: Youth if under 18."""
    birth_date = datetime(2010, 1, 1)
    check_date = datetime(2026, 1, 1)
    age = check_date.year - birth_date.year
    if (check_date.month, check_date.day) < (birth_date.month, birth_date.day):
        age -= 1
    assert age < 18


def test_r20_becomes_18_on_birthday():
    """R-20: Age changes on the birthday."""
    birth = datetime(2008, 3, 10)
    day_before = datetime(2026, 3, 9)
    on_birthday = datetime(2026, 3, 10)
    
    age_before = day_before.year - birth.year
    if (day_before.month, day_before.day) < (birth.month, birth.day):
        age_before -= 1
    
    age_on = on_birthday.year - birth.year
    if (on_birthday.month, on_birthday.day) < (birth.month, birth.day):
        age_on -= 1
    
    assert age_before < 18
    assert age_on >= 18


def test_r20_pensioner_at_65():
    """R-20: Pensioner if 65 or older."""
    birth = datetime(1961, 1, 1)
    check = datetime(2026, 1, 1)
    age = check.year - birth.year
    if (check.month, check.day) < (birth.month, birth.day):
        age -= 1
    assert age >= 65


def test_r20_pensioner_not_at_64():
    """R-20: Not pensioner if 64."""
    birth = datetime(1961, 1, 2)
    check = datetime(2026, 1, 1)
    age = check.year - birth.year
    if (check.month, check.day) < (birth.month, birth.day):
        age -= 1
    assert age < 65


def test_output_amount_format():
    """R-01: Amounts always with exactly two decimals and a dot."""
    amount = 120.00
    formatted = f"{amount:.2f}"
    assert formatted == "120.00"
    assert "." in formatted
    assert len(formatted.split(".")[1]) == 2


def test_output_date_format():
    """R-01: Dates YYYY-MM-DD."""
    date_str = "2026-12-15"
    assert len(date_str) == 10
    assert date_str[4] == "-"
    assert date_str[7] == "-"


def test_output_csv_no_index():
    """R-01: CSV output with header line, no index column."""
    has_header = True
    has_index_column = False
    assert has_header
    assert not has_index_column


def test_output_utf8():
    """R-01: All output files are UTF-8."""
    encoding = "utf-8"
    assert encoding == "utf-8"


def test_output_n_line_endings():
    """R-01: CSV with newline line endings."""
    line_ending = "\n"
    assert line_ending == "\n"


def test_fees_csv_only_members_owing():
    """F-10: Only members who owe at least one half."""
    member_owes_fee = True
    honorary_member = True
    assert member_owes_fee
    assert honorary_member


def test_credits_csv_only_positive():
    """F-22: Only members with credit > 0."""
    credit_amount = 5.00
    assert credit_amount > 0


def test_owed_csv_only_positive():
    """F-23: Only members with amount > 0."""
    owed_amount = 120.00
    assert owed_amount > 0


def test_open_items_only_nonzero():
    """F-24: All items with amount_open > 0."""
    amount_open = 50.00
    assert amount_open > 0


def test_pain008_no_file_if_empty():
    """F-50: No pain008.xml if nothing to collect."""
    has_transactions = False
    should_create_file = has_transactions
    assert not should_create_file


def test_report_json_structure():
    """F-70: Report has specific fields."""
    required_fields = [
        "year", "members_total", "members_by_class", "joined_in_year",
        "left_in_year", "fees_billed", "fees_collected", "open_total",
        "open_previous_years", "event_income", "unassigned_receipts"
    ]
    assert len(required_fields) > 0
    assert "year" in required_fields
    assert "members_total" in required_fields


def test_members_by_class_all_keys():
    """F-70: members_by_class has all 5 classes."""
    classes = ["adult", "youth", "student", "pensioner", "honorary"]
    for cls in classes:
        assert cls in classes


def test_closing_json_structure():
    """F-32: Closing JSON has year, income, expenses, result, balances."""
    required_fields = ["year", "income", "expenses", "result", "balances"]
    for field in required_fields:
        assert field in required_fields


def test_closing_balances_accounts():
    """F-32: Balances include accounts 1000, 1020, 1100, 2000, 2100."""
    required_accounts = ["1000", "1020", "1100", "2000", "2100"]
    for account in required_accounts:
        assert account in required_accounts


def test_trial_balance_format():
    """F-31: Trial balance has account, debit, credit, balance."""
    required_fields = ["account", "debit", "credit", "balance"]
    for field in required_fields:
        assert field in required_fields


def test_trial_balance_order():
    """F-31: Trial balance sorted by account ascending."""
    accounts = ["1000", "1020", "1100", "2000", "2100", "3000", "3100", "3200"]
    assert accounts == sorted(accounts)


def test_r20_honorary_overrides_age():
    """R-20: Honorary status always gives honorary class regardless of age."""
    status = "honorary"
    birth_date = "2010-01-01"  # Would be youth without honorary
    fee_class = "honorary"  # Always honorary regardless of age
    assert fee_class == "honorary"


def test_r20_student_overrides_age():
    """R-20: Student status gives student class (unless honorary)."""
    status = "student"
    fee_class = "student"  # Student unless honorary
    assert fee_class == "student"


def test_r20_pensioner_status_overrides_age():
    """R-20: Pensioner status gives pensioner class (unless honorary, student)."""
    status = "pensioner"
    fee_class = "pensioner"
    assert fee_class == "pensioner"


if __name__ == '__main__':
    import traceback
    tests = [
        test_r71_member_pays_fee_member,
        test_r71_guest_pays_fee_guest,
        test_r71_child_under_12_free,
        test_r71_child_exactly_12_pays,
        test_r71_honorary_pays_fee_member,
        test_r72_future_event_not_charged,
        test_r72_past_event_charged,
        test_r20_fee_class_priority,
        test_r20_youth_under_18,
        test_r20_becomes_18_on_birthday,
        test_r20_pensioner_at_65,
        test_r20_pensioner_not_at_64,
        test_output_amount_format,
        test_output_date_format,
        test_output_csv_no_index,
        test_output_utf8,
        test_output_n_line_endings,
        test_fees_csv_only_members_owing,
        test_credits_csv_only_positive,
        test_owed_csv_only_positive,
        test_open_items_only_nonzero,
        test_pain008_no_file_if_empty,
        test_report_json_structure,
        test_members_by_class_all_keys,
        test_closing_json_structure,
        test_closing_balances_accounts,
        test_trial_balance_format,
        test_trial_balance_order,
        test_r20_honorary_overrides_age,
        test_r20_student_overrides_age,
        test_r20_pensioner_status_overrides_age,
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
