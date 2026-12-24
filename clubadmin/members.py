#!/usr/bin/env python3
"""Member processing module.

Handles:
- T02: Apply member changes (R-10), produce rejected_changes.csv (F-03) and audit.csv (F-04)
- T03: Produce members_current.csv (F-01)
- T04: Detect duplicates (R-12), produce duplicates.csv (F-02)

Dependencies: T01 (infrastructure)
"""
from typing import List, Dict, Any, Tuple
from datetime import date
from clubadmin.data_types import normalize_text, levenshtein_distance


def apply_changes(members_data: List[Dict[str, str]],
                  changes_data: List[Dict[str, str]],
                  config: Dict[str, Any],
                  today: date) -> Dict[str, Any]:
    """Apply member changes and produce rejected/audit records.
    
    Args:
        members_data: List of member dicts from members.csv
        changes_data: List of change dicts from member_changes.csv
        config: Configuration dict
        today: Today's date
    
    Returns:
        Dict with 'rejected' list of rejected changes and 'audit' list of audit entries
    
    Implements R-10, R-13.
    """
    raise NotImplementedError("T02: apply_changes not yet implemented")


def produce_members_current(members_data: List[Dict[str, str]],
                            changes_data: List[Dict[str, str]],
                            config: Dict[str, Any],
                            today: date) -> List[Dict[str, str]]:
    """Produce members_current.csv (F-01) with applied changes and anonymization.
    
    Args:
        members_data: List of member dicts from members.csv
        changes_data: List of change dicts from member_changes.csv
        config: Configuration dict
        today: Today's date
    
    Returns:
        List of member dicts sorted by member_id ascending
    
    Implements R-10, R-11, R-91.
    """
    raise NotImplementedError("T03: produce_members_current not yet implemented")


def detect_duplicates(members_current: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Detect probable duplicate members (R-12).
    
    Two members are duplicates if:
    (a) same email (case-insensitive, not empty), or
    (b) same birth date AND Levenshtein distance between normalised
        "first_name last_name" is at most 2.
    
    Args:
        members_current: List of member dicts from members_current.csv
    
    Returns:
        List of duplicate records with member_id_a < member_id_b,
        sorted by member_id_a then member_id_b
    
    Implements R-11, R-12.
    """
    raise NotImplementedError("T04: detect_duplicates not yet implemented")
