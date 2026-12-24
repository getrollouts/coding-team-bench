"""Fee computation: half-year fees, discounts, family cap.

Tickets: T05 (fee class, half-year), T06 (discounts, family cap).

All business logic is implemented by the respective ticket developers.
This module provides the function signatures and stubs.
"""
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from typing import List, Dict, Tuple, Optional, Any
from .data_types import Member, FeeRecord, Discount, Change


def round_half_up(value: float) -> str:
    """Round a float to 2 decimal places using half-up rounding (R-01).

    Args:
        value: The value to round.

    Returns:
        String representation with exactly 2 decimal places.
    """
    d = Decimal(str(value))
    rounded = d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return str(rounded)


def determine_fee_class_at_date(
    member: Member,
    date_str: str,
) -> str:
    """Determine the fee class for a member on a given date (R-20).

    Args:
        member: The member object (with changes applied).
        date_str: Date as YYYY-MM-DD.

    Returns:
        Fee class: 'honorary', 'youth', 'student', 'pensioner', or 'adult'.

    Implemented by: T05
    """
    raise NotImplementedError


def member_owes_half(member: Member, half: str, year: int) -> bool:
    """Check if a member owes a half-year fee (R-21).

    A member owes a half if they are a member on at least one day of that half.
    H1 = 01-01 to 06-30, H2 = 07-01 to 12-31.

    Args:
        member: The current member object (with changes applied).
        half: 'H1' or 'H2'.
        year: The year.

    Returns:
        True if the member owes this half.

    Implemented by: T05
    """
    raise NotImplementedError


def compute_fees(
    members: List[Member],
    config_fees: Dict[str, int],
    year: int,
    discounts: List[Discount],
    family_cap: float,
) -> List[FeeRecord]:
    """Compute fees for all members who owe at least one half (R-20, R-21, R-22, R-23).

    Args:
        members: Current member list (with changes applied).
        config_fees: Fee table from config (adult, youth, student, pensioner, honorary).
        year: The billing year.
        discounts: List of discount records.
        family_cap: Maximum total fee per family.

    Returns:
        List of FeeRecord objects.

    Implemented by: T05, T06
    """
    raise NotImplementedError
