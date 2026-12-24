"""Returns handling (T08)."""
from __future__ import annotations

from clubadmin.data_types import BankLine, OpenItem, Allocation, Credit


def process_returns(
    bank_lines: list[BankLine],
    open_items: list[OpenItem],
    allocations: list[Allocation],
    credits: list[Credit],
    config: dict,
) -> tuple[list[OpenItem], list[Allocation], list[Credit]]:
    """Process returns (R-48).

    Returns (updated_open_items, updated_allocations, updated_credits).
    """
    raise NotImplementedError
