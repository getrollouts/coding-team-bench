"""Reminder module: generate friendly reminder letter files."""

import os
from decimal import Decimal
from typing import Dict, List

from .models import Member


def generate_reminders(
    owed: Dict[str, Decimal],
    members: List[Member],
    output_dir: str,
) -> None:
    """Generate reminder letter files for members who still owe money.

    Args:
        owed: dict mapping member_id (str) to amount owed (Decimal).
        members: list of Member objects (for looking up names, emails).
        output_dir: directory where reminder .txt files are written.

    For each member with amount > 0, a file
    `reminder_<member_id>.txt` is created with a friendly reminder letter.
    """
    raise NotImplementedError
