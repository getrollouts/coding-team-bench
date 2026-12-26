#!/usr/bin/env python3
"""T06: Payment matching: R-40 to R-45 member identification.

Implements:
- R-39: Donation detection (before R-40)
- R-40: Member number matching
- R-41: Family matching
- R-42: IBAN matching
- R-43: Name matching
- R-44: Unmatched
- R-45: Several members
"""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict

from club_admin.datatypes import BankLine, Member, Allocation


def _normalise(text: str) -> str:
    """Normalise a string per R-11 for name comparisons."""
    if not text:
        return ""
    s = str(text).lower()
    # Expand umlauts
    s = s.replace("\u00e4", "ae").replace("\u00f6", "oe").replace("\u00fc", "ue")
    s = s.replace("\u00df", "ss")
    # Remove accents
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    # Replace non a-z with space
    s = re.sub(r"[^a-z]", " ", s)
    # Collapse spaces, strip
    s = re.sub(r" +", " ", s).strip()
    return s


def _levenshtein(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return _levenshtein(s2, s1)
    if s2 == "":
        return len(s1)
    prev_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]


def _is_donation(reference: str, sender: str) -> bool:
    """R-39: Check if a received payment is a donation.
    
    A received payment (amount > 0) is a donation if its normalised reference
    or normalised sender (R-11) contains the word "spende" or "donation".
    """
    words_to_check = {"spende", "donation"}
    
    # Check normalised reference
    if reference:
        norm_ref = _normalise(reference)
        norm_words = set(norm_ref.split())
        if norm_words & words_to_check:
            return True
    
    # Check normalised sender
    if sender:
        norm_sender = _normalise(sender)
        norm_words = set(norm_sender.split())
        if norm_words & words_to_check:
            return True
    
    return False


def _find_member_ids_in_reference(reference: str, all_member_ids: list[str]) -> list[str]:
    """R-40: Find member ids in reference (case-insensitive, with space/dash variants).

    A member id like M0042 can appear as M0042, M 0042, M-0042, m0042, m 0042, m-0042
    It must not be part of a longer word or number.

    Returns list of member_ids found (preserving order of first appearance).
    """
    if not reference:
        return []

    found_ids = []
    seen = set()

    for mid in all_member_ids:
        # mid is like "M0042"
        # Extract the digits part
        digits = mid[1:]  # e.g., "0042"

        # Build pattern: (?<![a-zA-Z0-9])m[ -]?digits(?![a-zA-Z0-9])
        pattern = r"(?<![a-zA-Z0-9])m[ -]?" + re.escape(digits) + r"(?![a-zA-Z0-9])"

        match = re.search(pattern, reference, re.IGNORECASE)
        if match:
            if mid not in seen:
                seen.add(mid)
                found_ids.append(mid)

    return found_ids


def _match_r40(reference: str, members: list[Member]) -> list[Member]:
    """R-40: Reference contains exactly one member id.

    Returns list of matching members (0, 1, or more).
    """
    all_member_ids = [m.member_id for m in members]
    found_ids = _find_member_ids_in_reference(reference, all_member_ids)

    if len(found_ids) == 1:
        mid = found_ids[0]
        for m in members:
            if m.member_id == mid:
                return [m]

    return []


def _find_r45_members(reference: str, members: list[Member]) -> list[Member]:
    """R-45: Several member ids in reference.

    Returns list of matching members when multiple ids found.
    Members are returned in the order they first appear in the reference.
    Returns empty list if fewer than 2 member IDs found.
    """
    all_member_ids = [m.member_id for m in members]
    found_ids = _find_member_ids_in_reference(reference, all_member_ids)

    if len(found_ids) >= 2:
        # Find positions of each member id in the reference
        positions = []
        for mid in found_ids:
            digits = mid[1:]
            pattern = r"(?<![a-zA-Z0-9])m[ -]?" + re.escape(digits) + r"(?![a-zA-Z0-9])"
            match = re.search(pattern, reference, re.IGNORECASE)
            if match:
                positions.append((match.start(), mid))

        # Sort by position in reference
        positions.sort(key=lambda x: x[0])
        ordered_ids = [mid for _, mid in positions]

        # Return actual member objects in order
        members_by_id = {m.member_id: m for m in members}
        return [members_by_id[mid] for mid in ordered_ids if mid in members_by_id]

    return []


def _match_r41(reference: str, sender: str, members: list[Member]) -> list[Member]:
    """R-41: Normalised reference or sender contains familie/family/fam followed by
    a word matching normalised last_name of a member with a family_id.

    If exactly one family has that last name, match that family.
    If several, use R-42/R-43 on sender to disambiguate.

    Returns list of matching members.
    """
    if not reference and not sender:
        return []

    # Find all members with family_id
    members_with_family = [m for m in members if m.family_id]
    if not members_with_family:
        return []

    # Build a mapping from normalised last_name -> set of family_ids
    last_name_families = defaultdict(set)
    for m in members_with_family:
        norm_last = _normalise(m.last_name)
        if norm_last:
            last_name_families[norm_last].add(m.family_id)

    # Search in reference and sender
    texts_to_search = []
    if reference:
        texts_to_search.append(_normalise(reference))
    if sender:
        texts_to_search.append(_normalise(sender))

    # Look for familie/family/fam followed by a word matching normalised last_name
    family_pattern = re.compile(r"\b(familie|family|fam)\s+(\S+)")

    matched_members = []
    matched_families = set()

    for text in texts_to_search:
        for match in family_pattern.finditer(text):
            family_word = match.group(1).lower()  # 'familie', 'family', or 'fam'
            last_word = match.group(2)  # the word after

            # The last_word should match a normalised last_name
            norm_last = _normalise(last_word)

            if norm_last in last_name_families:
                # Find which families have this last name
                families_with_name = last_name_families[norm_last]

                if len(families_with_name) == 1:
                    # Only one family has this last name
                    family_id = list(families_with_name)[0]
                    for m in members_with_family:
                        if m.family_id == family_id:
                            if m.member_id not in [mm.member_id for mm in matched_members]:
                                matched_members.append(m)
                                matched_families.add(family_id)
                else:
                    # Several families have that last name
                    # Mark these families as needing disambiguation
                    for fam_id in families_with_name:
                        matched_families.add(fam_id)

    # If we have exactly one family matched, return all members of that family
    if len(matched_families) == 1:
        family_id = list(matched_families)[0]
        result = [m for m in members_with_family if m.family_id == family_id]
        return result

    # If several families, need to disambiguate with R-42/R-43 on sender
    if len(matched_families) > 1 and sender:
        # Try R-42 first: sender_iban matches exactly one member
        # We need to pass sender_iban, but we don't have it here
        # In the full match_payments function, we'll handle this
        # For now, return empty to let the caller try R-42/R-43
        pass

    return matched_members


def _match_r42_with_sender_iban(sender_iban: str, members: list[Member]) -> list[Member]:
    """R-42: sender_iban matches exactly one member iban.

    sender_iban: spaces removed, upper case
    member iban: as stored
    """
    if not sender_iban:
        return []

    normalised_sender_iban = sender_iban.replace(" ", "").upper()

    matching = []
    for m in members:
        if m.iban and isinstance(m.iban, str):
            normalised_member_iban = m.iban.replace(" ", "").upper()
            if normalised_sender_iban == normalised_member_iban:
                matching.append(m)

    if len(matching) == 1:
        return matching

    return []


def _match_r43(reference: str, sender: str, members: list[Member]) -> list[Member]:
    """R-43: Exactly one member whose normalised "first_name last_name" or
    "last_name first_name" has Levenshtein distance <= 2 to a sequence of the
    same number of consecutive words in normalised reference or sender.

    Only applied to sender for R-41 disambiguation.
    """
    if not reference and not sender:
        return []

    texts_to_search = []
    if reference:
        texts_to_search.append(_normalise(reference))
    if sender:
        texts_to_search.append(_normalise(sender))

    if not texts_to_search:
        return []

    candidates = []

    for m in members:
        norm_first = _normalise(m.first_name)
        norm_last = _normalise(m.last_name)

        if not norm_first or not norm_last:
            continue

        # Build name variants
        name_variants = []
        if norm_first and norm_last:
            name_variants.append(f"{norm_first} {norm_last}")
            name_variants.append(f"{norm_last} {norm_first}")

        for name_variant in name_variants:
            name_words = name_variant.split()
            n_words = len(name_words)

            if n_words == 0:
                continue

            # Check all texts for a sequence of same number of consecutive words
            for text in texts_to_search:
                text_words = text.split()

                # Check all windows of size n_words
                for i in range(len(text_words) - n_words + 1):
                    window = " ".join(text_words[i:i + n_words])
                    dist = _levenshtein(name_variant, window)
                    if dist <= 2:
                        candidates.append(m)
                        break

                if m in candidates:
                    break

            if m in candidates:
                break

    if len(candidates) == 1:
        return candidates

    return []


def _match_r41_with_sender_iban(reference: str, sender: str, sender_iban: str,
                                  members: list[Member]) -> list[Member]:
    """R-41 with disambiguation using R-42/R-43 on sender."""
    if not reference and not sender:
        return []

    # Find all members with family_id
    members_with_family = [m for m in members if m.family_id]
    if not members_with_family:
        return []

    # Build a mapping from normalised last_name -> set of family_ids
    last_name_families = defaultdict(set)
    for m in members_with_family:
        norm_last = _normalise(m.last_name)
        if norm_last:
            last_name_families[norm_last].add(m.family_id)

    # Search in reference and sender
    texts_to_search = []
    if reference:
        texts_to_search.append(_normalise(reference))
    if sender:
        texts_to_search.append(_normalise(sender))

    family_pattern = re.compile(r"\b(familie|family|fam)\s+(\S+)")

    matched_families = set()

    for text in texts_to_search:
        for match in family_pattern.finditer(text):
            last_word = match.group(2)
            norm_last = _normalise(last_word)

            if norm_last in last_name_families:
                families_with_name = last_name_families[norm_last]
                for fam_id in families_with_name:
                    matched_families.add(fam_id)

    if len(matched_families) == 1:
        family_id = list(matched_families)[0]
        return [m for m in members_with_family if m.family_id == family_id]

    if len(matched_families) > 1 and sender:
        # Try R-42: sender_iban matches exactly one member
        if sender_iban:
            normalised_sender_iban = sender_iban.replace(" ", "").upper()
            for m in members_with_family:
                if m.iban and m.family_id in matched_families:
                    normalised_member_iban = m.iban.replace(" ", "").upper()
                    if normalised_sender_iban == normalised_member_iban:
                        # Check if exactly one member
                        ibans = [mm.iban.replace(" ", "").upper() for mm in members_with_family
                                 if mm.iban and mm.iban.replace(" ", "").upper() == normalised_sender_iban]
                        if len(ibans) == 1:
                            # Return ALL members of the matched member's family
                            return [mm for mm in members_with_family if mm.family_id == m.family_id]

        # Try R-43 on sender only
        r43_matches = _match_r43("", sender, [m for m in members_with_family if m.family_id in matched_families])
        if r43_matches and len(r43_matches) == 1:
            # Return ALL members of the matched member's family
            return [mm for mm in members_with_family if mm.family_id == r43_matches[0].family_id]

    return []


def _allocate_payment(line, member, allocations, open_items_by_member, rule):
    """Allocate a payment to a member's open items per R-46."""
    amount = line.amount
    remaining = amount

    items = open_items_by_member.get(member.member_id, [])

    for item in items:
        if remaining <= 0:
            break
        if item.amount_open <= 0:
            continue

        pay_amount = min(remaining, item.amount_open)

        allocations.append({
            "booking_id": line.booking_id,
            "date": line.date,
            "member_id": member.member_id,
            "rule": rule,
            "item_year": item.year,
            "item_kind": item.kind,
            "amount": pay_amount,
        })

        # Update amount_open in-place
        item.amount_open = round(item.amount_open - pay_amount, 2)
        remaining -= pay_amount

    # If there's remaining amount, it becomes a credit
    if remaining > 0:
        allocations.append({
            "booking_id": line.booking_id,
            "date": line.date,
            "member_id": member.member_id,
            "rule": rule,
            "item_year": int(line.date[:4]) if len(line.date) >= 4 else 2026,
            "item_kind": "credit",
            "amount": remaining,
        })


def _allocate_family_payment(line, members, allocations, open_items_by_member, year):
    """Allocate a family payment per R-46.
    
    A family payment pays the open items of all family members,
    member by member in member_id order, each in the order R-30.
    Money left over becomes a credit (of the family member with the lowest member_id).
    """
    amount = line.amount
    remaining = amount
    
    # Sort members by member_id (ascending)
    sorted_members = sorted(members, key=lambda m: m.member_id)
    
    for member in sorted_members:
        if remaining <= 0:
            break
        
        items = open_items_by_member.get(member.member_id, [])

        for item in items:
            if remaining <= 0:
                break
            if item.amount_open <= 0:
                continue

            pay_amount = min(remaining, item.amount_open)

            allocations.append({
                "booking_id": line.booking_id,
                "date": line.date,
                "member_id": member.member_id,
                "rule": "R-41",
                "item_year": item.year,
                "item_kind": item.kind,
                "amount": pay_amount,
            })

            # Update amount_open in-place
            item.amount_open = round(item.amount_open - pay_amount, 2)
            remaining -= pay_amount

    # If there's remaining amount, it becomes a credit for the lowest member_id
    if remaining > 0 and sorted_members:
        lowest_member = sorted_members[0]
        allocations.append({
            "booking_id": line.booking_id,
            "date": line.date,
            "member_id": lowest_member.member_id,
            "rule": "R-41",
            "item_year": year,
            "item_kind": "credit",
            "amount": remaining,
        })


def _allocate_r45(line, members, allocations, open_items_by_member):
    """R-45: Allocate proportionally among several members."""
    amount = line.amount
    remaining = amount

    for member in members:
        if remaining <= 0:
            break

        items = open_items_by_member.get(member.member_id, [])

        for item in items:
            if remaining <= 0:
                break
            if item.amount_open <= 0:
                continue

            pay_amount = min(remaining, item.amount_open)

            allocations.append({
                "booking_id": line.booking_id,
                "date": line.date,
                "member_id": member.member_id,
                "rule": "R-45",
                "item_year": item.year,
                "item_kind": item.kind,
                "amount": pay_amount,
            })

            # Update amount_open in-place
            item.amount_open = round(item.amount_open - pay_amount, 2)
            remaining -= pay_amount

    # Any rest goes to the last member as credit
    if remaining > 0 and members:
        last_member = members[-1]
        allocations.append({
            "booking_id": line.booking_id,
            "date": line.date,
            "member_id": last_member.member_id,
            "rule": "R-45",
            "item_year": int(line.date[:4]) if len(line.date) >= 4 else 2026,
            "item_kind": "credit",
            "amount": remaining,
        })


def _handle_return(line, bank_lines, allocations, open_items_by_member, config, unmatched, donations=None):
    """Handle a return (R-48) - just mark for payments.py to process.
    
    Returns are handled by the payments module which has access to open_items.
    For donations, the donation is removed and no return fee is charged.
    """
    # Check if reference contains RETURN followed by a booking_id
    reference = line.reference or ""

    match = re.search(r"RETURN\s+(\S+)", reference)
    if not match:
        # Try without space
        match = re.search(r"RETURN(\S+)", reference)

    if not match:
        return

    returned_booking_id = match.group(1).strip()

    # Check if it's a donation return first
    if donations is not None:
        donation_found = None
        for d in donations:
            if d["booking_id"] == returned_booking_id:
                donation_found = d
                break
        if donation_found is not None:
            # Mark for donation return processing in payments.py
            config.setdefault("_returns", []).append({
                "return_line": line,
                "returned_booking_id": returned_booking_id,
                "returned_allocations": [],
                "member_ids": set(),
                "lowest_member_id": "",
                "is_donation": True,
            })
            return

    # Find the returned payment
    returned_line = None
    for bl in bank_lines:
        if bl.booking_id == returned_booking_id:
            returned_line = bl
            break

    if returned_line is None:
        # Unknown return
        unmatched.append({
            "booking_id": line.booking_id,
            "date": line.date,
            "amount": line.amount,
            "sender": line.sender or "",
            "reference": reference,
            "reason": "unknown_return",
        })
        return

    # Find allocations for the returned booking_id
    returned_allocations = [a for a in allocations if a["booking_id"] == returned_booking_id]

    if not returned_allocations:
        # The returned payment was unmatched - mark it
        for a in allocations:
            if a["booking_id"] == returned_booking_id:
                a["_is_unmatched"] = True
        return

    # Mark the allocations as returned - payments.py will handle the undo
    for a in returned_allocations:
        a["_returned"] = True
        a["_returned_booking_id"] = returned_booking_id
    
    # Store return info for payments.py
    member_ids = set(a["member_id"] for a in returned_allocations)
    if member_ids:
        lowest_member_id = min(member_ids)
        # Store for payments.py to create return_fee
        config.setdefault("_returns", []).append({
            "return_line": line,
            "returned_booking_id": returned_booking_id,
            "returned_allocations": returned_allocations,
            "member_ids": member_ids,
            "lowest_member_id": lowest_member_id,
        })


def match_payments(data: dict) -> dict:
    """Match bank lines to members per R-39 to R-45.

    R-39: Before any matching, check if a received payment (amount > 0) is a donation.
    A donation is a payment whose normalised reference or normalised sender (R-11)
    contains the word "spende" or "donation". Donations pay no items and create no credit.
    They are tracked separately in data["donations"].

    Args:
        data: Pipeline data dict with 'bank_lines', 'members_current', 'open_items', 'config'.

    Returns:
        Dict with matching results including allocations and unmatched payments.
    """
    bank_lines = data.get("bank_lines", [])
    members = data.get("members_current", [])
    open_items = data.get("open_items", [])
    config = data.get("config", {})

    if not members:
        members = []
    if not open_items:
        open_items = []
    if not bank_lines:
        data["allocations"] = []
        data["unmatched_payments"] = []
        data["credits"] = []
        data["donations"] = []
        data["matched"] = {"allocations": [], "unmatched_payments": [], "credits": [], "donations": []}
        return data["matched"]

    # Build open items index per member
    open_items_by_member = defaultdict(list)
    for oi in open_items:
        open_items_by_member[oi.member_id].append(oi)

    # Sort open items per member per R-30
    kind_order = {"fee": 0, "event": 1, "return_fee": 2, "reminder_fee": 3, "credit": 4}

    for mid in open_items_by_member:
        open_items_by_member[mid].sort(key=lambda x: (
            x.year,
            kind_order.get(x.kind, 99),
            x.date,
            getattr(x, 'event_id', '')
        ))

    allocations = []
    unmatched = []
    donations = []

    for line in bank_lines:
        # Skip returns: negative bank lines or CAMT entries with RvslInd=true
        if line.amount <= 0 or getattr(line, 'is_return', False):
            continue

        reference = line.reference or ""
        sender = line.sender or ""
        sender_iban = line.sender_iban or ""

        # R-39: Check for donation BEFORE any matching rules
        if _is_donation(reference, sender):
            # This is a donation - track it but don't match to any member
            donations.append({
                "booking_id": line.booking_id,
                "date": line.date,
                "amount": line.amount,
                "sender": sender,
            })
            continue

        # Step 1: Try R-40: exactly one member id in reference
        r40_matches = _match_r40(reference, members)

        if len(r40_matches) == 1:
            # R-40: allocate to that member
            _allocate_payment(line, r40_matches[0], allocations, open_items_by_member, "R-40")
        else:
            # Check if there are 2+ member IDs (R-45)
            r45_matches = _find_r45_members(reference, members)
            if r45_matches:
                # R-45: several member ids
                _allocate_r45(line, r45_matches, allocations, open_items_by_member)
            else:
                # Step 2: Try R-41: family matching
                r41_matches = _match_r41_with_sender_iban(reference, sender, sender_iban, members)

                if r41_matches:
                    # R-41: family payment - allocate across all family members
                    year = int(line.date[:4]) if len(line.date) >= 4 else 2026
                    _allocate_family_payment(line, r41_matches, allocations, open_items_by_member, year)
                else:
                    # Step 3: Try R-42: IBAN matching
                    r42_matches = _match_r42_with_sender_iban(sender_iban, members)

                    if r42_matches:
                        _allocate_payment(line, r42_matches[0], allocations, open_items_by_member, "R-42")
                    else:
                        # Step 4: Try R-43: name matching
                        r43_matches = _match_r43(reference, sender, members)

                        if r43_matches:
                            _allocate_payment(line, r43_matches[0], allocations, open_items_by_member, "R-43")
                        else:
                            # R-44: unmatched
                            unmatched.append({
                                "booking_id": line.booking_id,
                                "date": line.date,
                                "amount": line.amount,
                                "sender": sender,
                                "reference": reference,
                                "reason": "no_match",
                            })

    # Also process returns (negative lines or CAMT with RvslInd)
    for line in bank_lines:
        # Process returns: negative bank lines or CAMT entries with RvslInd=true
        if line.amount > 0 and not getattr(line, 'is_return', False):
            continue
        _handle_return(line, bank_lines, allocations, open_items_by_member, config, unmatched, donations)

    # Calculate credits: extract credit allocations (item_kind="credit")
    credits = []
    for a in allocations:
        if a.get("item_kind") == "credit" and a.get("amount", 0) > 0:
            credits.append({
                "member_id": a["member_id"],
                "amount": a["amount"],
            })

    result = {
        "allocations": allocations,
        "unmatched_payments": unmatched,
        "credits": credits,
        "donations": donations,
    }

    # Append to existing allocations (e.g., from use_credits_before)
    existing_allocations = data.get("allocations", [])
    existing_allocations.extend(allocations)
    data["allocations"] = existing_allocations
    data["unmatched_payments"] = unmatched
    data["credits"] = credits
    data["donations"] = donations
    data["matched"] = result

    return result


def _match_r45(reference: str, members: list[Member]) -> list[Member]:
    """R-45: Several member ids in reference.

    Returns list of matching members when multiple ids found.
    Members are returned in the order they first appear in the reference.
    Returns empty list if fewer than 2 member IDs found.
    """
    return _find_r45_members(reference, members)
