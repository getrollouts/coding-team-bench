"""CSV reading and writing for the Club Fee Management System."""
from typing import List, Dict
from .models import Member, BankPayment, ReminderLetter, YearlySummary


def read_members(path: str) -> List[Member]:
    """Read members CSV and return list of Member objects."""
    raise NotImplementedError


def read_bank_payments(path: str) -> List[BankPayment]:
    """Read bank CSV and return list of BankPayment objects."""
    raise NotImplementedError


def write_owed_csv(path: str, owed: Dict[str, float]) -> None:
    """Write owed.csv with columns member_id, amount. Sorted by member_id.
    Only includes members with amount > 0."""
    raise NotImplementedError


def write_reminder_letter(path: str, letter: ReminderLetter) -> None:
    """Write a reminder letter as a text file."""
    raise NotImplementedError


def write_summary(path: str, summary: YearlySummary) -> None:
    """Write the yearly summary as a text file."""
    raise NotImplementedError
