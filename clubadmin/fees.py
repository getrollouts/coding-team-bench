"""Fee computation (T04)."""
from __future__ import annotations

from clubadmin.data_types import Member, Config


def compute_fees(
    members: list[Member],
    config: dict,
) -> list[dict]:
    """Compute fees for all members (R-20, R-21, R-22, R-23).

    Returns list of dicts with member_id, year, class_h1, class_h2,
    fee_h1, fee_h2, discount, family_reduction, fee.
    """
    raise NotImplementedError
