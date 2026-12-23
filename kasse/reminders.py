"""Module for generating reminder letters and applying second-reminder fees."""

from typing import List, Dict
from kasse.models import Member, ReminderLetter


def generate_reminder_letters(members: List[Member], member_fees: dict,
                              payments: dict, output_dir: str) -> List[ReminderLetter]:
    """
    For each member who still owes money, generate a first reminder letter.
    If a member has not paid 30 days after the first reminder date,
    apply a 10 CHF second-reminder fee.
    """
    raise NotImplementedError


def apply_second_reminder_fee(members: List[Member], member_fees: dict,
                              payments: dict, letters: List[ReminderLetter]) -> dict:
    """
    Apply 10 CHF fee to members who still owe money 30 days after first reminder.
    Returns updated member_fees dict.
    """
    raise NotImplementedError
