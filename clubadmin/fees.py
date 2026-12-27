"""Fee computation module (T05)."""
from typing import List, Dict, Any

from clubadmin.data_types import Member, Fee


def compute_fees(
    members: List[Member],
    config: Dict[str, Any],
    discounts: List[Dict[str, Any]],
) -> List[Fee]:
    """Compute fees for all members.

    Args:
        members: The current member list.
        config: The application configuration.
        discounts: List of discount records.

    Returns:
        A list of Fee objects.
    """
    raise NotImplementedError


def get_fee_class(member: Member, date: str) -> str:
    """Determine the fee class for a member on a given date (R-20).

    Args:
        member: The member.
        date: The date to check.

    Returns:
        The fee class string.
    """
    raise NotImplementedError
