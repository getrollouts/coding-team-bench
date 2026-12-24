"""Duplicate detection (T03)."""
from __future__ import annotations

from clubadmin.data_types import Member


def find_duplicates(members: list[Member]) -> list[dict]:
    """Find probable duplicates (R-12).

    Returns list of dicts with member_id_a, member_id_b, reason.
    """
    raise NotImplementedError
