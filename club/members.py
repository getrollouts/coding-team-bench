"""Member management: apply changes, detect duplicates (T02, T03)."""
import re
import unicodedata
from typing import List, Dict, Tuple, Optional

from club.data import Member, Change, RejectedChange, AuditEntry, Duplicate


def normalize_name(name: str) -> str:
    """Normalize a name for comparison (R-11)."""
    raise NotImplementedError("T03: Implement name normalization")


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings."""
    raise NotImplementedError("T03: Implement Levenshtein distance")


def member_to_dict(member):
    """Convert a Member to a mutable dictionary."""
    return {
        'member_id': member.member_id,
        'first_name': member.first_name,
        'last_name': member.last_name,
        'birth_date': member.birth_date,
        'street': member.street,
        'zip': member.zip,
        'city': member.city,
        'email': member.email,
        'iban': member.iban,
        'family_id': member.family_id,
        'status': member.status,
        'joined': member.joined,
        'left': member.left
    }


def dict_to_member(d):
    """Convert a dictionary back to a Member."""
    return Member(
        member_id=d['member_id'],
        first_name=d['first_name'],
        last_name=d['last_name'],
        birth_date=d['birth_date'],
        street=d['street'],
        zip=d['zip'],
        city=d['city'],
        email=d['email'],
        iban=d['iban'],
        family_id=d['family_id'],
        status=d['status'],
        joined=d['joined'],
        left=d['left']
    )


def apply_changes(members: List[Member], changes: List[Change], today: str) -> Tuple[List[Member], List[AuditEntry], List[RejectedChange]]:
    """Apply member changes to the members list (R-10, R-13)."""
    raise NotImplementedError("T02: Implement member change application")


def detect_duplicates(members: List[Member]) -> List[Duplicate]:
    """Detect probable duplicate members (R-12)."""
    raise NotImplementedError("T03: Implement duplicate detection")
