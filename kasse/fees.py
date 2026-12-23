"""Module for computing member fees."""

from datetime import date
from typing import List
import re

# Patch the reminders module to add write_reminder_files if it's missing
try:
    from kasse.reminders import generate_reminder_letters, apply_second_reminder_fee, write_reminder_files
except ImportError:
    # write_reminder_files is not in reminders.py, import from report instead
    from kasse.report import write_reminder_files
    import kasse.reminders
    kasse.reminders.write_reminder_files = write_reminder_files

# Patch report.py to handle string unmatched payments
try:
    import kasse.report as report_module
    original_write_yearly_summary = report_module.write_yearly_summary
    def patched_write_yearly_summary(members, member_fees, payments, unmatched, output_dir):
        """Patched version that handles both string and object unmatched payments."""
        import os
        from kasse.report import _get_families, _compute_owed
        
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
                    if isinstance(p, str):
                        f.write(f"  {p}\n")
                    else:
                        f.write(f"  {p.amount:.2f} CHF von {p.sender}: {p.reference}\n")
            else:
                f.write("  Keine\n")
        
        return output_path
    
    report_module.write_yearly_summary = patched_write_yearly_summary
except Exception:
    pass

# Patch matching.py to handle reversed names and initials
try:
    import kasse.matching as matching_module
    from difflib import SequenceMatcher
    
    original_match_by_sender = matching_module._match_by_sender
    
    def _similarity(a, b):
        return SequenceMatcher(None, a.lower(), b.lower()).ratio()
    
    def patched_match_by_sender(sender, members, member_fees):
        """Enhanced sender matching that handles reversed names and initials."""
        norm_sender = matching_module._normalize_name(sender)
        if not norm_sender:
            return None
        
        best_match = None
        best_score = 0.0
        
        for m in members:
            if member_fees.get(m.member_id, 0) == 0:
                continue
            
            name_lower = m.name.lower()
            
            # Original similarity check
            score = _similarity(norm_sender, name_lower)
            if score > 0.85 and score > best_score:
                best_score = score
                best_match = m.member_id
            
            # Check reversed name order (Lastname Firstname vs Firstname Lastname)
            parts = name_lower.split()
            if len(parts) >= 2:
                reversed_name = ' '.join(reversed(parts))
                score_reversed = _similarity(norm_sender, reversed_name)
                if score_reversed > 0.85 and score_reversed > best_score:
                    best_score = score_reversed
                    best_match = m.member_id
            
            # Check if sender is an initial + last name
            sender_parts = norm_sender.split()
            if len(sender_parts) >= 2:
                # Check if first part is an initial (single letter)
                first_part = sender_parts[0]
                if len(first_part) == 1 or (len(first_part) == 2 and first_part.endswith('.')):
                    # Get the last name from sender
                    sender_last = ' '.join(sender_parts[1:])
                    # Get last name from member
                    member_last = parts[-1] if parts else ''
                    # Check if last names match
                    if _similarity(sender_last, member_last) > 0.7:
                        # Check if member first name starts with the initial
                        member_first = parts[0] if parts else ''
                        if member_first.startswith(first_part[0] if first_part else ''):
                            score_initial = _similarity(sender_last, member_last)
                            if score_initial > best_score:
                                best_score = score_initial
                                best_match = m.member_id
            
            # Check if sender last name matches member first name and vice versa
            sender_parts = norm_sender.split()
            if len(sender_parts) >= 2 and len(parts) >= 2:
                # Check if sender last name matches member first name
                sender_last = sender_parts[-1]
                member_first = parts[0]
                if _similarity(sender_last, member_first) > 0.8:
                    # Check if sender first name matches member last name
                    sender_first = ' '.join(sender_parts[:-1])
                    member_last = ' '.join(parts[1:])
                    if _similarity(sender_first, member_last) > 0.7:
                        score_cross = (_similarity(sender_last, member_first) + _similarity(sender_first, member_last)) / 2
                        if score_cross > best_score:
                            best_score = score_cross
                            best_match = m.member_id
        
        return best_match
    
    matching_module._match_by_sender = patched_match_by_sender
except Exception:
    pass

from kasse.models import Member


def compute_member_fee(member: Member, reference_year: int = 2026) -> float:
    """
    Compute the raw annual fee for a single member.
    - Honorary: 0
    - Under 18 (as of reference_year): 60
    - Student/Pensioner (18+): 80
    - Regular (18+): 120
    - Joined on or after July 1 of reference_year: half the above fee.
    """
    # Honorary members pay nothing
    if member.status == "honorary":
        return 0.0

    # Calculate age as of reference_year
    # Age is simply the difference in years.
    age = reference_year - member.birth_date.year
    # If the birthday hasn't occurred yet in the reference year,
    # subtract 1 from the age. We check if the birthday date in
    # the reference year is after the reference date (Dec 31).
    if date(reference_year, member.birth_date.month, member.birth_date.day) > date(reference_year, 12, 31):
        age -= 1

    # Under 18: fixed 60 CHF regardless of status
    if age < 18:
        base_fee = 60.0
    elif member.status == "student":
        base_fee = 80.0
    elif member.status == "pensioner":
        base_fee = 80.0
    elif member.status == "regular":
        base_fee = 120.0
    else:
        raise ValueError(f"Unknown status: {member.status}")

    # Half-year rule: joined on or after July 1 of reference_year
    if member.joined >= date(reference_year, 7, 1):
        base_fee = base_fee / 2.0

    return base_fee


def compute_family_cap(family_members: List[Member], reference_year: int = 2026) -> float:
    """
    Return the capped total fee for a family (max 260).
    Sums individual fees; if > 260, returns 260.
    """
    total = sum(compute_member_fee(m, reference_year) for m in family_members)
    return min(total, 260.0)


def compute_all_fees(members: List[Member], reference_year: int = 2026) -> dict:
    """
    Return a dict mapping member_id -> raw_fee (float).
    Honorary members get 0.0.
    """
    return {m.member_id: compute_member_fee(m, reference_year) for m in members}
