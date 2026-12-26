#!/usr/bin/env python3
"""T06: Payment matching: R-40 to R-45 member identification.

Implements:
- R-40: Member number matching
- R-41: Family matching
- R-42: IBAN matching
- R-43: Name matching
- R-44: Unmatched
- R-45: Several members
"""

from __future__ import annotations

from club_admin.datatypes import BankLine, Member


def match_payments(data: dict) -> dict:
    """Match bank lines to members per R-40 to R-45.

    Args:
        data: Pipeline data dict with 'bank_lines', 'members_current'.

    Returns:
        Dict with matching results.
    """
    raise NotImplementedError
