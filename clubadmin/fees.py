"""Fee computation for the club administration system.

Implements T05:
- T05: Compute fees for each member, produce fees.csv (F-10)
"""

from typing import List, Dict, Any, Optional


def compute_fees(members: List[Dict[str, str]], config: Dict[str, Any],
                 discounts: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Compute fees for all members.

    R-20: Determine fee class per half-year.
    R-21: Calculate half-year fees.
    R-22: Apply discounts.
    R-23: Apply family cap.

    Args:
        members: List of current member dictionaries.
        config: Configuration dictionary.
        discounts: List of discount dictionaries from discounts.csv.

    Returns:
        List of fee dictionaries for fees.csv.
    """
    raise NotImplementedError


def get_fee_class_for_date(status: str, birth_date: str, date: str,
                           all_members: List[Dict[str, str]],
                           member_changes: List[Dict[str, str]]) -> str:
    """Determine the fee class for a member on a specific date.

    R-20: honorary -> youth < 18 -> student -> pensioner/65+ -> adult.

    Args:
        status: Member status on that date.
        birth_date: Member birth date.
        date: The date to check.
        all_members: All current members.
        member_changes: All member changes.

    Returns:
        The fee class string.
    """
    raise NotImplementedError
