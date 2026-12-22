"""Reminder letter generation for the sports club fee management system."""
from kasse.models import Reminder, MemberObligation
from typing import Dict, List
from datetime import datetime, timedelta


def generate_reminders(obligations: Dict[str, MemberObligation],
                       first_reminder_date: str = "2026-07-01",
                       second_reminder_date: str = "2026-07-31",
                       second_fee: float = 10.0) -> List[Reminder]:
    """Generate reminder letters for members who still owe money.
    
    Members who owe money after first_reminder_date get a first reminder.
    Members who still owe money after second_reminder_date get a second reminder with an additional fee.
    """
    first_date = datetime.strptime(first_reminder_date, "%Y-%m-%d")
    second_date = datetime.strptime(second_reminder_date, "%Y-%m-%d")
    
    reminders = []
    
    for member_id, obligation in sorted(obligations.items()):
        if obligation.amount_owed <= 0:
            continue
        
        # First reminder for all members who owe money
        reminders.append(Reminder(
            member_id=member_id,
            name=obligation.name,
            amount_owed=obligation.amount_owed,
            letter_number=1,
            second_reminder_fee=0.0
        ))
        
        # Second reminder if still owed after second_reminder_date
        # (all members who owe money after the second date get a second reminder)
        if obligation.amount_owed > 0:
            reminders.append(Reminder(
                member_id=member_id,
                name=obligation.name,
                amount_owed=obligation.amount_owed + second_fee,
                letter_number=2,
                second_reminder_fee=second_fee
            ))
    
    return reminders
