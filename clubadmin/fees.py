#!/usr/bin/env python3
"""Fee computation module.

Handles:
- T05: Compute fee classes (R-20) and half-year fees (R-21)
- T06: Apply discounts (R-22) and family cap (R-23), produce fees.csv (F-10)

Dependencies: T03 (members_current.csv)
"""
from typing import List, Dict, Any
from datetime import date
from decimal import Decimal, ROUND_HALF_UP


def compute_fee_class(birth_date: str, status: str, member_date: date, today: date) -> str:
    """Determine the fee class for a member on a given day (R-20).
    
    Args:
        birth_date: Member's birth date as YYYY-MM-DD
        status: Member's status
        member_date: The date to check the class for
        today: Today's date
    
    Returns:
        Fee class: honorary, youth, student, pensioner, or adult
    
    Implements R-20.
    """
    raise NotImplementedError("T05: compute_fee_class not yet implemented")


def compute_fees(members_current: List[Dict[str, str]],
                 config: Dict[str, Any],
                 discounts_data: List[Dict[str, str]],
                 year: int) -> List[Dict[str, Any]]:
    """Compute fees for all members.
    
    Args:
        members_current: List of member dicts from members_current.csv
        config: Configuration dict
        discounts_data: List of discount dicts from discounts.csv
        year: The billing year
    
    Returns:
        List of fee records sorted by member_id ascending
    
    Implements R-01, R-20, R-21, R-22, R-23.
    """
    raise NotImplementedError("T05/T06: compute_fees not yet implemented")


def round_amount(value) -> float:
    """Round a value to 2 decimal places using half-up rounding (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
