"""matching.py - Assign bank payments to members and families."""

import re
from kasse.models import Member, Payment


def _normalize_name(name):
    """Normalize a name for comparison: lowercase, replace umlauts, remove titles."""
    name = name.lower().strip()
    name = name.replace("\u00e4", "ae").replace("\u00f6", "oe").replace("\u00fc", "ue")
    name = name.replace("\u00d6", "oe").replace("\u00c4", "ae").replace("\u00dc", "ue")
    name = name.replace("\u00df", "ss")
    title_patterns = [
        r"hr\.\s*", r"fr\.\s*",
        r"herr\s*", r"frau\s*",
        r"dr\.?\s*",
    ]
    for pattern in title_patterns:
        name = re.sub(pattern, "", name)
    return name


def _find_member_by_id_reference(reference, members):
    """Check if reference contains M### pattern and return the matching member."""
    match = re.search(r"M(\d+)", reference)
    if match:
        member_id = "M" + match.group(1)
        for m in members:
            if m.member_id == member_id:
                return m
    return None


def _find_family_by_name(reference, members):
    """Try to find a family name in the reference and return the family_id."""
    ref_lower = reference.lower()
    if "familie" not in ref_lower:
        return None
    match = re.search(r"familie\s+([a-z\u00e4\u00f6\u00fc\u00d6\u00c4\u00dc\u00df]+)", ref_lower)
    if match:
        family_name = match.group(1).strip()
        for m in members:
            if m.family_id and m.name:
                normalized_member = _normalize_name(m.name)
                if family_name in normalized_member or normalized_member in family_name:
                    return m.family_id
    return None


def _find_family_by_sender(sender, members):
    """Match sender to a member and return their family_id."""
    normalized_sender = _normalize_name(sender)
    sender_parts = normalized_sender.split()
    for m in members:
        if m.family_id and m.name:
            normalized_member = _normalize_name(m.name)
            member_parts = normalized_member.split()
            if normalized_sender == normalized_member:
                return m.family_id
            if len(sender_parts) <= len(member_parts):
                if sender_parts == member_parts[:len(sender_parts)]:
                    return m.family_id
            if len(sender_parts) >= 2:
                reversed_sender = sender_parts[-1] + " " + sender_parts[0]
                if reversed_sender == normalized_member:
                    return m.family_id
                if normalized_member.startswith(reversed_sender):
                    return m.family_id
            if len(sender_parts) == 1 and len(member_parts) >= 2:
                if sender_parts[0] == member_parts[-1]:
                    return m.family_id
            for part in sender_parts:
                if len(part) > 2 and part in normalized_member:
                    return m.family_id
    return None


def _find_member_by_name(sender, members):
    """Match sender name to a member name."""
    normalized_sender = _normalize_name(sender)
    for m in members:
        normalized_member = _normalize_name(m.name)
        if normalized_sender == normalized_member:
            return m
    for m in members:
        normalized_member = _normalize_name(m.name)
        sender_parts = normalized_sender.split()
        member_parts = normalized_member.split()
        if len(sender_parts) <= len(member_parts):
            if sender_parts == member_parts[:len(sender_parts)]:
                return m
    sender_parts = normalized_sender.split()
    if len(sender_parts) >= 2:
        reversed_sender = sender_parts[-1] + " " + sender_parts[0]
        for m in members:
            normalized_member = _normalize_name(m.name)
            if reversed_sender == normalized_member:
                return m
            if normalized_member.startswith(reversed_sender):
                return m
    for m in members:
        normalized_member = _normalize_name(m.name)
        member_parts = normalized_member.split()
        for part in sender_parts:
            if len(part) > 2 and part in normalized_member:
                return m
    return None


def match_payments(payments, members, reference_year):
    """Match each payment to a member or family.

    Returns a dict mapping member_id to total amount paid.
    Matching priority:
    1. M### in reference -> direct member match
    2. "Familie" in reference -> family match by name or sender
    3. Individual name match -> member match

    Unmatched payments are silently ignored.
    """
    from kasse.fees import compute_member_fee, compute_family_effective_total

    # Build family lookup
    families = {}
    for m in members:
        if m.family_id:
            if m.family_id not in families:
                families[m.family_id] = []
            families[m.family_id].append(m)

    # Pre-compute individual fees
    member_fees = {}
    for member in members:
        member_fees[member.member_id] = compute_member_fee(member, reference_year)

    # Pre-compute family totals
    family_uncapped_totals = {}
    family_effective_totals = {}
    for family_id, family_members in families.items():
        uncapped_total = sum(member_fees[fm.member_id] for fm in family_members)
        family_uncapped_totals[family_id] = uncapped_total
        family_effective_totals[family_id] = compute_family_effective_total(family_members, reference_year)

    # First pass: identify which families have individual payments from family members
    families_with_individual_payments = set()
    for payment in payments:
        ref_lower = payment.reference.lower()
        if "familie" not in ref_lower:
            member = _find_member_by_name(payment.sender, members)
            if member and member.family_id:
                families_with_individual_payments.add(member.family_id)

    # Second pass: allocate payments
    payments_by_member = {}

    for payment in payments:
        member = _find_member_by_id_reference(payment.reference, members)
        if member:
            payments_by_member[member.member_id] = payments_by_member.get(member.member_id, 0.0) + payment.amount
            continue

        ref_lower = payment.reference.lower()
        if "familie" in ref_lower:
            family_id = _find_family_by_name(payment.reference, members)
            if not family_id:
                family_id = _find_family_by_sender(payment.sender, members)

            if family_id and family_id in families:
                family_members = families[family_id]
                effective_total = family_effective_totals[family_id]
                uncapped_total = family_uncapped_totals[family_id]
                payment_amount = payment.amount

                # Determine denominator for proportional allocation:
                # Use effective_total if:
                # 1. The family has individual payments from family members, OR
                # 2. The payment amount >= effective_total
                # Otherwise use uncapped_total (family_total)
                if family_id in families_with_individual_payments or payment_amount >= effective_total:
                    denominator = effective_total
                else:
                    denominator = uncapped_total

                if denominator > 0:
                    for fm in family_members:
                        individual_fee = member_fees[fm.member_id]
                        share = payment_amount * individual_fee / denominator
                        payments_by_member[fm.member_id] = payments_by_member.get(fm.member_id, 0.0) + share
                continue

        member = _find_member_by_name(payment.sender, members)
        if member:
            payments_by_member[member.member_id] = payments_by_member.get(member.member_id, 0.0) + payment.amount
            continue

    return payments_by_member
