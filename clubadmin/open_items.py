"""Open items management for the club administration system.

Implements T06:
- T06: Create open items from previous years and fees
"""

from typing import List, Dict, Any, Optional


def create_open_items(members: List[Dict[str, str]], fees: List[Dict[str, str]],
                      open_items_prev: List[Dict[str, str]],
                      config: Dict[str, Any]) -> List[Dict[str, str]]:
    """Create open items from previous years and current fees.

    R-30: Order items by older year first, within year by kind.

    Args:
        members: List of current member dictionaries.
        fees: List of fee dictionaries.
        open_items_prev: List of previous open items.
        config: Configuration dictionary.

    Returns:
        List of open item dictionaries.
    """
    raise NotImplementedError


def compute_owed(open_items: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """Compute total owed amount per member.

    Args:
        open_items: List of open item dictionaries.

    Returns:
        List of owed dictionaries with member_id and amount.
    """
    raise NotImplementedError
