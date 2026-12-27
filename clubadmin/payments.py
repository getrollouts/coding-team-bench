"""Payment processing module (T07, T08, T09, T10)."""
import re
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional, Tuple

from clubadmin.data_types import BankLine, Allocation, Unmatched, Credit, OpenItem


def read_and_merge_bank_lines(
    csv_lines: List[BankLine],
    camt_lines: List[BankLine],
) -> List[BankLine]:
    """Merge bank lines from CSV and CAMT sources.
    
    Rules:
    - A booking_id that appears in both CSV and CAMT counts once (CAMT wins).
    - Within each source, deduplicate by booking_id (first in filename order for CSV).
    - Return all merged lines.
    
    Args:
        csv_lines: Bank lines from CSV files (already deduplicated by booking_id).
        camt_lines: Bank lines from CAMT XML files (already deduplicated by booking_id).
    
    Returns:
        A merged list of bank lines with CAMT taking precedence on duplicates.
    """
    # Build a dict of camt lines keyed by booking_id
    camt_dict = {}
    for line in camt_lines:
        camt_dict[line.booking_id] = line
    
    # Build result: start with csv lines, then override/add camt lines
    seen_ids = set()
    result = []
    
    # First add CSV lines
    for line in csv_lines:
        seen_ids.add(line.booking_id)
        result.append(line)
    
    # Then add/override with CAMT lines
    for line in camt_lines:
        if line.booking_id in seen_ids:
            # CAMT wins: replace the CSV line
            # Find and replace
            for i, existing in enumerate(result):
                if existing.booking_id == line.booking_id:
                    result[i] = line
                    break
        else:
            result.append(line)
    
    return result


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11).
    
    Lower case, ä->ae, ö->oe, ü->ue, ß->ss, accents removed,
    every character except a-z replaced by a space, spaces collapsed,
    no leading or trailing space.
    """
    name = name.lower()
    name = name.replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    # Remove accents
    import unicodedata
    name = unicodedata.normalize("NFD", name)
    name = "".join(c for c in name if unicodedata.category(c) != "Mn")
    # Replace non a-z characters with space
    name = re.sub(r"[^a-z]", " ", name)
    # Collapse spaces
    name = re.sub(r" +", " ", name).strip()
    return name


def levenshtein_distance(s1: str, s2: str) -> int:
    """Calculate the Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]


def _extract_member_ids_from_reference(reference: str) -> List[str]:
    """Extract member IDs from a reference string (R-40).
    
    Member IDs can be written as M0042, M 0042, M-0042, m-0042, etc.
    Must not be part of a longer word or number.
    """
    # Pattern: M followed by optional space/dash, then 4 digits
    # Not part of a longer word/number
    pattern = r"(?<![a-zA-Z0-9])(?:M[\s-]?\d{4})(?![a-zA-Z0-9])"
    matches = re.findall(pattern, reference, re.IGNORECASE)
    # Normalize: remove spaces and dashes
    member_ids = []
    for m in matches:
        cleaned = re.sub(r"[\s-]", "", m).upper()
        if cleaned not in member_ids:
            member_ids.append(cleaned)
    return member_ids


def match_payment(
    bank_line: BankLine,
    members: List[Dict[str, Any]],
    open_items: List[OpenItem],
) -> Dict[str, Any]:
    """Match a bank line to members using rules R-40 to R-45.
    
    Args:
        bank_line: The bank line to match.
        members: The current member list.
        open_items: The current open items.
    
    Returns:
        A dict with matching results containing:
        - matched: bool
        - member_ids: list of matched member_ids (for R-45)
        - family_id: family_id if matched by R-41
        - rule: the rule that matched (R-40, R-41, R-42, R-43, R-45, or None)
        - unmatched: bool
        - reason: reason if unmatched
    """
    reference = bank_line.reference
    sender = bank_line.sender
    sender_iban = bank_line.sender_iban
    
    # Normalize reference and sender for matching
    norm_ref = normalize_name(reference)
    norm_sender = normalize_name(sender)
    
    # R-40: Member number in reference
    member_ids_in_ref = _extract_member_ids_from_reference(reference)
    if len(member_ids_in_ref) == 1:
        mid = member_ids_in_ref[0]
        # Check if this member exists
        member = None
        for m in members:
            if m.get("member_id") == mid:
                member = m
                break
        if member:
            return {
                "matched": True,
                "member_ids": [mid],
                "family_id": member.get("family_id"),
                "rule": "R-40",
                "unmatched": False,
                "reason": None,
            }
    
    # R-45: Several member ids in reference
    if len(member_ids_in_ref) > 1:
        # Check if all member ids are valid
        valid_ids = []
        for mid in member_ids_in_ref:
            for m in members:
                if m.get("member_id") == mid:
                    valid_ids.append(mid)
                    break
        if valid_ids:
            return {
                "matched": True,
                "member_ids": valid_ids,
                "family_id": None,
                "rule": "R-45",
                "unmatched": False,
                "reason": None,
            }
    
    # R-41: Family matching
    # Check if reference or sender contains "familie", "family", or "fam" followed by last_name
    family_keywords = ["familie", "family", "fam"]
    for keyword in family_keywords:
        pattern = r"(?:^|\s)" + re.escape(keyword) + r"(?:\s+|\s*[,;:]+\s*)([a-zäöüßÄÖÜ]+)"
        matches = re.findall(pattern, norm_ref)
        if not matches:
            matches = re.findall(pattern, norm_sender)
        for last_name_match in matches:
            # Find members with family_id and matching last_name
            matching_members = []
            for m in members:
                norm_last = normalize_name(m.get("last_name", ""))
                if norm_last == last_name_match and m.get("family_id"):
                    matching_members.append(m)
            if len(matching_members) == 1:
                return {
                    "matched": True,
                    "member_ids": [matching_members[0]["member_id"]],
                    "family_id": matching_members[0]["family_id"],
                    "rule": "R-41",
                    "unmatched": False,
                    "reason": None,
                }
    
    # R-42: IBAN matching
    if sender_iban:
        clean_iban = sender_iban.replace(" ", "").upper()
        for m in members:
            member_iban = m.get("iban", "").replace(" ", "").upper()
            if member_iban and member_iban == clean_iban:
                return {
                    "matched": True,
                    "member_ids": [m["member_id"]],
                    "family_id": m.get("family_id"),
                    "rule": "R-42",
                    "unmatched": False,
                    "reason": None,
                }
    
    # R-43: Name matching
    # Find members whose normalised name has Levenshtein distance <= 2
    # to a sequence of the same number of consecutive words in the normalised reference or sender
    norm_words_ref = norm_ref.split()
    norm_words_sender = norm_sender.split()
    
    best_match = None
    best_dist = 3  # Must be <= 2
    
    for m in members:
        fn = m.get("first_name", "")
        ln = m.get("last_name", "")
        norm_fn = normalize_name(fn)
        norm_ln = normalize_name(ln)
        
        # Try "first_name last_name" and "last_name first_name"
        for name_combination in [[norm_fn, norm_ln], [norm_ln, norm_fn]]:
            if not name_combination[0] or not name_combination[1]:
                continue
            
            # Try sequences of the same number of consecutive words
            for seq_len in range(1, len(name_combination) + 1):
                for i in range(len(name_combination) - seq_len + 1):
                    seq = name_combination[i:i + seq_len]
                    # Check if this sequence appears in reference or sender words
                    for word_list in [norm_words_ref, norm_words_sender]:
                        for j in range(len(word_list) - seq_len + 1):
                            wseq = word_list[j:j + seq_len]
                            # Compare word by word
                            all_match = True
                            total_dist = 0
                            for k in range(seq_len):
                                d = levenshtein_distance(seq[k], wseq[k])
                                if d > 2:
                                    all_match = False
                                    break
                                total_dist += d
                            if all_match and total_dist < best_dist:
                                best_dist = total_dist
                                best_match = m["member_id"]
    
    if best_match:
        return {
            "matched": True,
            "member_ids": [best_match],
            "family_id": next((m.get("family_id") for m in members if m.get("member_id") == best_match), None),
            "rule": "R-43",
            "unmatched": False,
            "reason": None,
        }
    
    # R-44: Unmatched
    return {
        "matched": False,
        "member_ids": [],
        "family_id": None,
        "rule": None,
        "unmatched": True,
        "reason": "no_match",
    }


def allocate_payments(
    matched_payments: List[Dict[str, Any]],
    open_items: List[OpenItem],
    config: Dict[str, Any],
    credits_prev: List[Dict[str, Any]],
    today: str,
    year: int,
) -> tuple:
    """Allocate payments to open items and handle credits.
    
    Args:
        matched_payments: The matched payment results (list of dicts from match_payment).
        open_items: The current open items.
        config: The application configuration.
        credits_prev: Previous credits.
        today: The reference date.
        year: The billed year.
    
    Returns:
        A tuple of (allocations, unmatched, credits, owed).
    """
    raise NotImplementedError


def process_returns(
    bank_lines: List[BankLine],
    allocations: List[Dict[str, Any]],
    open_items: List[OpenItem],
    config: Dict[str, Any],
) -> tuple:
    """Process payment returns (R-48).
    
    Args:
        bank_lines: All bank lines.
        allocations: Current allocations.
        open_items: Current open items.
        config: The application configuration.
    
    Returns:
        A tuple of (updated_allocations, unmatched, updated_open_items).
    """
    raise NotImplementedError
