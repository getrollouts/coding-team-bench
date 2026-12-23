"""
kasse.reminders – Generate friendly reminder letters.
"""
import os
from datetime import datetime


def generate_reminders(owed_data: dict, members: list, output_dir: str) -> list:
    """Generate reminder letter files for members who owe money. Returns list of file paths."""
    # Build member lookup
    member_lookup = {m.member_id: m for m in members}
    
    # Determine the first reminder date
    first_reminder_date = datetime.now().strftime("%Y-%m-%d")
    
    generated_files = []
    
    for member_id, amount in sorted(owed_data.items()):
        if amount <= 0:
            continue
        
        member = member_lookup.get(member_id)
        if not member:
            continue
        
        letter_content = _generate_reminder_letter(member, amount, first_reminder_date)
        
        filename = f"{member_id}_reminder.txt"
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(letter_content)
        
        generated_files.append(filepath)
    
    return generated_files


def _generate_reminder_letter(member, amount, date_str):
    """Generate the content of a reminder letter."""
    letter = f"""Sehr geehrte(r) {member.name},

wir hoffen, es geht Ihnen gut. Hiermit möchten wir Sie freundlich daran erinnern,
 dass für das Jahr 2026 noch ein Betrag von {amount:.2f} CHF offen ist.

Bitte überweisen Sie den offenen Betrag bis spätestens 30 Tagen nach Erhalt
dieser Erinnerung auf unser Konto.

Falls Sie diese Zahlung bereits erledigt haben, betrachten Sie diese Erinnerung
 bitte als gegenstandslos.

Vielen Dank für Ihre Unterstützung des Vereins!

Mit freundlichen Grüßen
Ihr Verein
"""
    return letter
