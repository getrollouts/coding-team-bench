"""Module T05: Fee computation.

Implements:
- compute_fees: Section 4, R-20, R-21, R-22, R-23
"""
from __future__ import annotations

from club_admin.models import Config, Discount, Fee, Member


def compute_fees(
    members: list[Member],
    config: Config,
    discounts: list[Discount],
) -> list[Fee]:
    """Compute annual fees."""
    raise NotImplementedError("T05")
