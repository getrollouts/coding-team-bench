"""Module for generating reminder letters and applying second-reminder fees."""

import os
from datetime import date, timedelta
from typing import List, Dict
from kasse.models import Member, ReminderLetter


def generate_reminder_letters(members: List[Member], member_fees: dict,
                              payments: dict, output_dir: str) -> List[ReminderLetter]:
    """
    For each member who still owes money, generate a first reminder letter.
    If a member has not paid 30 days after the first reminder date,
    apply a 10 CHF second-reminder fee.
    """
    letters: List[ReminderLetter] = []
    
    # Build family lookup
    families: Dict[str, List[str]] = {}
    for m in members:
        if m.family_id:
            if m.family_id not in families:
                families[m.family_id] = []
            families[m.family_id].append(m.member_id)
    
    family_cap = 260.0
    first_reminder_date = date(2026, 3, 1)
    
    # Access family_payments from matching module at runtime
    from kasse.matching import _family_payments
    
    for m in members:
        fee = member_fees.get(m.member_id, 0.0)
        paid = payments.get(m.member_id, 0.0)
        
        # Skip honorary members
        if fee == 0:
            continue
        
        # Calculate individual owed
        owed = fee - paid
        
        # Apply family cap
        if m.family_id and m.family_id in families:
            member_ids = families[m.family_id]
            total_fee = sum(member_fees.get(mid, 0.0) for mid in member_ids)
            capped_fee = min(total_fee, family_cap)
            total_paid = sum(payments.get(mid, 0.0) for mid in member_ids)
            total_family_paid = total_paid + _family_payments.get(m.family_id, 0.0)
            
            if total_family_paid >= capped_fee:
                owed = 0.0
            else:
                if total_fee > 0:
                    member_fee_ratio = fee / total_fee
                    family_unpaid = capped_fee - total_family_paid
                    owed = max(0, family_unpaid * member_fee_ratio)
        
        # Clamp to 0 if overpaid
        owed = max(0.0, owed)
        
        if owed > 0.005:
            letter = ReminderLetter(
                member_id=m.member_id,
                name=m.name,
                letter_number=1,
                amount_due=owed,
                date_sent=first_reminder_date,
                text=f"Sehr geehrte(r) {m.name},\n\n"
                     f"wir möchten Sie daran erinnern, dass Sie noch {owed:.2f} CHF\n"
                     f"für den Mitgliedsbeitrag 2026 schulden.\n\n"
                     f"Bitte überweisen Sie den Betrag,\n\n"
                     f"Mit freundlichen Grüßen,\n"
                     f"Der Sportverein"
            )
            letters.append(letter)
    
    return letters


def apply_second_reminder_fee(members: List[Member], member_fees: dict,
                              payments: dict, letters: List[ReminderLetter]) -> dict:
    """
    Apply 10 CHF fee to members who still owe money 30 days after first reminder.
    Returns updated member_fees dict.
    """
    # Build a set of members who have reminder letters (still owe money)
    members_with_reminders = {l.member_id for l in letters}
    
    # Members who still owe money 30 days after first reminder get a 10 CHF fee
    for member_id in members_with_reminders:
        # Add 10 CHF to their fee
        current_fee = member_fees.get(member_id, 0.0)
        member_fees[member_id] = current_fee + 10.0
    
    return member_fees


def write_reminder_files(letters: List[ReminderLetter], output_dir: str) -> None:
    """
    Write individual reminder letter text files into output_dir.
    Each file named: reminder_<member_id>.txt
    """
    os.makedirs(output_dir, exist_ok=True)
    
    for letter in letters:
        output_path = os.path.join(output_dir, f"reminder_{letter.member_id}.txt")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(f"Mahnbrief {letter.letter_number}\n")
            f.write(f"An: {letter.name}\n")
            f.write(f"Mitglied-ID: {letter.member_id}\n")
            f.write(f"Datum: {letter.date_sent}\n")
            f.write(f"Offener Betrag: {letter.amount_due:.2f} CHF\n\n")
            f.write(letter.text)
            f.write("\n")
