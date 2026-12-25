"""Module T08: Bank payment processing.

Implements:
- process_payments: Section 6, R-40 to R-46, R-48
"""
from __future__ import annotations

from club_admin.models import Allocation, BankLine, Config, Member, OpenItem


def process_payments(
    bank_lines: list[BankLine],
    open_items: list[OpenItem],
    members: list[Member],
    config: Config,
) -> tuple[list[Allocation], list[BankLine]]:
    """Match bank payments to open items."""
    raise NotImplementedError("T08")
