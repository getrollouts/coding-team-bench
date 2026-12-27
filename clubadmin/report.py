"""Report generation module (T16)."""
from typing import List, Dict, Any

from clubadmin.data_types import Report


def generate_report(
    members: List[Dict[str, Any]],
    fees: List[Dict[str, Any]],
    allocations: List[Dict[str, Any]],
    owed: List[Dict[str, Any]],
    open_items: List[Dict[str, Any]],
    journal: List[Dict[str, Any]],
    config: Dict[str, Any],
    today: str,
    year: int,
) -> Report:
    """Generate the yearly report.

    Args:
        members: The current member list.
        fees: The computed fees.
        allocations: The payment allocations.
        owed: The owed amounts.
        open_items: The open items.
        journal: The journal entries.
        config: The application configuration.
        today: The reference date.
        year: The billed year.

    Returns:
        A Report object.
    """
    raise NotImplementedError
