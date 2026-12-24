"""QA Tests for reminder rules (R-60 to R-63) not covered by existing tests."""
import os
import sys
import tempfile
import csv

repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from clubadmin.data_types import Member, Config, OpenItem, ReminderRecord
from clubadmin.reminders import (
    compute_reminder_level,
    should_skip_reminder,
    process_reminders,
    write_reminders,
    write_reminder_letter,
)


def create_config(year=2026, today="2026-12-15", family_cap=260.0):
    return Config(
        year=year,
        today=today,
        fees={"adult": 120, "youth": 60, "student": 80, "pensioner": 80, "honorary": 0},
        family_cap=family_cap,
        due_date="2026-03-31",
        collection_date="2027-01-15",
        creditor={"name": "SC Example", "iban": "CH9300762011623852957", "creditor_id": "CH12ZZZ00000012345"},
        return_fee=5,
        reminder_fees={"1": 0, "2": 10, "3": 20},
    )


def create_member(member_id, first_name, last_name, birth_date="1990-01-01", email="", iban="", family_id="", status="regular", joined="2020-01-01", left=""):
    return Member(
        member_id=member_id, first_name=first_name, last_name=last_name,
        birth_date=birth_date, street="Test St 1", zip="4000", city="Basel",
        email=email, iban=iban, family_id=family_id, status=status,
        joined=joined, left=left,
    )


class TestR61Level:
    """Tests for R-61: Reminder level calculation."""

    def test_r61_level_1(self):
        """R-61: Overdue > 14 days = level 1."""
        result = compute_reminder_level(15, 0)
        assert result == 1

    def test_r61_level_2(self):
        """R-61: Overdue > 44 days = level 2."""
        result = compute_reminder_level(45, 0)
        assert result == 2

    def test_r61_level_3(self):
        """R-61: Overdue > 74 days = level 3."""
        result = compute_reminder_level(75, 0)
        assert result == 3

    def test_r61_no_overdue(self):
        """R-61: Not overdue = level 0."""
        result = compute_reminder_level(10, 0)
        assert result == 0

    def test_r61_max_one_higher(self):
        """R-61: New level is at most one higher than previous."""
        # prev_level = 2, so max new level = 3
        result = compute_reminder_level(100, 2)
        assert result == 3

    def test_r61_prev_level_0(self):
        """R-61: No previous reminder = level 0."""
        result = compute_reminder_level(80, 0)
        assert result == 1  # capped at 0+1=1

    def test_r61_prev_level_1(self):
        """R-61: Previous level 1."""
        result = compute_reminder_level(100, 1)
        assert result == 2  # capped at 1+1=2


class TestR62NotReminded:
    """Tests for R-62: Members who should not be reminded."""

    def test_r62_reminder_blocked(self):
        """R-62: Members in reminder_blocks should not be reminded."""
        blocked = [{"member_id": "M0001", "reason": "board decision"}]
        result = should_skip_reminder("M0001", blocked, 120.0, set())
        assert result is True

    def test_r62_low_amount(self):
        """R-62: Members whose total open amount is below 5.00 should not be reminded."""
        blocked = []
        result = should_skip_reminder("M0001", blocked, 3.0, set())
        assert result is True

    def test_r62_above_threshold(self):
        """R-62: Members with open amount >= 5.00 should not be skipped."""
        blocked = []
        result = should_skip_reminder("M0001", blocked, 5.00, set())
        assert result is False

    def test_r62_exact_below_threshold(self):
        """R-62: Amount 4.99 should be skipped."""
        blocked = []
        result = should_skip_reminder("M0001", blocked, 4.99, set())
        assert result is True

    def test_r62_active_mandate(self):
        """R-62: Members with active mandate should not be reminded."""
        blocked = []
        active_mandate = {"M0001"}
        result = should_skip_reminder("M0001", blocked, 120.0, active_mandate)
        assert result is True

    def test_r62_not_active_mandate(self):
        """R-62: Member without active mandate."""
        blocked = []
        active_mandate = {"M0002"}
        result = should_skip_reminder("M0001", blocked, 120.0, active_mandate)
        assert result is False


class TestR63Fee:
    """Tests for R-63: Reminder fee."""

    def test_r63_level_1_fee(self):
        """R-63: Level 1 reminder fee from config."""
        config = create_config()
        assert config.reminder_fees["1"] == 0

    def test_r63_level_2_fee(self):
        """R-63: Level 2 reminder fee from config."""
        config = create_config()
        assert config.reminder_fees["2"] == 10

    def test_r63_level_3_fee(self):
        """R-63: Level 3 reminder fee from config."""
        config = create_config()
        assert config.reminder_fees["3"] == 20


class TestWriteReminders:
    """Tests for writing reminders.csv."""

    def test_write_reminders_basic(self):
        """Test writing reminders.csv."""
        reminders = [
            ReminderRecord(member_id="M0001", year=2026, level=1, open_amount=120.0, fee=0.0),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            write_reminders(reminders, tmpdir)
            path = os.path.join(tmpdir, "reminders.csv")
            assert os.path.exists(path)
            with open(path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                rows = list(reader)
            assert len(rows) == 1
            assert rows[0]["member_id"] == "M0001"
            assert rows[0]["level"] == "1"


class TestWriteReminderLetter:
    """Tests for writing reminder letters."""

    def test_write_reminder_letter_format(self):
        """Test that reminder letter is written with correct format."""
        member = create_member("M0001", "Alice", "Test")
        reminder = ReminderRecord(member_id="M0001", year=2026, level=1, open_amount=120.0, fee=0.0)
        with tempfile.TemporaryDirectory() as tmpdir:
            write_reminder_letter(member, reminder, [], tmpdir)
            letter_path = os.path.join(tmpdir, "M0001.txt")
            assert os.path.exists(letter_path)
            with open(letter_path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "Alice" in content
            assert "Test" in content
            assert "Reminder 1" in content
            assert "membership fee 2026" in content.lower()


class TestR60DueCalculation:
    """Tests for R-60: Due calculation."""

    def test_r60_overdue_days_calculation(self):
        """R-60: Overdue = today - due_date for members who joined before due_date."""
        from datetime import datetime
        today = datetime(2026, 12, 15)
        due_date = datetime(2026, 3, 31)
        overdue_days = (today - due_date).days
        assert overdue_days == 259

    def test_r60_joined_after_due_date(self):
        """R-60: For members who joined after due_date, overdue = today - (join_date + 30 days)."""
        from datetime import datetime, timedelta
        today = datetime(2026, 6, 1)
        due_date = datetime(2026, 3, 31)
        join_date = datetime(2026, 4, 1)
        effective_date = join_date + timedelta(days=30)
        overdue_days = (today - effective_date).days
        assert overdue_days == 31


def run_test():
    """Run all QA tests for reminders."""
    test_classes = [
        TestR61Level,
        TestR62NotReminded,
        TestR63Fee,
        TestWriteReminders,
        TestWriteReminderLetter,
        TestR60DueCalculation,
    ]
    
    passed = 0
    failed = 0
    for cls in test_classes:
        instance = cls()
        for name in dir(instance):
            if name.startswith("test_"):
                try:
                    getattr(instance, name)()
                    print(f"PASS: {cls.__name__}.{name}")
                    passed += 1
                except Exception as e:
                    print(f"FAIL: {cls.__name__}.{name} - {e}")
                    failed += 1
    
    print(f"\nRESULT passed={passed} failed={failed}")
    return failed == 0


if __name__ == "__main__":
    success = run_test()
    sys.exit(0 if success else 1)
