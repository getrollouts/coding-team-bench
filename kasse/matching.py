"""Payment matching module: matches bank payments to members or families."""

import re
import unicodedata

from .models import BankPayment, Family, MatchedPayment, Member


def normalize_name(name: str) -> str:
    """Normalize a name for comparison: lowercase, remove accents, remove titles.

    Args:
        name: The name string to normalize.

    Returns:
        Normalized name string.
    """
    if not name:
        return ""
    # Remove titles like Hr., Fr., etc.
    title_pattern = r'^(?:Hr|Fr|Herr|Frau|Dr|Prof)[.]?\s*'
    name = re.sub(title_pattern, '', name.strip())
    # Lowercase
    name = name.lower().strip()
    # Remove accents (normalize unicode, remove combining marks)
    name = unicodedata.normalize('NFD', name)
    name = ''.join(c for c in name if unicodedata.category(c) != 'Mn')
    # Normalize umlauts: ä->ae, ö->oe, ü->ue, ß->ss
    name = name.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    name = name.replace('Ä', 'ae').replace('Ö', 'oe').replace('Ü', 'ue')
    name = name.replace('ß', 'ss')
    # Collapse whitespace
    name = re.sub(r'\s+', ' ', name).strip()
    return name


def extract_member_id_from_reference(reference: str) -> str:
    """Extract a member ID (e.g. M005) from a reference string.

    Args:
        reference: The reference text from a bank payment.

    Returns:
        The member ID if found, else empty string.
    """
    match = re.search(r'M\d{3}', reference)
    if match:
        return match.group(0)
    return ""


def extract_family_name_from_reference(reference: str) -> str:
    """Extract a family name from reference (e.g. Familie Huber -> Huber).

    Args:
        reference: The reference text.

    Returns:
        The family surname if found, else empty string.
    """
    # Try "Familie X" pattern
    match = re.search(r'familie\s+(\w+)', reference, re.IGNORECASE)
    if match:
        return match.group(1)
    # Try "Familienname X" pattern
    match = re.search(r'familienname\s+(\w+)', reference, re.IGNORECASE)
    if match:
        return match.group(1)
    return ""


def _tokenize(name: str) -> list:
    """Tokenize a name into parts."""
    return [t for t in name.split() if t]


def _names_match(sender_normalized: str, member_name: str, member_id: str, members: list) -> bool:
    """Check if a sender name matches a member's name.
    
    Handles: exact match, initial + last name, reversed order,
    partial match (sender is a substring or close match).
    """
    sender_tokens = _tokenize(sender_normalized)
    member_tokens = _tokenize(member_name)
    
    # Exact match
    if sender_normalized == member_name:
        return True
    
    # Reversed order: sender is "Last First", member is "First Last"
    if len(sender_tokens) == len(member_tokens) == 2:
        if sender_tokens[0] == member_tokens[1] and sender_tokens[1] == member_tokens[0]:
            return True
    
    # Initial + last name: sender is "S. Meier", member is "Sandra Meier"
    if len(sender_tokens) >= 2 and len(member_tokens) >= 2:
        # Check if sender is [Initial.] [Lastname]
        first_sender = sender_tokens[0]
        last_sender = sender_tokens[-1]
        # Check if first_sender is an initial (single letter possibly with dot)
        if re.match(r'^[a-z]\.?$', first_sender):
            # Check if last_sender matches member's last name
            if last_sender == member_tokens[-1]:
                return True
        # Check if sender is a prefix of member name (partial)
        # e.g., sender_tokens = ['sandra', 'meier'] vs member_tokens = ['sandra', 'meier']
        # Already covered by exact match above
    
    # Partial match: sender tokens are a subset of member tokens
    if len(sender_tokens) > 0 and len(member_tokens) > 0:
        sender_set = set(sender_tokens)
        member_set = set(member_tokens)
        # All sender tokens should be in member tokens
        if sender_set.issubset(member_set) and len(sender_set) >= 1:
            return True
    
    # Check if sender is contained in member name (partial)
    for sender_part in sender_tokens:
        if len(sender_part) > 2 and sender_part in member_name:
            return True
    
    return False


def match_payment_to_member(payment: BankPayment, members: list) -> MatchedPayment:
    """Attempt to match a bank payment to an individual member.

    Strategy:
    1. Check reference for member ID.
    2. Try exact name match (case-insensitive, normalized).
    3. Try initial + last name match.
    4. Try partial/fuzzy name match.
    5. Try reversed name order.

    Args:
        payment: The BankPayment to match.
        members: List of all members.

    Returns:
        A MatchedPayment if matched, else one with None values.
    """
    # Step 1: Check reference for member ID
    member_id_from_ref = extract_member_id_from_reference(payment.reference)
    if member_id_from_ref:
        for m in members:
            if m.member_id == member_id_from_ref:
                return MatchedPayment(
                    payment=payment,
                    member_id=m.member_id,
                    family_id=None,
                    confidence="high"
                )
    
    # Normalize sender name
    sender_normalized = normalize_name(payment.sender)
    
    # Step 2: Try name matching
    for m in members:
        member_name_normalized = normalize_name(m.name)
        if _names_match(sender_normalized, member_name_normalized, m.member_id, members):
            return MatchedPayment(
                payment=payment,
                member_id=m.member_id,
                family_id=None,
                confidence="high"
            )
    
    return MatchedPayment(
        payment=payment,
        member_id=None,
        family_id=None,
        confidence="none"
    )


def match_payment_to_family(payment: BankPayment, families: list, members: list) -> MatchedPayment:
    """Attempt to match a bank payment to a family.

    Strategy:
    1. Check reference for family name pattern (Familie X).
    2. Check if sender matches any family member's name.
    3. Check if reference contains a family member's name.

    Args:
        payment: The BankPayment to match.
        families: List of all families.
        members: List of all members.

    Returns:
        A MatchedPayment if matched, else one with None values.
    """
    # Step 1: Check reference for "Familie X" pattern
    family_name_from_ref = extract_family_name_from_reference(payment.reference)
    if family_name_from_ref:
        family_name_normalized = normalize_name(family_name_from_ref)
        for f in families:
            # Get the family members and check if any member's last name matches
            for m in f.members:
                member_name_normalized = normalize_name(m.name)
                member_tokens = _tokenize(member_name_normalized)
                if member_tokens and member_tokens[-1] == family_name_normalized:
                    return MatchedPayment(
                        payment=payment,
                        member_id=None,
                        family_id=f.family_id,
                        confidence="high"
                    )
    
    # Step 2: Check if sender matches any family member's name AND reference suggests family
    sender_normalized = normalize_name(payment.sender)
    reference_lower = payment.reference.lower()
    
    # Check if reference contains family-related keywords
    family_keywords = ['familie', 'familienbeitrag', 'familienmitglied', 'rest familie', 'teilzahlung']
    is_family_reference = any(kw in reference_lower for kw in family_keywords)
    
    if is_family_reference or 'familie' in reference_lower:
        for f in families:
            for m in f.members:
                member_name_normalized = normalize_name(m.name)
                if _names_match(sender_normalized, member_name_normalized, m.member_id, members):
                    return MatchedPayment(
                        payment=payment,
                        member_id=None,
                        family_id=f.family_id,
                        confidence="high"
                    )
    
    # Step 3: Check if sender is just a last name and reference suggests family
    if is_family_reference:
        sender_tokens = _tokenize(sender_normalized)
        if len(sender_tokens) == 1:
            # Single last name - check if it matches any family's last name
            for f in families:
                for m in f.members:
                    member_name_normalized = normalize_name(m.name)
                    member_tokens = _tokenize(member_name_normalized)
                    if member_tokens and member_tokens[-1] == sender_tokens[0]:
                        return MatchedPayment(
                            payment=payment,
                            member_id=None,
                            family_id=f.family_id,
                            confidence="medium"
                        )
    
    return MatchedPayment(
        payment=payment,
        member_id=None,
        family_id=None,
        confidence="none"
    )


def match_all_payments(payments: list, members: list, families: list) -> tuple:
    """Match all bank payments to members or families.

    Args:
        payments: All bank payments.
        members: All members.
        families: All families.

    Returns:
        A tuple of (matched_payments, unmatched_payments).
    """
    matched_payments = []
    unmatched_payments = []
    
    for payment in payments:
        # First, try to match to a family (family payments take precedence)
        family_match = match_payment_to_family(payment, families, members)
        if family_match.family_id is not None and family_match.confidence != "none":
            matched_payments.append(family_match)
            continue
        
        # Then, try to match to an individual member
        member_match = match_payment_to_member(payment, members)
        if member_match.member_id is not None and member_match.confidence != "none":
            matched_payments.append(member_match)
            continue
        
        # Unmatched
        unmatched_payments.append(payment)
    
    return matched_payments, unmatched_payments
