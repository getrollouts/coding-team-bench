"""Module for matching bank payments to members and families."""

import re
from typing import List, Dict
from difflib import SequenceMatcher
from kasse.models import BankPayment, Member, MatchResult


def _normalize_name(name: str) -> str:
    """Normalize a name for comparison: lowercase, remove titles, strip."""
    name = name.strip().lower()
    # Remove common titles
    titles = ['hr', 'fr', 'herr', 'frau', 'dr', 'prof', 'mr', 'mrs', 'ms', 'sr', 'jr']
    for title in titles:
        name = re.sub(r'\b' + title + r'[.]?\s*', '', name)
    return name.strip()


def _similarity(a: str, b: str) -> float:
    """Return similarity ratio between two strings."""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


def _match_by_member_id(reference: str, members: List[Member]) -> str:
    """Try to find a member by member ID in the reference field."""
    match = re.search(r'\bM(\d{3})\b', reference)
    if match:
        member_id = 'M' + match.group(1)
        for m in members:
            if m.member_id == member_id:
                return member_id
    return None


def _get_family_name(reference: str) -> str:
    """Extract family name from reference like 'Familie Vogel' or 'Familie Schär'."""
    match = re.search(r'\bFamilie\s+([A-Za-zäöüÄÖÜß]+)', reference, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return ''


def _match_by_family(reference: str, members: List[Member]) -> List[str]:
    """Try to match a family payment by family name in reference."""
    family_name = _get_family_name(reference)
    if not family_name:
        return []
    
    norm_family = _normalize_name(family_name)
    
    family_members = []
    for m in members:
        if m.family_id is None:
            continue
        parts = m.name.split()
        if len(parts) >= 2:
            member_last = parts[-1]
        else:
            member_last = m.name
        if _similarity(_normalize_name(member_last), norm_family) > 0.7:
            family_members.append(m.member_id)
    
    return family_members


def _is_family_reference(reference: str) -> bool:
    """Check if reference contains a family payment indicator."""
    return bool(re.search(r'\bFamilie\b', reference, re.IGNORECASE))


def _match_by_sender(sender: str, members: List[Member], member_fees: dict) -> str:
    """Try to match a payment by sender name to a member."""
    norm_sender = _normalize_name(sender)
    if not norm_sender:
        return None
    
    best_match = None
    best_score = 0.0
    
    for m in members:
        if member_fees.get(m.member_id, 0) == 0:
            continue
        
        name_lower = m.name.lower()
        score = _similarity(norm_sender, name_lower)
        if score > 0.85 and score > best_score:
            best_score = score
            best_match = m.member_id
    
    return best_match


def _is_unmatched_payment(reference: str) -> bool:
    """Check if a payment is unmatched (donation, event income, etc.)."""
    unmatched_keywords = [
        'spende', 'sponsoring', 'kuchen', 'getränke', 'verkauf',
        'trikots', 'sammelzahlung', 'zins', 'jugendförderung',
        'grillfest', 'dorffest', 'turnfest'
    ]
    ref_lower = reference.lower()
    for kw in unmatched_keywords:
        if kw in ref_lower:
            return True
    return False


def match_payment(payment: BankPayment, members: List[Member],
                  member_fees: dict, payments: dict) -> MatchResult:
    """
    Try to match a single bank payment:
    1. Check if reference contains a member ID (M001, M014, etc.)
    2. Check if reference contains 'Familie' + family name
    3. Try to match by sender name (normalize, case-insensitive, initials, misspellings)
    4. If no match -> unmatched
    """
    if _is_unmatched_payment(payment.reference):
        return MatchResult(member_id=None, family_id=None, amount_applied=0.0)
    
    # 1. Match by member ID in reference
    member_id = _match_by_member_id(payment.reference, members)
    if member_id:
        return MatchResult(member_id=member_id, family_id=None, amount_applied=payment.amount)
    
    # 2. Check if it's a family reference
    if _is_family_reference(payment.reference):
        family_members = _match_by_family(payment.reference, members)
        if family_members:
            family_id = None
            for m in members:
                if m.member_id in family_members:
                    family_id = m.family_id
                    break
            return MatchResult(member_id=None, family_id=family_id, amount_applied=payment.amount)
    
    # 3. Match by sender name
    member_id = _match_by_sender(payment.sender, members, member_fees)
    if member_id:
        return MatchResult(member_id=member_id, family_id=None, amount_applied=payment.amount)
    
    # 4. Unmatched
    return MatchResult(member_id=None, family_id=None, amount_applied=0.0)


def process_all_payments(bank_payments: List[BankPayment], members: List[Member],
                         member_fees: dict) -> dict:
    """
    Process all bank payments and return a dict mapping member_id -> total_paid.
    Also tracks family payments and unmatched payments.
    """
    # Build member lookup
    member_by_id = {m.member_id: m for m in members}
    
    # Build family lookup: family_id -> list of member_ids
    families: Dict[str, List[str]] = {}
    for m in members:
        if m.family_id:
            if m.family_id not in families:
                families[m.family_id] = []
            families[m.family_id].append(m.member_id)
    
    # Track payments per member
    payments: Dict[str, float] = {m.member_id: 0.0 for m in members}
    
    # Track family payments: family_id -> total family payment received
    family_payments: Dict[str, float] = {fid: 0.0 for fid in families}
    
    # Track unmatched payments
    unmatched: List[BankPayment] = []
    
    for payment in bank_payments:
        result = match_payment(payment, members, member_fees, payments)
        
        if result.member_id is not None:
            # Direct member payment
            payments[result.member_id] = payments.get(result.member_id, 0.0) + result.amount_applied
        elif result.family_id is not None:
            # Family payment
            family_payments[result.family_id] = family_payments.get(result.family_id, 0.0) + result.amount_applied
        else:
            # Unmatched payment
            unmatched.append(payment)
    
    # Store unmatched in a module-level variable for report.py to access
    global _unmatched_payments
    _unmatched_payments = unmatched
    
    # Store family payments in a module-level variable for report.py to access
    global _family_payments
    _family_payments = family_payments
    
    return payments


_unmatched_payments: List[BankPayment] = []
_family_payments: Dict[str, float] = {}
