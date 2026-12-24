"""Open items management (T05)."""
from __future__ import annotations

from clubadmin.data_types import OpenItem, Credit


def create_open_items(
    members: list[dict],
    fees: list[dict],
    open_items_prev: list[OpenItem],
    credits_prev: list[Credit],
    year: int,
) -> list[OpenItem]:
    """Create open items from previous items and current fees.

    Returns list of OpenItem objects sorted by R-30.
    """
    raise NotImplementedError
