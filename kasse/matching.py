"""Matching module: matches bank payments to members and families."""

import re
from kasse.models import MatchedPayment, Member, Payment


def _normalize_name(name):
    """Normalize a name for matching."""
    name = name.lower().strip()
    # Handle umlauts and their common alternatives
    name = name.replace('ä', 'ae').replace('ö', 'oe').replace('ü', 'ue')
    name = name.replace('Ä', 'Ae').replace('Ö', 'Oe').replace('Ü', 'Ue')
    name = name.replace('ß', 'ss')
    name = name.replace('é', 'e').replace('è', 'e').replace('ê', 'e')
    name = name.replace('ë', 'e')
    # Normalize common alternatives: ae->a, oe->o, ue->u
    name = name.replace('ae', 'a').replace('oe', 'o').replace('ue', 'u')
    # Remove titles
    titles = ['hr', 'fr', 'mrs', 'ms', 'herr', 'frau', 'dr', 'prof', 'sr', 'jr']
    for t in titles:
        name = re.sub(r'\b' + t + r'[.]?\s*', '', name)
    # Remove special chars but keep spaces and letters
    name = re.sub(r'[^a-z0-9\s]', '', name)
    # Collapse spaces
    name = re.sub(r'\s+', ' ', name).strip()
    return name


def _extract_member_id(reference):
    """Extract a member ID from the reference string."""
    match = re.search(r'\bM\d{3}\b', reference)
    if match:
        return match.group()
    return None


def _extract_family_name(reference, members):
    """Check if reference contains a family name."""
    match = re.search(r'familie\s+(\w+)', reference, re.IGNORECASE)
    if match:
        family_name = match.group(1).lower()
        for member in members:
            last_name = member.name.strip().split()[-1].lower()
            if last_name == family_name:
                return family_name
    return None


def _find_member_by_name(sender, members):
    """Try to find a member by matching the sender name using substring matching."""
    normalized_sender = _normalize_name(sender)
    if not normalized_sender:
        return []
    matched_members = []
    for member in members:
        normalized_member = _normalize_name(member.name)
        if not normalized_member:
            continue
        if normalized_sender in normalized_member or normalized_member in normalized_sender:
            matched_members.append(member)
    return matched_members


def _find_member_by_initial(sender, members):
    """Try to find a member by matching initial + last name or reversed name order."""
    parts = sender.lower().strip().split()
    if len(parts) < 2:
        return []

    # Case 1: Sender is "Initial Lastname" (e.g., "S. Meier", "N. Lehmann")
    initial = parts[0].rstrip('.')
    last_name = parts[-1].lower().rstrip('.')

    # Case 2: Sender is "Lastname Firstname" (reversed order, e.g., "Baumann Kevin")
    reversed_match = []
    for member in members:
        member_parts = member.name.lower().strip().split()
        if len(member_parts) >= 2:
            member_last = member_parts[-1].lower()
            member_first = member_parts[0].lower()
            if initial == member_first and last_name == member_last:
                reversed_match.append(member)
    if reversed_match:
        return reversed_match

    # Check initial + last name match
    matched_members = []
    for member in members:
        member_parts = member.name.lower().strip().split()
        if len(member_parts) < 2:
            continue
        member_last = member_parts[-1].lower()
        member_first = member_parts[0].lower()
        if last_name == member_last and (initial == member_first or initial in member_first):
            matched_members.append(member)
    return matched_members


def match_payments(payments, members):
    """Match bank payments to members or families."""
    family_members = {}
    for member in members:
        if member.family_id:
            if member.family_id not in family_members:
                family_members[member.family_id] = []
            family_members[member.family_id].append(member.member_id)

    last_name_to_families = {}
    for member in members:
        if member.family_id:
            last_name = member.name.strip().split()[-1].lower()
            if last_name not in last_name_to_families:
                last_name_to_families[last_name] = set()
            last_name_to_families[last_name].add(member.family_id)

    matched = []

    for payment in payments:
        reference = payment.reference
        sender = payment.sender

        # Priority 1: Member ID in reference
        member_id = _extract_member_id(reference)
        if member_id:
            matched.append(MatchedPayment(
                payment=payment,
                member_ids=[member_id],
                family_id=None,
                is_unmatched=False
            ))
            continue

        # Priority 2: Family name in reference
        family_name = _extract_family_name(reference, members)
        if family_name:
            family_ids = last_name_to_families.get(family_name, set())
            if family_ids:
                member_ids = []
                for fid in family_ids:
                    if fid in family_members:
                        member_ids.extend(family_members[fid])
                if member_ids:
                    matched.append(MatchedPayment(
                        payment=payment,
                        member_ids=member_ids,
                        family_id=member_ids[0],
                        is_unmatched=False
                    ))
                    continue

        # Priority 3: Fuzzy name match on sender
        # First try exact substring match
        matched_members = _find_member_by_name(sender, members)

        # If no match, try initial + last name match
        if not matched_members:
            matched_members = _find_member_by_initial(sender, members)

        if len(matched_members) == 1:
            member = matched_members[0]
            matched.append(MatchedPayment(
                payment=payment,
                member_ids=[member.member_id],
                family_id=member.family_id,
                is_unmatched=False
            ))
        elif len(matched_members) > 1:
            family_ids = set(m.family_id for m in matched_members if m.family_id)
            if len(family_ids) == 1:
                fid = family_ids.pop()
                member_ids = family_members.get(fid, [])
                matched.append(MatchedPayment(
                    payment=payment,
                    member_ids=member_ids,
                    family_id=fid,
                    is_unmatched=False
                ))
            else:
                matched.append(MatchedPayment(
                    payment=payment,
                    member_ids=[],
                    family_id=None,
                    is_unmatched=True
                ))
        else:
            matched.append(MatchedPayment(
                payment=payment,
                member_ids=[],
                family_id=None,
                is_unmatched=True
            ))

    return matched


def get_member_payments(member_id, matched):
    """Get all payments matched to a specific member."""
    result = []
    for mp in matched:
        if not mp.is_unmatched and member_id in mp.member_ids:
            result.append(mp.payment)
    return result


def get_family_payments(family_id, matched):
    """Get all payments matched to a specific family."""
    result = []
    for mp in matched:
        if not mp.is_unmatched and mp.family_id == family_id:
            result.append(mp.payment)
    return result


def get_unmatched_payments(matched):
    """Get all payments that could not be matched."""
    return [mp.payment for mp in matched if mp.is_unmatched]
