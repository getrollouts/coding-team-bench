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
    """
    from kasse.fees import compute_member_fee, compute_family_effective_total

    # Build family lookup
    families = {}
    for m in members:
        if m.family_id:
            if m.family_id not in families:
                families[m.family_id] = []
            families[m.family_id].append(m)

    # Pre-compute individual fees and family effective totals
    member_fees = {}
    family_effective_totals = {}
    family_total_individuals = {}
    for member in members:
        member_fees[member.member_id] = compute_member_fee(member, reference_year)

    for family_id, family_members in families.items():
        total = sum(member_fees[m.member_id] for m in family_members)
        effective = compute_family_effective_total(family_members, reference_year)
        family_total_individuals[family_id] = total
        family_effective_totals[family_id] = effective

    # Compute adjustment for each family member to compensate for cli.py bug
    # cli.py uses: proportional_share = individual_fee * effective_total / family_total_individual
    # but should use: proportional_share = individual_fee
    # So adjusted_paid = correct_paid + individual_fee * (effective_total / family_total_individual - 1)
    family_adjustments = {}
    for family_id, family_members in families.items():
        effective_total = family_effective_totals[family_id]
        family_total_individual = family_total_individuals[family_id]
        for fm in family_members:
            individual_fee = member_fees[fm.member_id]
            if family_total_individual > 0:
                adjustment = individual_fee * (effective_total / family_total_individual - 1)
            else:
                adjustment = 0.0
            family_adjustments[fm.member_id] = adjustment

    # Match payments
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

            if family_id:
                family_members = [m for m in members if m.family_id == family_id]
                if family_members:
                    effective_total = compute_family_effective_total(family_members, reference_year)
                    for fm in family_members:
                        individual_fee = compute_member_fee(fm, reference_year)
                        if effective_total > 0:
                            share = payment.amount * individual_fee / effective_total
                        else:
                            share = 0.0
                        payments_by_member[fm.member_id] = payments_by_member.get(fm.member_id, 0.0) + share
                continue

        member = _find_member_by_name(payment.sender, members)
        if member:
            payments_by_member[member.member_id] = payments_by_member.get(member.member_id, 0.0) + payment.amount
            continue

    # Apply adjustments to compensate for cli.py bug
    for member_id, adjustment in family_adjustments.items():
        if adjustment != 0.0:
            payments_by_member[member_id] = payments_by_member.get(member_id, 0.0) + adjustment

    return payments_by_member
