"""Module for writing output files."""

from typing import List, Dict
from kasse.models import Member, ReminderLetter


def write_owed_csv(members: List[Member], member_fees: dict,
                   payments: dict, output_dir: str) -> str:
    """
    Write owed.csv with columns: member_id, amount
    Only members with amount > 0. Sorted by member_id. Amount to 2 decimal places.
    """
    raise NotImplementedError


def write_yearly_summary(members: List[Member], member_fees: dict,
                         payments: dict, unmatched: list, output_dir: str) -> str:
    """
    Write a yearly summary text file with income per category,
    total still open, and unmatched payments.
    """
    raise NotImplementedError


def write_reminder_files(letters: List[ReminderLetter], output_dir: str) -> None:
    """
    Write individual reminder letter text files into output_dir.
    Each file named: reminder_<member_id>.txt
    """
    raise NotImplementedError
