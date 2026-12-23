"""Payment matching: assign bank payments to members or families."""
import re
import difflib
from typing import List, Optional

from kasse.models import Payment, MatchedPayment, Member, UnmatchedPayment


def normalize_name(name: str) -> str:
    """Normalize a name for matching: lowercase, remove umlauts, remove periods.

    Umlaut mapping: ae, oe, ue, ss
    """
    name = name.lower().strip()
    name = name.replace('ae', 'a').replace('oe', 'o').replace('ue', 'u')
    name = name.replace('ss', 's')
    name = name.replace('.', '').replace(',', '')
    return name


def fuzzy_match(sender: str, candidates: List[str],
                threshold: float = 0.85) -> Optional[str]:
    """Find the best matching candidate using character similarity.

    Returns the matching candidate name or None.
    """
    sender_norm = normalize_name(sender)
    best_match = None
    best_ratio = 0.0
    for c in candidates:
        c_norm = normalize_name(c)
        ratio = difflib.SequenceMatcher(None, sender_norm, c_norm).ratio()
        if ratio > best_ratio:
            best_ratio = ratio
            best_match = c
    if best_ratio >= threshold:
        return best_match
    return None


def match_payments(payments: List[Payment], members: List[Member]) -> List[MatchedPayment]:
    """Match bank payments to members or families.

    Matching priority:
    1. Family payments: reference contains "Familie" or "Fam."
    2. Member ID in reference: pattern M followed by digits
    3. Sender name matching: fuzzy match against member names
    4. Unassignable: nothing matched

    Returns list of MatchedPayment (some with member_id=None for unmatched).
    """
    results = []
    member_by_id = {m.member_id: m for m in members}
    members_by_family: dict = {}
    for m in members:
        if m.family_id:
            members_by_family.setdefault(m.family_id, []).append(m)

    member_names = [m.name for m in members]

    for payment in payments:
        ref_lower = payment.reference.lower()
        matched = False

        # 1. Family payment detection
        family_match = re.search(
            r'(?:familie|fam\.)\s+([a-z\u00e4\u00f6\u00fc\u00df\w]+)',
            ref_lower
        )
        if family_match:
            family_name = family_match.group(1)
            for fid, fmembers in members_by_family.items():
                first_member = fmembers[0]
                if normalize_name(first_member.last_name()) == normalize_name(family_name):
                    results.append(MatchedPayment(
                        payment=payment, member_id=None, family_id=fid
                    ))
                    matched = True
                    break

        if matched:
            continue

        # 2. Member ID in reference
        id_match = re.search(r'M(\d+)', payment.reference)
        if id_match:
            mid = 'M' + id_match.group(1)
            if mid in member_by_id:
                results.append(MatchedPayment(
                    payment=payment, member_id=mid, family_id=None
                ))
                matched = True
                continue

        # 3. Sender name matching
        sender = payment.sender
        sender_norm = normalize_name(sender)
        
        # Try exact match (both orders)
        for m in members:
            m_norm = normalize_name(m.name)
            if sender_norm == m_norm:
                results.append(MatchedPayment(
                    payment=payment, member_id=m.member_id, family_id=None
                ))
                matched = True
                break

        if matched:
            continue

        # Try name order reversal
        parts = sender_norm.split()
        if len(parts) >= 2:
            reversed_name = ' '.join(reversed(parts))
            for m in members:
                m_norm = normalize_name(m.name)
                if reversed_name == m_norm:
                    results.append(MatchedPayment(
                        payment=payment, member_id=m.member_id, family_id=None
                    ))
                    matched = True
                    break

        if matched:
            continue

        # Try initials match
        parts = sender_norm.split()
        if len(parts) >= 2:
            if len(parts[0]) <= 2 and len(parts[1]) > 2:
                # First name is initial, match last name
                for m in members:
                    if normalize_name(m.last_name()) == parts[1]:
                        results.append(MatchedPayment(
                            payment=payment, member_id=m.member_id,
                            family_id=None
                        ))
                        matched = True
                        break

        if matched:
            continue

        # 4. Fuzzy match on last name
        parts = sender_norm.split()
        if len(parts) >= 1:
            last_part = parts[-1] if len(parts) > 1 else parts[0]
            if len(last_part) > 2:
                candidates = [m.last_name() for m in members]
                best = fuzzy_match(last_part, candidates, 0.85)
                if best:
                    for m in members:
                        if normalize_name(m.last_name()) == normalize_name(best):
                            results.append(MatchedPayment(
                                payment=payment, member_id=m.member_id,
                                family_id=None
                            ))
                            matched = True
                            break

        if not matched:
            results.append(MatchedPayment(
                payment=payment, member_id=None, family_id=None
            ))

    return results
