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
    os.makedirs(output_dir, exist_ok=True)

    # Build a lookup for members by ID
    member_lookup = {m.member_id: m for m in members}

    for member_id, amount in sorted(owed.items()):
        if amount <= 0:
            continue

        member = member_lookup.get(member_id)
        if member is None:
            continue

        name = member.name
        email = member.email

        # Build the letter content
        lines = []
        lines.append(f"Dear {name},")
        lines.append("")
        lines.append("Reminder: Outstanding Membership Fee")
        lines.append("")
        lines.append(f"Dear {name},")
        lines.append("")
        lines.append("We would like to remind you that your membership fee for the current year is still outstanding.")
        lines.append("")
        lines.append(f"Amount owed: {amount:.2f} CHF")
        lines.append("")
        lines.append("Please send your payment as soon as possible to keep your membership active.")
        lines.append("")
        lines.append("If you have already sent your payment, please disregard this reminder.")
        lines.append("")
        lines.append("Thank you for your prompt attention to this matter.")
        lines.append("")
        lines.append("Best regards,")
        lines.append("Your Sports Club Treasurer")
        lines.append("")

        if email:
            lines.append(f"Contact: {email}")
            lines.append("")

        lines.append(f"Member ID: {member_id}")
        lines.append("")

        letter = "\n".join(lines)

        # Write the reminder file
        filepath = os.path.join(output_dir, f"reminder_{member_id}.txt")
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(letter)
