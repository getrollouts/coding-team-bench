"""Module for reading and parsing CSV files."""

from typing import List
from kasse.models import Member, BankPayment


def read_members(path: str) -> List[Member]:
    """Read members.csv and return a list of Member objects."""
    raise NotImplementedError


def read_bank(path: str) -> List[BankPayment]:
    """Read bank.csv and return a list of BankPayment objects."""
    raise NotImplementedError
