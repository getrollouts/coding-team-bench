"""Generating reminder letters for members who owe money."""
from __future__ import annotations
import os
from .models import MemberBalance


def generate_reminders(balances: dict[str, MemberBalance], output_dir: str) -> None:
    """Generate reminder letter .txt files in output_dir for members who owe money."""
    os.makedirs(output_dir, exist_ok=True)

    for member_id, balance in sorted(balances.items()):
        if balance.amount_owed > 0:
            filename = os.path.join(output_dir, "reminder_{}.txt".format(member_id))
            content = _build_reminder_letter(member_id, balance)
            with open(filename, "w", encoding="utf-8") as f:
                f.write(content)


def _build_reminder_letter(member_id: str, balance: MemberBalance) -> str:
    """Build a reminder letter for a member."""
    letter = """Sehr geehrte Damen und Herren,

wir möchten Sie daran erinnern, dass für das Mitglied {member_id} noch ein Betrag
offen ist.

Offener Betrag: {amount_owed:.2f} CHF

Bitte überweisen Sie den offenen Betrag innerhalb der nächsten 14 Tage auf unser
Konto. Vielen Dank für Ihre schnelle Bearbeitung.

Mit freundlichen Grüssen
Ihr Verein
""".format(
        member_id=member_id,
        amount_owed=balance.amount_owed
    )
    return letter
