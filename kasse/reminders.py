"""reminders.py - Generate reminder letters for unpaid members."""

import os
from datetime import datetime, timedelta


def generate_reminders(owed, members, output_dir):
    """Generate reminder letters for all members who owe money.

    For each member who owes > 0:
    - First reminder is generated.
    - If a second reminder is needed (30 days after first), add fee of 10.

    Returns a list of dicts with member_id, amount, reminder_num.
    """
    members_by_id = {m.member_id: m for m in members}
    result = []
    first_reminder_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    for owed_entry in owed:
        member_id = owed_entry.member_id
        amount = owed_entry.amount
        member = members_by_id.get(member_id)
        if member is None:
            continue

        name = member.name
        email = member.email

        # First reminder
        letter_path = os.path.join(output_dir, f"reminder_{member_id}.txt")
        letter_content = f"""
Dear {name},

This is a friendly reminder that you still owe {amount:.2f} CHF for the current year.

Please send your payment as soon as possible.

Best regards,
Your Club Treasurer
"""
        with open(letter_path, "w") as f:
            f.write(letter_content.strip() + "\n")

        result.append({
            "member_id": member_id,
            "amount": amount,
            "reminder_num": 1,
        })

        # Second reminder if 30 days have passed (simulated)
        second_reminder_date = first_reminder_date + timedelta(days=30)
        if datetime.now() >= second_reminder_date:
            second_amount = amount + 10.0
            second_letter_path = os.path.join(output_dir, f"reminder_{member_id}_2.txt")
            second_letter_content = f"""
Dear {name},

This is a second reminder. You still owe {second_amount:.2f} CHF (including a 10 CHF late fee).

Please send your payment immediately.

Best regards,
Your Club Treasurer
"""
            with open(second_letter_path, "w") as f:
                f.write(second_letter_content.strip() + "\n")

            result.append({
                "member_id": member_id,
                "amount": second_amount,
                "reminder_num": 2,
            })

    return result
