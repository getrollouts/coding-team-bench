"""Duplicate detection module (T03).

Implements R-12: Detect probable duplicates among members.
Produces F-02 (duplicates.csv).
"""
import os
import csv
import re
import unicodedata
from typing import List

from src.data_types import Member, DuplicatePair


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11).

    Lower case, ä→ae, ö→oe, ü→ue, ß→ss, accents removed,
    non a-z replaced by space, spaces collapsed, no leading/trailing space.

    Args:
        name: The name string to normalize.

    Returns:
        The normalized name string.
    """
    # Convert to lowercase
    result = name.lower()
    
    # Replace German umlauts and ß
    result = result.replace("ä", "ae")
    result = result.replace("ö", "oe")
    result = result.replace("ü", "ue")
    result = result.replace("ß", "ss")
    
    # Remove accents (e.g., é -> e)
    # Normalize to NFD form to separate base characters from accents
    result = unicodedata.normalize("NFD", result)
    # Remove combining characters (accents)
    result = "".join(c for c in result if unicodedata.category(c) != "Mn")
    
    # Replace every character except a-z with a space
    result = re.sub(r"[^a-z]", " ", result)
    
    # Collapse multiple spaces into one
    result = re.sub(r"\s+", " ", result)
    
    # Strip leading and trailing spaces
    result = result.strip()
    
    return result


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings.

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        The Levenshtein distance (integer).
    """
    len1 = len(s1)
    len2 = len(s2)
    
    # Create a matrix to store distances
    matrix = [[0] * (len2 + 1) for _ in range(len1 + 1)]
    
    # Initialize the first row and column
    for i in range(len1 + 1):
        matrix[i][0] = i
    for j in range(len2 + 1):
        matrix[0][j] = j
    
    # Compute the distances
    for i in range(1, len1 + 1):
        for j in range(1, len2 + 1):
            cost = 0 if s1[i - 1] == s2[j - 1] else 1
            matrix[i][j] = min(
                matrix[i - 1][j] + 1,      # deletion
                matrix[i][j - 1] + 1,      # insertion
                matrix[i - 1][j - 1] + cost  # substitution
            )
    
    return matrix[len1][len2]


def detect_duplicates(members: List[Member]) -> List[DuplicatePair]:
    """Detect probable duplicate members (R-12).

    Two members are duplicates if:
    (a) same email (case-insensitive, not empty), or
    (b) same birth date and Levenshtein distance between
        normalised 'first_name last_name' is at most 2.

    Args:
        members: List of members as of today (from F-01).

    Returns:
        List of DuplicatePair with member_id_a < member_id_b.
    """
    duplicates = []
    
    # Build a set of emails for quick lookup (case-insensitive)
    email_map = {}  # lowercase email -> list of member_ids
    for member in members:
        email = member.email.strip()
        if email:  # not empty
            email_lower = email.lower()
            if email_lower not in email_map:
                email_map[email_lower] = []
            email_map[email_lower].append(member.member_id)
    
    # Check for email duplicates (rule a)
    email_duplicates = set()
    for email, member_ids in email_map.items():
        if len(member_ids) > 1:
            # Sort the member_ids and create all pairs
            sorted_ids = sorted(member_ids)
            for i in range(len(sorted_ids)):
                for j in range(i + 1, len(sorted_ids)):
                    email_duplicates.add((sorted_ids[i], sorted_ids[j]))
    
    # Check for name_birth duplicates (rule b)
    name_birth_duplicates = set()
    for i in range(len(members)):
        for j in range(i + 1, len(members)):
            m1 = members[i]
            m2 = members[j]
            
            # Check same birth date
            if m1.birth_date == m2.birth_date:
                # Check Levenshtein distance between normalized names
                name1 = normalize_name(m1.first_name + " " + m1.last_name)
                name2 = normalize_name(m2.first_name + " " + m2.last_name)
                dist = levenshtein_distance(name1, name2)
                
                if dist <= 2:
                    # Ensure member_id_a < member_id_b
                    if m1.member_id < m2.member_id:
                        name_birth_duplicates.add((m1.member_id, m2.member_id))
                    else:
                        name_birth_duplicates.add((m2.member_id, m1.member_id))
    
    # Combine duplicates: email wins if both apply
    all_pairs = set()
    for pair in email_duplicates:
        all_pairs.add((pair[0], pair[1], "email"))
    
    for pair in name_birth_duplicates:
        if pair not in email_duplicates:
            all_pairs.add((pair[0], pair[1], "name_birth"))
    
    # Convert to DuplicatePair objects and sort
    result = [DuplicatePair(member_id_a=a, member_id_b=b, reason=reason) 
              for a, b, reason in all_pairs]
    result.sort(key=lambda x: (x.member_id_a, x.member_id_b))
    
    return result


def write_duplicates(duplicates: List[DuplicatePair], output_dir: str) -> None:
    """Write F-02 duplicates.csv.

    Args:
        duplicates: List of duplicate pairs.
        output_dir: Path to the output directory.
    """
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "duplicates.csv")
    
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["member_id_a", "member_id_b", "reason"])
        for dup in duplicates:
            writer.writerow([dup.member_id_a, dup.member_id_b, dup.reason])
