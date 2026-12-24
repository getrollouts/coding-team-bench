"""Fee computation module (T04)."""
from __future__ import annotations
from typing import Optional
from .data_types import Member, FeeRecord


def compute_fees(
    members: list[Member],
    config_year: int,
    annual_fees: dict[str, int],
    family_cap: int,
    discounts: list[dict],
) -> list[FeeRecord]:
    """Compute fees for all members (R-20, R-21, R-22, R-23, F-10).

    Args:
        members: List of current members (after applying changes).
        config_year: The billed year.
        annual_fees: Fee amounts by class from config.
        family_cap: Maximum total family fee per year.
        discounts: List of discount records from discounts.csv.

    Returns:
        List of fee records for members who owe at least one half.
    """
    raise NotImplementedError


def determine_fee_class(
    member: Member,
    status_history: list[tuple[str, str]],
    birth_date: str,
    date: str,
) -> str:
    """Determine the fee class for a member on a given date (R-20).

    Args:
        member: The member.
        status_history: List of (date, status) tuples.
        birth_date: Member's birth date.
        date: The date to check.

    Returns:
        Fee class string.
    """
    raise NotImplementedError


def is_member_on_date(member: Member, date: str) -> bool:
    """Check if a member is active on a given date (R-21).

    Args:
        member: The member.
        date: The date to check as YYYY-MM-DD.

    Returns:
        True if the member is active on the given date.
    """
    raise NotImplementedError
