"""Reading CSV files and writing output files."""
from __future__ import annotations
from .models import Member, BankPayment, MemberBalance

def read_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects."""
    raise NotImplementedError


def read_bank_payments(path: str) -> list[BankPayment]:
    """Read bank.csv and return a list of BankPayment objects."""
    raise NotImplementedError


def determine_reference_year(payments: list[BankPayment]) -> int:
    """Determine the reference year from bank payment dates."""
    raise NotImplementedError


def write_owed_csv(balances: dict[str, MemberBalance], output_dir: str) -> None:
    """Write owed.csv to output_dir using atomic write."""
    raise NotImplementedError
