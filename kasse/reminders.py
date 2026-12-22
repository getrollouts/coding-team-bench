"""Reminders module: generates reminder letters for members who owe money."""

import os
from datetime import date, timedelta

from kasse.models import Member
from kasse.storage import write_reminder_letter


def generate_reminders(owed, members, first_reminder_date, output_dir):
    """Generate reminder letters for members who owe money."""
    member_map = {m.member_id: m for m in members}
    letter_paths = []

    for member_id, amount in owed.items():
        if amount <= 0:
            continue
        member = member_map.get(member_id)
        if member is None:
            continue
        due_date = first_reminder_date + timedelta(days=30)
        letter_path = os.path.join(output_dir, f"reminder_{member_id}_1.txt")
        write_reminder_letter(
            path=letter_path,
            member_id=member_id,
            name=member.name,
            amount=amount,
            reminder_number=1,
            due_date=due_date,
        )
        letter_paths.append(letter_path)

    return letter_paths


def generate_second_reminders(owed, members, first_reminder_date, output_dir):
    """Generate second reminder letters with a 10 CHF fee."""
    member_map = {m.member_id: m for m in members}
    letter_paths = []
    second_reminder_date = first_reminder_date + timedelta(days=30)

    for member_id, amount in owed.items():
        if amount <= 0:
            continue
        member = member_map.get(member_id)
        if member is None:
            continue
        due_date = second_reminder_date + timedelta(days=30)
        letter_path = os.path.join(output_dir, f"reminder_{member_id}_2.txt")
        write_reminder_letter(
            path=letter_path,
            member_id=member_id,
            name=member.name,
            amount=amount,
            reminder_number=2,
            due_date=due_date,
        )
        letter_paths.append(letter_path)

    return letter_paths
