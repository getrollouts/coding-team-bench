"""storage.py - Read input CSVs and write output files."""

from kasse.models import Member, Payment, MemberOwed, ReportData


def load_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects."""
    raise NotImplementedError


def load_payments(path: str) -> list[Payment]:
    """Read bank.csv and return a list of Payment objects."""
    raise NotImplementedError


def write_owed_csv(path: str, owed: list[MemberOwed]) -> None:
    """Write owed.csv with columns member_id, amount. Sorted by member_id."""
    raise NotImplementedError


def write_reminder_letter(path: str, member_id: str, name: str, amount: float, reminder_num: int) -> None:
    """Write a text file with a reminder letter for the given member."""
    raise NotImplementedError


def write_report(path: str, report: ReportData) -> None:
    """Write the yearly summary report as a text file."""
    raise NotImplementedError
