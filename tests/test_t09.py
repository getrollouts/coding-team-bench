"""Tests for T09: Reminders and reminder letters."""
import pytest
import sys
import os
import tempfile
import shutil

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clubadmin.data_types import Member, Reminder, OpenItem
from clubadmin.reminders import compute_reminders, write_reminder_letters


def make_member(member_id, first_name, last_name, birth_date, street, zip_code,
                city, email, iban, family_id, status, joined, left=""):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street=street, zip=zip_code, city=city,
        email=email, iban=iban, family_id=family_id, status=status,
        joined=joined, left=left,
    )


def make_open_item(member_id, year, kind, date, amount_original, amount_open):
    return OpenItem(
        member_id=member_id, year=year, kind=kind,
        date=date, amount_original=amount_original,
        amount_open=amount_open,
    )


def make_config(year=2026, today="2026-11-17", due_date="2026-03-31",
                reminder_fees=None):
    if reminder_fees is None:
        reminder_fees = {"1": 0, "2": 10, "3": 20}
    return {
        "year": year,
        "today": today,
        "fees": {"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        "family_cap": 260,
        "due_date": due_date,
        "collection_date": "2027-01-15",
        "creditor": {"name": "SC Example", "iban": "CH9300762011623852957", "creditor_id": "CH12ZZZ00000012345"},
        "return_fee": 5,
        "reminder_fees": reminder_fees,
    }


class TestComputeReminders:
    """Tests for compute_reminders function."""

    def test_basic_reminder(self):
        """Test R-60: basic reminder for overdue fee."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        config = make_config(today="2026-11-17", due_date="2026-03-31")

        reminders = compute_reminders(members, open_items, config, [], [], [])

        assert len(reminders) == 1
        assert reminders[0].member_id == 'M0001'
        assert reminders[0].year == 2026
        assert reminders[0].level == 1
        assert reminders[0].open_amount == 120.0
        assert reminders[0].fee == 0.0

    def test_dues_not_overdue_yet(self):
        """Test R-60: no reminder if not overdue more than 14 days."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        # today - due_date = 14 days exactly
        config = make_config(today="2026-04-15", due_date="2026-03-31")

        reminders = compute_reminders(members, open_items, config, [], [], [])

        assert len(reminders) == 0

    def test_level_2_reminder(self):
        """Test R-61: level 2 for >44 days overdue."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        # today - due_date = 45 days
        config = make_config(today="2026-05-15", due_date="2026-03-31")

        reminders = compute_reminders(members, open_items, config, [], [], [])

        assert len(reminders) == 1
        assert reminders[0].level == 2
        assert reminders[0].fee == 10.0

    def test_level_3_reminder(self):
        """Test R-61: level 3 for >74 days overdue."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        # today - due_date = 75 days
        config = make_config(today="2026-06-15", due_date="2026-03-31")

        reminders = compute_reminders(members, open_items, config, [], [], [])

        assert len(reminders) == 1
        assert reminders[0].level == 3
        assert reminders[0].fee == 20.0

    def test_late_joiner(self):
        """Test R-60: late joiner uses join date + 30 days."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2026-04-15')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-04-15', 120.0, 120.0)]
        # join date = 2026-04-15, + 30 days = 2026-05-15
        # today = 2026-06-15, overdue = 31 days (level 1)
        config = make_config(today="2026-06-15", due_date="2026-03-31")

        reminders = compute_reminders(members, open_items, config, [], [], [])

        assert len(reminders) == 1
        assert reminders[0].level == 1

    def test_blocked_member(self):
        """Test R-62: blocked members are not reminded."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        config = make_config()
        reminder_blocks = [{"member_id": "M0001", "reason": "board decision"}]

        reminders = compute_reminders(members, open_items, config, [], reminder_blocks, [])

        assert len(reminders) == 0

    def test_active_mandate(self):
        """Test R-62: members with active mandate are not reminded."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        config = make_config()
        mandates = [{"mandate_id": "MND001", "member_id": "M0001", "iban": "CH123", "signed": "2026-01-01", "status": "active"}]

        reminders = compute_reminders(members, open_items, config, [], [], mandates)

        assert len(reminders) == 0

    def test_small_open_amount(self):
        """Test R-62: members with open amount < 5.00 are not reminded."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 3.0, 3.0)]
        config = make_config()

        reminders = compute_reminders(members, open_items, config, [], [], [])

        assert len(reminders) == 0

    def test_level_capped_by_previous(self):
        """Test R-61: new level at most one higher than previous highest."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        config = make_config()
        # Previous level 2, so new level can be at most 3
        reminders_prev = [{"member_id": "M0001", "year": 2026, "level": 2, "date": "2026-06-01"}]

        reminders = compute_reminders(members, open_items, config, reminders_prev, [], [])

        assert len(reminders) == 1
        assert reminders[0].level == 3

    def test_no_increase_no_reminder(self):
        """Test R-61: if new level <= previous, no reminder sent."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        config = make_config()
        # Previous level 3, calculated level 3, so no reminder
        reminders_prev = [{"member_id": "M0001", "year": 2026, "level": 3, "date": "2026-06-01"}]

        reminders = compute_reminders(members, open_items, config, reminders_prev, [], [])

        assert len(reminders) == 0

    def test_reminder_fee_added(self):
        """Test R-63: reminder fee item is added."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        config = make_config()

        reminders = compute_reminders(members, open_items, config, [], [], [])

        assert len(reminders) == 1
        # Check that a reminder_fee item was added
        reminder_fee_items = [oi for oi in open_items if oi.kind == 'reminder_fee']
        assert len(reminder_fee_items) == 1
        assert reminder_fee_items[0].amount_open == 10.0

    def test_reminder_fee_existing(self):
        """Test R-63: if reminder_fee already exists, add to it."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [
            make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0),
            make_open_item('M0001', 2026, 'reminder_fee', '2026-10-01', 10.0, 10.0),
        ]
        config = make_config()

        reminders = compute_reminders(members, open_items, config, [], [], [])

        assert len(reminders) == 1
        # The existing reminder_fee should have its amount increased
        reminder_fee_items = [oi for oi in open_items if oi.kind == 'reminder_fee']
        assert len(reminder_fee_items) == 1
        assert reminder_fee_items[0].amount_open == 20.0  # 10 + 10

    def test_non_fee_items_not_reminded(self):
        """Test: non-fee items don't trigger reminders."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'event', '2026-05-01', 30.0, 30.0)]
        config = make_config()

        reminders = compute_reminders(members, open_items, config, [], [], [])

        assert len(reminders) == 0

    def test_reminders_sorted_by_member_id(self):
        """Test: reminders are sorted by member_id."""
        members = [
            make_member('M0002', 'Test', 'User2', '1990-01-01', 'Street 2', '4000', 'Basel', '', '', '', 'regular', '2025-01-01'),
            make_member('M0001', 'Test', 'User1', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01'),
            make_member('M0003', 'Test', 'User3', '1990-01-01', 'Street 3', '4000', 'Basel', '', '', '', 'regular', '2025-01-01'),
        ]
        open_items = [
            make_open_item('M0002', 2026, 'fee', '2026-01-01', 120.0, 120.0),
            make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0),
            make_open_item('M0003', 2026, 'fee', '2026-01-01', 120.0, 120.0),
        ]
        config = make_config()

        reminders = compute_reminders(members, open_items, config, [], [], [])

        assert len(reminders) == 3
        assert reminders[0].member_id == 'M0001'
        assert reminders[1].member_id == 'M0002'
        assert reminders[2].member_id == 'M0003'


class TestWriteReminderLetters:
    """Tests for write_reminder_letters function."""

    def test_letter_created(self):
        """Test that a letter file is created for each reminder."""
        members = [make_member('M0001', 'John', 'Doe', '1990-01-01', 'Main St', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        config = make_config()
        reminders = [Reminder(member_id='M0001', year=2026, level=1, open_amount=120.0, fee=0.0)]

        tmpdir = tempfile.mkdtemp()
        try:
            write_reminder_letters(reminders, members, open_items, config, tmpdir)
            letter_path = os.path.join(tmpdir, 'letters', 'M0001.txt')
            assert os.path.exists(letter_path)
            with open(letter_path, 'r', encoding='utf-8') as f:
                content = f.read()
            assert 'John Doe' in content
            assert 'Main St' in content
            assert '4000 Basel' in content
            assert 'Reminder 1 for the membership fee 2026' in content
            assert 'Dear John Doe,' in content
            assert 'according to our records the following amounts are still open:' in content
            assert '  2026 fee 120.00' in content
            assert 'Total: 120.00' in content
            assert 'Please pay within 30 days.' in content
            assert 'SC Example, treasurer' in content
        finally:
            shutil.rmtree(tmpdir)

    def test_letter_level_2(self):
        """Test letter for level 2 reminder."""
        members = [make_member('M0001', 'Jane', 'Smith', '1990-01-01', 'Oak Ave', '3000', 'Bern', '', '', '', 'regular', '2025-01-01')]
        open_items = [
            make_open_item('M0001', 2026, 'fee', '2026-01-01', 80.0, 80.0),
            make_open_item('M0001', 2026, 'reminder_fee', '2026-10-01', 10.0, 10.0),
        ]
        config = make_config()
        reminders = [Reminder(member_id='M0001', year=2026, level=2, open_amount=80.0, fee=10.0)]

        tmpdir = tempfile.mkdtemp()
        try:
            write_reminder_letters(reminders, members, open_items, config, tmpdir)
            letter_path = os.path.join(tmpdir, 'letters', 'M0001.txt')
            with open(letter_path, 'r', encoding='utf-8') as f:
                content = f.read()
            assert 'Please pay within 14 days.' in content
            assert '  2026 fee 80.00' in content
            assert '  2026 reminder_fee 10.00' in content
            assert 'Total: 90.00' in content
        finally:
            shutil.rmtree(tmpdir)

    def test_letter_level_3(self):
        """Test letter for level 3 reminder."""
        members = [make_member('M0001', 'Bob', 'Jones', '1990-01-01', 'Elm St', '5000', 'Zurich', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 60.0, 60.0)]
        config = make_config()
        reminders = [Reminder(member_id='M0001', year=2026, level=3, open_amount=60.0, fee=20.0)]

        tmpdir = tempfile.mkdtemp()
        try:
            write_reminder_letters(reminders, members, open_items, config, tmpdir)
            letter_path = os.path.join(tmpdir, 'letters', 'M0001.txt')
            with open(letter_path, 'r', encoding='utf-8') as f:
                content = f.read()
            assert 'This is our final notice. Please pay within 10 days.' in content
            assert 'Total: 80.00' in content
        finally:
            shutil.rmtree(tmpdir)

    def test_letter_ends_with_newline(self):
        """Test that letter ends with a newline."""
        members = [make_member('M0001', 'Test', 'User', '1990-01-01', 'Street 1', '4000', 'Basel', '', '', '', 'regular', '2025-01-01')]
        open_items = [make_open_item('M0001', 2026, 'fee', '2026-01-01', 120.0, 120.0)]
        config = make_config()
        reminders = [Reminder(member_id='M0001', year=2026, level=1, open_amount=120.0, fee=0.0)]

        tmpdir = tempfile.mkdtemp()
        try:
            write_reminder_letters(reminders, members, open_items, config, tmpdir)
            letter_path = os.path.join(tmpdir, 'letters', 'M0001.txt')
            with open(letter_path, 'r', encoding='utf-8') as f:
                content = f.read()
            assert content.endswith('\n')
        finally:
            shutil.rmtree(tmpdir)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
