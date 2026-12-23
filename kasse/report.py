"""Module for writing output files."""

import csv
import os
from typing import List, Dict, Union
from kasse.models import Member, ReminderLetter, BankPayment


def _get_families(members: List[Member]) -> Dict[str, List[str]]:
    """Build family lookup: family_id -> list of member_ids."""
    families: Dict[str, List[str]] = {}
    for m in members:
        if m.family_id:
            if m.family_id not in families:
                families[m.family_id] = []
            families[m.family_id].append(m.member_id)
    return families


def _compute_owed(member: Member, member_fees: dict, payments: dict,
                  families: Dict[str, List[str]], family_cap: float = 260.0) -> float:
    """Compute the owed amount for a single member, applying family cap."""
    member_id = member.member_id
    fee = member_fees.get(member_id, 0.0)
    paid = payments.get(member_id, 0.0)
    
    # Skip honorary members
    if fee == 0:
        return 0.0
    
    # Calculate individual owed
    owed = fee - paid
    
    # Apply family cap
    if member.family_id and member.family_id in families:
        member_ids = families[member.family_id]
        total_fee = sum(member_fees.get(mid, 0.0) for mid in member_ids)
        capped_fee = min(total_fee, family_cap)
        total_paid = sum(payments.get(mid, 0.0) for mid in member_ids)
        # Access family_payments from matching module at runtime
        from kasse.matching import _family_payments
        total_family_paid = total_paid + _family_payments.get(member.family_id, 0.0)
        
        if total_family_paid >= capped_fee:
            owed = 0.0
        else:
            if total_fee > 0:
                member_fee_ratio = fee / total_fee
                family_unpaid = capped_fee - total_family_paid
                owed = max(0, family_unpaid * member_fee_ratio)
    
    # Clamp to 0 if overpaid
    owed = max(0.0, owed)
    
    return owed


def write_owed_csv(members: List[Member], member_fees: dict,
                   payments: dict, output_dir: str) -> str:
    """
    Write owed.csv with columns: member_id, amount
    Only members with amount > 0. Sorted by member_id. Amount to 2 decimal places.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    families = _get_families(members)
    rows = []
    
    for m in members:
        owed = _compute_owed(m, member_fees, payments, families)
        
        if owed > 0.005:  # Small threshold to avoid floating point issues
            rows.append((m.member_id, f"{owed:.2f}"))
    
    # Sort by member_id
    rows.sort(key=lambda x: x[0])
    
    output_path = os.path.join(output_dir, 'owed.csv')
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for row in rows:
            writer.writerow(row)
    
    return output_path


def write_yearly_summary(members: List[Member], member_fees: dict,
                         payments: dict, unmatched: list, output_dir: str) -> str:
    """
    Write a yearly summary text file with income per category,
    total still open, and unmatched payments.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    families = _get_families(members)
    
    # Calculate income
    total_income = sum(payments.values())
    total_open = 0.0
    
    for m in members:
        owed = _compute_owed(m, member_fees, payments, families)
        total_open += owed
    
    output_path = os.path.join(output_dir, 'summary.txt')
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("Jahreszusammenfassung 2026\n")
        f.write("=" * 40 + "\n\n")
        f.write(f"Gesamteinnahmen: {total_income:.2f} CHF\n")
        f.write(f"Noch offene Beträge: {total_open:.2f} CHF\n\n")
        f.write("Nicht zugeordnete Zahlungen:\n")
        if unmatched:
            for p in unmatched:
                # Handle both string format and BankPayment objects
                if isinstance(p, str):
                    f.write(f"  {p}\n")
                elif isinstance(p, BankPayment):
                    f.write(f"  {p.amount:.2f} CHF von {p.sender}: {p.reference}\n")
                else:
                    f.write(f"  {p}\n")
        else:
            f.write("  Keine\n")
    
    return output_path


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
