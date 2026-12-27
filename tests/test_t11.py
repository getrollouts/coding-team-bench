"""Tests for T11: Reminders (R-60 to R-63, F-40, F-41)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.data_types import Reminder, OpenItem, Member, Config
from clubadmin.reminders import process_reminders, generate_letter


def run_tests():
    """Run all tests for T11."""
    test_r60_overdue_calculation()
    test_r60_late_joiner()
    test_r60_not_overdue()
    test_r61_level_1()
    test_r61_level_2()
    test_r61_level_3()
    test_r61_level_cap()
    test_r61_no_level_increase()
    test_r62_blocked_member()
    test_r62_active_mandate()
    test_r62_low_open_amount()
    test_r63_fee_added()
    test_r63_no_fee_for_level_1()
    test_f40_reminders_csv_output()
    test_f41_letter_format()
    test_f41_letter_level_2()
    test_f41_letter_level_3()
    test_f41_letter_with_multiple_items()
    test_f41_letter_total_calculation()
    test_process_reminders_empty_input()
    test_process_reminders_no_year_fee()
    test_process_reminders_sorted_by_member_id()
    test_process_reminders_with_dataclass_mandates()
    test_process_reminders_mandate_signed_after_today()
    test_generate_letter_with_fee_zero()
    test_generate_letter_no_fee()
    test_r61_cap_makes_level_1_for_new_member()
    test_r61_cap_makes_level_2_with_prev_level_1()
    print("PASS test_t11.py")
    return True


def _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                 reminder_fees=None):
    if reminder_fees is None:
        reminder_fees = {"1": 0, "2": 10, "3": 20}
    return Config(
        year=year,
        today=today,
        fees={'adult': 120, 'youth': 60, 'student': 80, 'pensioner': 80, 'honorary': 0},
        family_cap=260,
        due_date=due_date,
        collection_date='2027-01-15',
        creditor={'name': 'SC Example', 'iban': 'CH00000000000000000', 'creditor_id': 'CH12ZZZ00000012345'},
        return_fee=5.0,
        reminder_fees=reminder_fees
    )


def _make_member(member_id='M0001', first_name='Test', last_name='Person',
                 birth_date='1980-01-01', status='regular',
                 family_id='', joined='2020-01-01', left='',
                 street='Street 1', zip_code='1234', city='City'):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street=street, zip=zip_code,
        city=city, email='test@example.ch', iban='CH00000000000000000',
        family_id=family_id, status=status, joined=joined, left=left
    )


def _make_openitem(member_id, year, kind, date, amount_open):
    return OpenItem(
        member_id=member_id, year=year, kind=kind, date=date,
        amount_original=amount_open, amount_open=amount_open
    )


def _make_reminder_prev(member_id, year, level, date="2026-06-01"):
    return {"member_id": member_id, "year": year, "level": level, "date": date}


def _make_mandate_dict(mandate_id='MD0001', member_id='M0001',
                       signed='2025-01-01', status='active'):
    return {
        "mandate_id": mandate_id, "member_id": member_id,
        "iban": "CH00000000000000000", "signed": signed,
        "status": status
    }


def _make_block(member_id='M0001', reason='board decision'):
    return {"member_id": member_id, "reason": reason}


def test_r60_overdue_calculation():
    """R-60: overdue = today - due_date days for regular members."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 1
    # 233 days overdue = level 3 raw, but no prev reminder so cap at 1
    assert reminders[0].level == 1


def test_r60_late_joiner():
    """R-60: for late joiners, overdue = today - (join date + 30 days)."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2026-04-15')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-04-15', 60.0)
    ]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 1
    # (2026-11-19 - 2026-05-15).days = 188 days > 74, level 3 raw, cap at 1
    assert reminders[0].level == 1


def test_r60_not_overdue():
    """R-60: member not overdue if within 14 days."""
    config = _make_config(year=2026, today="2026-04-10", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 0


def test_r61_level_1():
    """R-61: > 14 days = level 1 (when no prev reminder)."""
    config = _make_config(year=2026, today="2026-04-20", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 1
    # 20 days overdue = level 1 raw, no prev so cap at 1
    assert reminders[0].level == 1


def test_r61_level_2():
    """R-61: > 44 days = level 2 (with prev level 1)."""
    config = _make_config(year=2026, today="2026-05-20", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders_prev = [_make_reminder_prev('M0001', 2026, 1)]
    reminders, letters, new_items = process_reminders(
        [member], open_items, reminders_prev, [], config, config.today, config.year
    )
    assert len(reminders) == 1
    # 50 days overdue = level 2 raw, prev level 1 so cap at 2
    assert reminders[0].level == 2


def test_r61_level_3():
    """R-61: > 74 days = level 3 (with prev level 2)."""
    config = _make_config(year=2026, today="2026-06-15", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders_prev = [_make_reminder_prev('M0001', 2026, 2)]
    reminders, letters, new_items = process_reminders(
        [member], open_items, reminders_prev, [], config, config.today, config.year
    )
    assert len(reminders) == 1
    # 107 days overdue = level 3 raw, prev level 2 so cap at 3
    assert reminders[0].level == 3


def test_r61_level_cap():
    """R-61: new level at most one higher than highest previous level."""
    config = _make_config(year=2026, today="2026-12-15", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    # prev level 1, raw level 3, cap at 2
    reminders_prev = [_make_reminder_prev('M0001', 2026, 1)]
    reminders, letters, new_items = process_reminders(
        [member], open_items, reminders_prev, [], config, config.today, config.year
    )
    assert len(reminders) == 1
    assert reminders[0].level == 2


def test_r61_no_level_increase():
    """R-61: if level not higher than previous, no reminder."""
    config = _make_config(year=2026, today="2026-12-15", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders_prev = [_make_reminder_prev('M0001', 2026, 3)]
    reminders, letters, new_items = process_reminders(
        [member], open_items, reminders_prev, [], config, config.today, config.year
    )
    assert len(reminders) == 0


def test_r62_blocked_member():
    """R-62: skip members in reminder_blocks.csv."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminder_blocks = [_make_block('M0001')]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], reminder_blocks, config, config.today, config.year
    )
    assert len(reminders) == 0


def test_r62_active_mandate():
    """R-62: skip members with active mandate."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    mandates = [_make_mandate_dict(member_id='M0001')]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year, mandates
    )
    assert len(reminders) == 0


def test_r62_low_open_amount():
    """R-62: skip members with open amount < 5.00."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 3.0)
    ]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 0


def test_r63_fee_added():
    """R-63: reminder_fee item added if fee > 0."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                          reminder_fees={"1": 0, "2": 10, "3": 20})
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    # prev level 1, so max level 2, fee = 10
    reminders_prev = [_make_reminder_prev('M0001', 2026, 1)]
    reminders, letters, new_items = process_reminders(
        [member], open_items, reminders_prev, [], config, config.today, config.year
    )
    assert len(reminders) == 1
    assert reminders[0].level == 2
    assert reminders[0].fee == 10.0
    assert len(new_items) == 1
    assert new_items[0].kind == 'reminder_fee'
    assert new_items[0].amount_open == 10.0


def test_r63_no_fee_for_level_1():
    """R-63: level 1 has fee 0."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                          reminder_fees={"1": 0, "2": 10, "3": 20})
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    # No prev reminder, so level 1, fee 0
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 1
    assert reminders[0].level == 1
    assert reminders[0].fee == 0.0
    assert len(new_items) == 0


def test_f40_reminders_csv_output():
    """F-40: reminders.csv has correct columns and values."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                          reminder_fees={"1": 0, "2": 10, "3": 20})
    member1 = _make_member(member_id='M0001', joined='2020-01-01')
    member2 = _make_member(member_id='M0002', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0),
        _make_openitem('M0002', 2026, 'fee', '2026-01-01', 60.0),
    ]
    reminders, letters, new_items = process_reminders(
        [member1, member2], open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 2
    assert reminders[0].member_id == 'M0001'
    assert reminders[1].member_id == 'M0002'
    assert hasattr(reminders[0], 'member_id')
    assert hasattr(reminders[0], 'year')
    assert hasattr(reminders[0], 'level')
    assert hasattr(reminders[0], 'open_amount')
    assert hasattr(reminders[0], 'fee')


def test_f41_letter_format():
    """F-41: letter has correct format."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                          reminder_fees={"1": 0, "2": 10, "3": 20})
    member = _make_member(member_id='M0001', first_name='John', last_name='Doe',
                          street='Main St 1', zip_code='1234', city='City',
                          joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(letters) == 1
    letter = letters[0]
    assert 'John Doe' in letter
    assert 'Main St 1' in letter
    assert '1234 City' in letter
    assert 'Reminder 1 for the membership fee 2026' in letter
    assert 'Dear John Doe,' in letter
    assert 'according to our records the following amounts are still open:' in letter
    assert '  2026 fee 120.00' in letter
    assert 'Total: 120.00' in letter
    assert 'Please pay within 30 days.' in letter
    assert 'SC Example, treasurer' in letter


def test_f41_letter_level_2():
    """F-41: level 2 letter has correct message."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                          reminder_fees={"1": 0, "2": 10, "3": 20})
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders_prev = [_make_reminder_prev('M0001', 2026, 1)]
    reminders, letters, new_items = process_reminders(
        [member], open_items, reminders_prev, [], config, config.today, config.year
    )
    assert len(letters) == 1
    assert 'Please pay within 14 days.' in letters[0]
    assert 'Please pay within 30 days.' not in letters[0]
    assert 'This is our final notice.' not in letters[0]


def test_f41_letter_level_3():
    """F-41: level 3 letter has correct message."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                          reminder_fees={"1": 0, "2": 10, "3": 20})
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders_prev = [_make_reminder_prev('M0001', 2026, 2)]
    reminders, letters, new_items = process_reminders(
        [member], open_items, reminders_prev, [], config, config.today, config.year
    )
    assert len(letters) == 1
    assert 'This is our final notice. Please pay within 10 days.' in letters[0]
    assert 'Please pay within 30 days.' not in letters[0]
    assert 'Please pay within 14 days.' not in letters[0]


def test_f41_letter_with_multiple_items():
    """F-41: letter lists all open items."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                          reminder_fees={"1": 0, "2": 10, "3": 20})
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2025, 'fee', '2025-01-01', 50.0),
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0),
        _make_openitem('M0001', 2026, 'event', '2026-05-01', 35.0),
    ]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(letters) == 1
    letter = letters[0]
    assert '  2025 fee 50.00' in letter
    assert '  2026 fee 120.00' in letter
    assert '  2026 event 35.00' in letter
    assert 'Total: 205.00' in letter


def test_f41_letter_total_calculation():
    """F-41: total = open_amount + fee."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                          reminder_fees={"1": 0, "2": 10, "3": 20})
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 100.0)
    ]
    # No prev, so level 1, fee 0
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 1
    assert reminders[0].open_amount == 100.0
    assert reminders[0].fee == 0.0
    letter = letters[0]
    assert 'Total: 100.00' in letter


def test_process_reminders_empty_input():
    """Test with no members."""
    config = _make_config(year=2026)
    reminders, letters, new_items = process_reminders(
        [], [], [], [], config, config.today, config.year
    )
    assert len(reminders) == 0
    assert len(letters) == 0
    assert len(new_items) == 0


def test_process_reminders_no_year_fee():
    """Test that members without a year fee item are not reminded."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'event', '2026-05-01', 35.0),
    ]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 0


def test_process_reminders_sorted_by_member_id():
    """Reminders should be sorted by member_id."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    members = [
        _make_member(member_id='M0003', joined='2020-01-01'),
        _make_member(member_id='M0001', joined='2020-01-01'),
        _make_member(member_id='M0002', joined='2020-01-01'),
    ]
    open_items = [
        _make_openitem('M0003', 2026, 'fee', '2026-01-01', 120.0),
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0),
        _make_openitem('M0002', 2026, 'fee', '2026-01-01', 120.0),
    ]
    reminders, letters, new_items = process_reminders(
        members, open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 3
    assert reminders[0].member_id == 'M0001'
    assert reminders[1].member_id == 'M0002'
    assert reminders[2].member_id == 'M0003'


def test_process_reminders_with_dataclass_mandates():
    """Test that process_reminders works with Mandate dataclass."""
    from clubadmin.data_types import Mandate
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    mandates = [Mandate(
        mandate_id='MD0001', member_id='M0001',
        iban='CH00000000000000000', signed='2025-01-01', status='active'
    )]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year, mandates
    )
    assert len(reminders) == 0


def test_process_reminders_mandate_signed_after_today():
    """Test that mandate signed after today is not considered active."""
    from clubadmin.data_types import Mandate
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    mandates = [Mandate(
        mandate_id='MD0001', member_id='M0001',
        iban='CH00000000000000000', signed='2027-01-01', status='active'
    )]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year, mandates
    )
    assert len(reminders) == 1


def test_generate_letter_with_fee_zero():
    """Test letter when fee is 0 (level 1)."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                          reminder_fees={"1": 0, "2": 10, "3": 20})
    member = _make_member(member_id='M0001', first_name='John', last_name='Doe',
                          street='Main St 1', zip_code='1234', city='City',
                          joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    letter = generate_letter(member, 1, 2026, open_items, 0.0, 120.0, '2026-11-19')
    assert '  2026 reminder_fee' not in letter
    assert 'Total: 120.00' in letter


def test_generate_letter_no_fee():
    """Test letter when fee is 0."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31",
                          reminder_fees={"1": 0, "2": 10, "3": 20})
    member = _make_member(member_id='M0001', first_name='John', last_name='Doe',
                          street='Main St 1', zip_code='1234', city='City',
                          joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    letter = generate_letter(member, 1, 2026, open_items, 0.0, 120.0, '2026-11-19')
    assert '  2026 reminder_fee' not in letter
    assert 'Total: 120.00' in letter


def test_r61_cap_makes_level_1_for_new_member():
    """R-61: new member with no prev reminder gets level 1 max."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders, letters, new_items = process_reminders(
        [member], open_items, [], [], config, config.today, config.year
    )
    assert len(reminders) == 1
    assert reminders[0].level == 1


def test_r61_cap_makes_level_2_with_prev_level_1():
    """R-61: with prev level 1, cap at level 2."""
    config = _make_config(year=2026, today="2026-11-19", due_date="2026-03-31")
    member = _make_member(member_id='M0001', joined='2020-01-01')
    open_items = [
        _make_openitem('M0001', 2026, 'fee', '2026-01-01', 120.0)
    ]
    reminders_prev = [_make_reminder_prev('M0001', 2026, 1)]
    reminders, letters, new_items = process_reminders(
        [member], open_items, reminders_prev, [], config, config.today, config.year
    )
    assert len(reminders) == 1
    assert reminders[0].level == 2


if __name__ == '__main__':
    run_tests()
