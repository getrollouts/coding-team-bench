"""Direct debit module (T12)."""
from typing import List, Dict, Any

from clubadmin.data_types import Mandate, Collection


def process_direct_debit(
    members: List[Dict[str, Any]],
    mandates: List[Mandate],
    owed: List[Dict[str, Any]],
    collections_prev: List[Dict[str, Any]],
    config: Dict[str, Any],
    returned_members: List[str],
) -> tuple:
    """Process direct debit collections.

    Args:
        members: The current member list.
        mandates: The member mandates.
        owed: The owed amounts per member.
        collections_prev: Previous collection records.
        config: The application configuration.
        returned_members: Members who were in a returned payment.

    Returns:
        A tuple of (pain008_content, collections).
    """
    raise NotImplementedError
