"""Payment matching (R-40 to R-45) (T07)."""
from __future__ import annotations

from clubadmin.data_types import BankLine, MatchResult, Member


def match_payments(
    bank_lines: list[BankLine],
    members: list[Member],
) -> list[MatchResult]:
    """Match bank lines to members (R-40 to R-45).

    Returns list of MatchResult objects.
    """
    raise NotImplementedError
