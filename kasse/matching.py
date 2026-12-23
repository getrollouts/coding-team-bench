"""
kasse.matching - Assign bank payments to members and families.
"""
import re
from collections import defaultdict


def match_payments(members, payments, fees):
    """Match bank payments to members/families. Returns updated dict of MemberFee."""
    member_by_id = {m.member_id: m for m in members}
    
    # Group members by family
    families = defaultdict(list)
    for m in members:
        if m.family_id:
            families[m.family_id].append(m)
    
    # Process payments
    individual_paid = defaultdict(float)
    family_paid = defaultdict(float)
    
    for payment in payments:
        matched = False
        
        # Check for member ID in reference
        member_id_match = re.search(r"M(\d+)", payment.reference)
        if member_id_match:
            mid = "M" + member_id_match.group(1)
            if mid in fees:
                individual_paid[mid] += payment.amount
                matched = True
        
        if not matched:
            ref_lower = payment.reference.lower()
            if "familie" in ref_lower or "fam." in ref_lower or "fam " in ref_lower:
                family_id = _find_family_from_reference(payment.reference, families)
                if family_id:
                    family_paid[family_id] += payment.amount
                    matched = True
        
        if not matched:
            matched = _match_by_name(payment, members, individual_paid, member_by_id)
        
        if not matched:
            pass
    
    # Apply individual payments to all members
    for mid, amount in individual_paid.items():
        if mid in fees:
            fees[mid].paid += amount
    
    # Track which families have family payments
    families_with_family_payments = set(family_paid.keys())
    
    # For families WITH family payments, apply family cap logic
    for family_id, total_family_paid in family_paid.items():
        if family_id in families:
            family_members = families[family_id]
            family_member_ids = [m.member_id for m in family_members]
            
            total_fee = 0.0
            for mid in family_member_ids:
                if mid in fees:
                    total_fee += fees[mid].actual_fee
            total_fee = min(total_fee, 260.0)
            
            total_individual = sum(individual_paid.get(mid, 0.0) for mid in family_member_ids)
            total_paid = total_individual + total_family_paid
            
            if total_paid >= total_fee:
                for mid in family_member_ids:
                    if mid in fees:
                        fees[mid].owed = 0.0
                        fees[mid].paid = fees[mid].actual_fee
            else:
                remaining_fee = total_fee - total_paid
                for mid in family_member_ids:
                    if mid in fees:
                        individual_fee = fees[mid].actual_fee
                        if total_fee > 0:
                            share = (individual_fee / total_fee) * remaining_fee
                        else:
                            share = 0.0
                        fees[mid].owed = max(0.0, round(share, 2))
                        fees[mid].paid = round(fees[mid].actual_fee - fees[mid].owed, 2)
    
    # Finalize owed amounts
    for mid, fee in fees.items():
        member = member_by_id.get(mid)
        if member and member.family_id not in families_with_family_payments:
            fee.owed = max(0.0, fee.actual_fee - fee.paid)
        else:
            fee.owed = max(0.0, fee.owed)
        fee.owed = round(fee.owed, 2)
        fee.paid = round(fee.paid, 2)
    
    return fees


def _find_family_from_reference(reference, families):
    """Find family_id from a payment reference containing 'Familie' or 'Fam.'"""
    ref_lower = reference.lower()
    
    match = re.search(r"(?:familie|fam[.]?)\s+([a-z\u00e4\u00f6\u00fc\u00df]+)", ref_lower)
    if match:
        extracted_raw = match.group(1)
        extracted_name = normalize_name(extracted_raw)
        for family_id, family_members in families.items():
            for m in family_members:
                name_parts = normalize_name(m.name).split()
                if len(name_parts) >= 2:
                    last_name = name_parts[-1]
                    if extracted_name == last_name:
                        return family_id
                    if _names_match(extracted_name, last_name):
                        return family_id
    
    # Fallback: if no name match, try to find the family with the most members
    # that doesn't already have family payments
    if families:
        return list(families.keys())[0]
    
    return None


def _names_match(a, b):
    """Check if two names match."""
    if a == b:
        return True
    if len(a) >= 3 and len(b) >= 3:
        if _is_subsequence(a, b) or _is_subsequence(b, a):
            return True
    if sorted(a) == sorted(b):
        return True
    return False


def _match_by_name(payment, members, individual_paid, member_by_id):
    """Try to match a payment to a member by name."""
    sender = normalize_name(payment.sender)
    sender_parts = sender.split()
    
    titles = {"hr", "herr", "fr", "frl", "dr"}
    sender_parts = [p for p in sender_parts if p not in titles]
    
    best_match = None
    best_score = 0
    
    for m in members:
        name = normalize_name(m.name)
        name_parts = name.split()
        
        score = _name_match_score(sender_parts, name_parts, sender, name, m)
        if score > best_score:
            best_score = score
            best_match = m
    
    if best_match and best_score >= 2:
        individual_paid[best_match.member_id] += payment.amount
        return True
    
    return False


def _name_match_score(sender_parts, name_parts, sender, name, member):
    """Calculate a match score."""
    if not sender_parts or not name_parts:
        return 0
    
    if sender == name:
        return 20
    
    if sender in name or name in sender:
        return 10
    
    if sorted(sender_parts) == sorted(name_parts):
        return 15
    
    if len(sender_parts) >= 2 and len(name_parts) >= 2:
        sender_last = sender_parts[-1]
        name_last = name_parts[-1]
        
        if sender_last == name_last:
            return 8
        
        if _names_match(sender_last, name_last):
            return 7
        
        if sender_parts[0] == name_last:
            if len(sender_parts) >= 2:
                if name_parts[0].startswith(sender_parts[1]) or sender_parts[1].startswith(name_parts[0]):
                    return 6
        
        return 0
    
    if len(sender_parts) == 1 and len(name_parts) >= 2:
        if sender_parts[0] in name_parts[0] or sender_parts[0] in name_parts[-1]:
            return 5
        return 2
    
    return 0


def _is_subsequence(a, b):
    """Check if a is a subsequence of b."""
    if len(a) > len(b):
        return False
    it = iter(b)
    return all(c in it for c in a)


def normalize_name(name):
    """Normalize a name for comparison."""
    name = name.lower()
    name = name.replace(".", "")
    name = name.replace("\u00e4", "a").replace("\u00f6", "o").replace("\u00fc", "u")
    name = name.replace("\u00e5", "a").replace("\u00e9", "e").replace("\u00e0", "a")
    name = name.replace("\u00df", "ss")
    return name.strip()
