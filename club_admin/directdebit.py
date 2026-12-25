"""Module T10: Direct debit (SEPA).

Implements:
- collect_direct_debit: Section 9, R-80, R-81, R-82
"""
from __future__ import annotations

from club_admin.models import Collection, CollectionPrev, Mandate, Member


def collect_direct_debit(
    mandates: list[Mandate],
    collections_prev: list[CollectionPrev],
    owed: dict[str, float],
    returned_members: set[str],
    config: dict,
    members: list[Member],
) -> tuple[list[Collection], str]:
    """Process direct debit collections."""
    raise NotImplementedError("T10")
