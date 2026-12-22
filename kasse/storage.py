"""CSV reading and writing for the sports club fee management system."""
from kasse.models import Member, Payment, Reminder, Summary
from typing import List


def read_members(path: str) -> List[Member]:
    """Read members.csv and return a list of Member objects."""
    raise NotImplementedError


def read_payments(path: str) -> List[Payment]:
    """Read bank.csv and return a list of Payment objects."""
    raise NotImplementedError


def write_owed_csv(path: str, owed_data: List[dict]) -> None:
    """Write owed.csv with columns member_id, amount. Sorted by member_id."""
    raise NotImplementedError


def write_reminder_letters(path: str, reminders: List[Reminder]) -> None:
    """Write one .txt reminder letter per reminder into path/reminders/."""
    raise NotImplementedError


def write_summary(path: str, summary: Summary) -> None:
    """Write summary.txt to path/summary.txt."""
    raise NotImplementedError
