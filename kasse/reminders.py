"""Reminder letter generation for the sports club fee management system."""
from kasse.models import Reminder, MemberObligation
from typing import Dict, List


def generate_reminders(obligations: Dict[str, MemberObligation],
                       first_reminder_date: str = "2026-07-01",
                       second_reminder_date: str = "2026-07-31",
                       second_fee: float = 10.0) -> List[Reminder]:
    """Generate reminder letters for members who still owe money."""
    raise NotImplementedError
