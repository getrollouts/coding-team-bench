"""Payment allocation, credits, and returns (T08)."""
from __future__ import annotations

from clubadmin.data_types import OpenItem, Allocation, Credit, BankLine, MatchResult


def allocate_payments(
    match_results: list[MatchResult],
    open_items: list[OpenItem],
    credits_prev: list[Credit],
    bank_lines: list[BankLine],
    config: dict,
    members: list[dict],
) -> tuple[list[Allocation], list[OpenItem], list[Credit]]:
    """Allocate payments to open items, use credits, handle returns.

    Returns (allocations, updated_open_items, credits_after).
    """
    raise NotImplementedError
