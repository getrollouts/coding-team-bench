"""Fee calculation module: determine how much each member owes."""

from datetime import date
from decimal import Decimal
from typing import Dict, List

from .models import Member


def calculate_fees(members: List[Member], year: int) -> Dict[str, Decimal]:
    """Calculate how much each member owes for the given year.

    Args:
        members: list of Member objects.
        year: the reference year (e.g. 2026), derived from bank payment dates.

    Returns:
        A dict mapping member_id (str) to owed amount (Decimal).
        Honorary members are included with amount 0.

    Rules:
        - Base fees: adult=120, child/teen(<18)=60, student=80, pensioner=80, honorary=0.
        - Age is determined from birth_date as of the member's birthday in `year`.
        - Half-year rule: if joined > June 30 of `year`, fee is halved.
        - Family cap: total for a family is capped at 260; individual amounts
          are reduced proportionally.
        - Honorary members always pay 0.
    """
    raise NotImplementedError
