"""Duplicate detection (F-02)."""
import csv
import os
import unicodedata
import re
from typing import List, Dict
from clubadmin.data_types import Member, DuplicateRecord


def normalize_name(name: str) -> str:
    """Normalize a name according to R-11.

    Args:
        name: The name to normalize.

    Returns:
        Normalized name string.
    """
    raise NotImplementedError


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings.

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        Levenshtein distance.
    """
    raise NotImplementedError


def detect_duplicates(members: List[Member]) -> List[DuplicateRecord]:
    """Detect probable duplicates according to R-12.

    Args:
        members: List of Member objects.

    Returns:
        List of DuplicateRecord objects.
    """
    raise NotImplementedError


def write_duplicates(
    duplicates: List[DuplicateRecord],
    output_dir: str,
) -> None:
    """Write duplicates.csv to output_dir.

    Args:
        duplicates: List of DuplicateRecord objects.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError
