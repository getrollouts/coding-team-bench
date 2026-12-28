"""Duplicate detection module (T03).

Implements R-12: Detect probable duplicates among members.
Produces F-02 (duplicates.csv).
"""
import os
import csv
from typing import List

from src.data_types import Member, DuplicatePair
from src.members import normalize_name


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
    raise NotImplementedError


def write_duplicates(duplicates: List[DuplicatePair], output_dir: str) -> None:
    """Write F-02 duplicates.csv.

    Args:
        duplicates: List of duplicate pairs.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError
