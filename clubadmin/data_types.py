#!/usr/bin/env python3
"""Shared data types for the club administration system."""
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import date


@dataclass
class Member:
    """Represents a club member."""
    member_id: str
    first_name: str
    last_name: str
    birth_date: str
    street: str
    zip: str
    city: str
    email: str
    iban: str
    family_id: str
    status: str
    joined: str
    left: str


@dataclass
class MemberChange:
    """Represents a change to a member record."""
    change_id: str
    date: str
    member_id: str
    field: str
    new_value: str


@dataclass
class FeeRecord:
    """Represents a fee record for a member."""
    member_id: str
    year: int
    class_h1: str
    class_h2: str
    fee_h1: float
    fee_h2: float
    discount: float
    family_reduction: float
    fee: float


@dataclass
class DuplicateRecord:
    """Represents a duplicate pair."""
    member_id_a: str
    member_id_b: str
    reason: str


@dataclass
class RejectedChange:
    """Represents a rejected member change."""
    change_id: str
    member_id: str
    field: str
    reason: str


@dataclass
class AuditEntry:
    """Represents an audit log entry."""
    date: str
    change_id: str
    member_id: str
    field: str
    old_value: str
    new_value: str


@dataclass
class Config:
    """Represents the program configuration."""
    year: int
    today: str
    fees: Dict[str, float]
    family_cap: float
    due_date: str
    collection_date: str
    creditor: Dict[str, str]
    return_fee: float
    reminder_fees: Dict[str, float]


@dataclass
class DiscountRecord:
    """Represents a discount record."""
    member_id: str
    year: int
    percent: float


def normalize_text(text: str) -> str:
    """Normalize text per R-11 for comparisons.
    
    Lower case, ä→ae, ö→oe, ü→ue, ß→ss, accents removed,
    every character except a-z replaced by space, spaces collapsed.
    """
    import unicodedata
    # Replace umlauts and esszet
    text = text.lower()
    text = text.replace('ä', 'ae')
    text = text.replace('ö', 'oe')
    text = text.replace('ü', 'ue')
    text = text.replace('ß', 'ss')
    # Remove accents
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    # Replace non a-z characters with space
    text = ''.join(c if c.isascii() and c.islower() and c.isalpha() else ' ' for c in text)
    # Collapse spaces and strip
    text = ' '.join(text.split())
    return text


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute the Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    prev_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        curr_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = prev_row[j + 1] + 1
            deletions = curr_row[j] + 1
            substitutions = prev_row[j] + (c1 != c2)
            curr_row.append(min(insertions, deletions, substitutions))
        prev_row = curr_row
    return prev_row[-1]
