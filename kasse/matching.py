"""Bank payment matching for the Club Fee Management System."""
import re
import unicodedata
from typing import List, Dict, Optional, Tuple
from .models import BankPayment, Member, MemberFee, PaymentMatch


def _normalize(text: str) -> str:
    """Normalize text for matching: lowercase, remove accents, collapse spaces."""
    text = text.lower().strip()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^\w\s]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _parse_name(name: str) -> Tuple[str, str]:
    """Parse a full name into (first_name, last_name)."""
    parts = name.strip().split()
    if len(parts) == 0:
        return ("", "")
    if len(parts) == 1:
        return ("", parts[0])
    first_name = " ".join(parts[:-1])
    last_name = parts[-1]
    return (first_name, last_name)


def _get_titles() -> set:
    """Return a set of common title words to strip."""
    return {"hr", "fr", "herr", "frau", "mr", "mrs", "ms", "dr", "prof", "professor"}


def _strip_titles(name: str) -> str:
    """Remove title words from the beginning of a name."""
    parts = name.lower().split()
    while parts and parts[0] in _get_titles():
        parts.pop(0)
    return " ".join(parts)


def _extract_member_id(reference: str) -> Optional[str]:
    """Extract a member ID (e.g., M005) from reference text."""
    match = re.search(r"\bM\d{3}\b", reference)
    return match.group(0) if match else None


def _extract_family_name(reference: str) -> Optional[str]:
    """Extract family name from reference like 'Familie X' or 'family X'."""
    patterns = [
        r"[Ff]amilie\s+(\w+)",
        r"[Ff]amily\s+(\w+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, reference)
        if match:
            return match.group(1)
    return None


def _find_member_by_id(members: List[Member], member_id: str) -> Optional[Member]:
    """Find a member by their ID."""
    for m in members:
        if m.member_id == member_id:
            return m
    return None


def _find_families_by_name(members: List[Member], family_name: str) -> List[Member]:
    """Find members whose family name matches the given name."""
    normalized_family = _normalize(family_name)
    results = []
    seen_ids = set()
    for m in members:
        if m.family_id:
            for other in members:
                if other.family_id == m.family_id and _normalize(other.name.split()[-1]) == normalized_family:
                    if m.member_id not in seen_ids:
                        results.append(m)
                        seen_ids.add(m.member_id)
                    break
        if _normalize(m.name.split()[-1]) == normalized_family:
            if m.member_id not in seen_ids:
                results.append(m)
                seen_ids.add(m.member_id)
    return results


def _find_best_match(sender: str, reference: str, members: List[Member]) -> List[Tuple[str, float, str]]:
    """Find the best match for a payment sender."""
    candidates = []
    norm_sender = _normalize(sender)

    for member in members:
        norm_name = _normalize(member.name)

        # Exact match after normalization
        if norm_sender == norm_name:
            candidates.append((member.member_id, 1.0, "name_exact"))
            continue

        sender_parts = norm_sender.split()
        member_parts = norm_name.split()

        # Sender is last name only
        if len(sender_parts) == 1 and sender_parts[0] == member_parts[-1]:
            candidates.append((member.member_id, 0.85, "name_fuzzy"))
            continue

        # Sender is first initial + last name
        if len(sender_parts) == 2 and len(sender_parts[0]) == 1:
            if sender_parts[1] == member_parts[-1] and sender_parts[0] == member_parts[0][0]:
                candidates.append((member.member_id, 0.9, "initial_surname"))
                continue

        # Reversed name order
        if len(sender_parts) == 2 and len(member_parts) == 2:
            if sender_parts[0] == member_parts[-1] and sender_parts[1] == member_parts[0]:
                candidates.append((member.member_id, 0.95, "name_fuzzy"))
                continue

        # Title handling
        stripped_sender = _strip_titles(sender)
        norm_stripped = _normalize(stripped_sender)
        if norm_stripped == norm_name:
            candidates.append((member.member_id, 0.9, "name_exact"))
            continue

    candidates.sort(key=lambda x: x[1], reverse=True)
    return candidates


def match_payments(
    payments: List[BankPayment],
    members: List[Member],
    fees: List[MemberFee]
) -> List[PaymentMatch]:
    """Match bank payments to members or families."""
    sorted_payments = sorted(payments, key=lambda p: p.date)
    matches = []

    for payment in sorted_payments:
        reference = payment.reference
        sender = payment.sender

        # Priority 1: Member ID in reference
        member_id = _extract_member_id(reference)
        if member_id:
            member = _find_member_by_id(members, member_id)
            if member:
                matches.append(PaymentMatch(
                    payment=payment,
                    matched_member_ids=[member_id],
                    matched_family_id=member.family_id if member.family_id else None,
                    match_type="member_id",
                    confidence=1.0
                ))
                continue

        # Priority 2: Family name in reference
        family_name = _extract_family_name(reference)
        if family_name:
            family_members = _find_families_by_name(members, family_name)
            if family_members:
                member_ids = [m.member_id for m in family_members]
                family_id = family_members[0].family_id if family_members[0].family_id else None
                matches.append(PaymentMatch(
                    payment=payment,
                    matched_member_ids=member_ids,
                    matched_family_id=family_id,
                    match_type="family_name",
                    confidence=0.9
                ))
                continue

        # Priority 3-6: Sender name matching
        best_matches = _find_best_match(sender, reference, members)
        if best_matches:
            best_id, best_conf, best_type = best_matches[0]
            member = _find_member_by_id(members, best_id)
            if member:
                matches.append(PaymentMatch(
                    payment=payment,
                    matched_member_ids=[best_id],
                    matched_family_id=member.family_id if member.family_id else None,
                    match_type=best_type,
                    confidence=best_conf
                ))
                continue

        # No match found
        matches.append(PaymentMatch(
            payment=payment,
            matched_member_ids=[],
            matched_family_id=None,
            match_type="unmatched",
            confidence=0.0
        ))

    return matches


def apply_matched_payments(
    matches: List[PaymentMatch],
    member_fees: List[MemberFee]
) -> Dict[str, float]:
    """Apply matched payments to member balances."""
    balances = {}
    fee_map = {}
    for fee in member_fees:
        balances[fee.member_id] = fee.effective_fee
        fee_map[fee.member_id] = fee

    for match in matches:
        if match.match_type == "unmatched" or not match.matched_member_ids:
            continue

        amount = match.payment.amount

        if match.matched_family_id and len(match.matched_member_ids) > 1:
            total_fee = sum(fee_map[mid].effective_fee for mid in match.matched_member_ids if mid in fee_map)
            if total_fee > 0:
                for mid in match.matched_member_ids:
                    if mid not in fee_map:
                        continue
                    share = fee_map[mid].effective_fee / total_fee
                    payment_share = amount * share
                    if balances[mid] > 0:
                        payment = min(payment_share, balances[mid])
                        balances[mid] -= payment
                    else:
                        pass
        else:
            for mid in match.matched_member_ids:
                if mid in balances and balances[mid] > 0:
                    payment = min(amount, balances[mid])
                    balances[mid] -= payment

    for mid in balances:
        if balances[mid] < 0:
            balances[mid] = 0.0

    return balances
