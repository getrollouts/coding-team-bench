"""Bank payment matching for the Sports Club Fee Management System."""

import re
import unicodedata
from typing import Optional
from kasse.models import Member, BankPayment, UnmatchedPayment


def extract_member_id(reference: str, sender: str) -> list[str]:
    """Extract member IDs (M\d{3}) from reference and sender fields."""
    ids = []
    for field in [reference, sender]:
        found = re.findall(r"M\d{3}", field)
        ids.extend(found)
    seen = set()
    unique_ids = []
    for id_ in ids:
        if id_ not in seen:
            seen.add(id_)
            unique_ids.append(id_)
    return unique_ids


def normalize_name(name: str) -> str:
    """Normalize a name for matching purposes."""
    if not name:
        return ""
    name = name.strip()
    titles = ["Hr\.", "Herr\.", "Fr\.", "Frau\.", "Dr\.", "Prof\.", "Sr\.", "Jr\."]
    for title in titles:
        name = re.sub(r"\b" + title + r"\s*", "", name, flags=re.IGNORECASE)
    name = name.strip()
    name = unicodedata.normalize("NFKD", name)
    name = "".join(c for c in name if not unicodedata.combining(c))
    name = name.lower().strip()
    return name


def _get_last_name(name: str) -> str:
    """Extract the last name from a full name."""
    parts = name.strip().split()
    if len(parts) >= 2:
        return parts[-1].lower()
    return name.lower()


def _names_match(sender_name: str, member_name: str, reference: str = "") -> bool:
    """Check if a sender name matches a member name with flexibility."""
    sender_norm = normalize_name(sender_name)
    member_norm = normalize_name(member_name)
    if not sender_norm or not member_norm:
        return False
    if sender_norm == member_norm:
        return True
    sender_last = _get_last_name(sender_norm)
    member_last = _get_last_name(member_norm)
    if sender_last == member_last:
        return True
    sender_parts = sender_norm.split()
    member_parts = member_norm.split()
    if len(sender_parts) <= len(member_parts):
        if (len(sender_parts) == 2 and len(member_parts) >= 2 and
                sender_parts[0].rstrip(".") == member_parts[0][0] and
                sender_parts[1] == member_parts[-1]):
            return True
        for i, part in enumerate(sender_parts):
            if part in member_norm:
                remaining_sender = " ".join(sender_parts[:i] + sender_parts[i+1:])
                if remaining_sender in member_norm or remaining_sender == "":
                    return True
    if reference:
        ref_norm = normalize_name(reference)
        if member_norm in ref_norm:
            return True
    return False


def find_member_by_name(members: list[Member], sender: str, reference: str = "") -> list[str]:
    """Find member(s) by matching sender name against member names."""
    matching_ids = []
    for member in members:
        if _names_match(sender, member.name, reference):
            matching_ids.append(member.member_id)
    return matching_ids


def find_family_by_reference(members: list[Member], reference: str) -> list[str]:
    """Find family members by matching family name in reference."""
    if not reference:
        return []
    ref_lower = reference.lower()
    family_name = None
    match = re.search(r"familie\s+(\w+)", ref_lower)
    if match:
        family_name = match.group(1)
    else:
        match = re.search(r"(\w+)\s+familie", ref_lower)
        if match:
            family_name = match.group(1)
    if family_name is None:
        for member in members:
            if member.family_id and member.name.strip():
                last_name = member.name.strip().split()[-1].lower()
                if last_name in ref_lower and len(last_name) > 2:
                    family_name = last_name
                    break
    if family_name is None:
        return []
    matching_ids = []
    for member in members:
        if member.family_id:
            family_last_name = None
            for m in members:
                if m.family_id == member.family_id and m.name.strip():
                    family_last_name = m.name.strip().split()[-1].lower()
                    break
            if family_last_name and family_last_name == family_name:
                matching_ids.append(member.member_id)
    return matching_ids


def match_payment(payment: BankPayment, members: list[Member]) -> BankPayment:
    """Match a single bank payment to member(s) or mark as unmatched."""
    member_ids = extract_member_id(payment.reference, payment.sender)
    if member_ids:
        valid_ids = [mid for mid in member_ids if any(m.member_id == mid for m in members)]
        if valid_ids:
            payment.matched_member_ids = valid_ids
            payment.matched_amount = payment.amount
            return payment
    name_matches = find_member_by_name(members, payment.sender, payment.reference)
    if name_matches:
        if len(name_matches) == 1:
            payment.matched_member_ids = name_matches
            payment.matched_amount = payment.amount
            return payment
        ref_ids = extract_member_id(payment.reference, "")
        if ref_ids:
            valid_ref_ids = [rid for rid in ref_ids if rid in name_matches]
            if valid_ref_ids:
                payment.matched_member_ids = valid_ref_ids
                payment.matched_amount = payment.amount
                return payment
        payment.matched_member_ids = [name_matches[0]]
        payment.matched_amount = payment.amount
        return payment
    family_ids = find_family_by_reference(members, payment.reference)
    if family_ids:
        payment.matched_member_ids = family_ids
        payment.matched_amount = payment.amount
        return payment
    payment.matched_member_ids = None
    payment.matched_amount = 0.0
    return payment


def match_all_payments(payments: list[BankPayment], members: list[Member]) -> tuple[list[BankPayment], list[UnmatchedPayment]]:
    """Match all bank payments to members/families."""
    matched_payments = []
    unmatched_payments = []
    for payment in payments:
        matched_payment = match_payment(payment, members)
        if matched_payment.matched_member_ids is None:
            unmatched_payments.append(UnmatchedPayment(
                date=matched_payment.date,
                amount=matched_payment.amount,
                sender=matched_payment.sender,
                reference=matched_payment.reference
            ))
        matched_payments.append(matched_payment)
    return matched_payments, unmatched_payments


def distribute_family_payment(payment: BankPayment, family_members: list[Member],
                               family_capped_fees: list[float]) -> dict[str, float]:
    """Distribute a family payment proportionally among family members."""
    total_capped = sum(family_capped_fees)
    if total_capped == 0:
        return {m.member_id: 0.0 for m in family_members}
    distribution = {}
    for i, member in enumerate(family_members):
        proportion = family_capped_fees[i] / total_capped
        distributed = payment.amount * proportion
        distribution[member.member_id] = distributed
    return distribution
