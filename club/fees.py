"""Fee computation (T04)."""
import math
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Tuple, Optional

from club.data import Member, Fee, Discount


def round_half_up(value: float) -> float:
    """Round a float to 2 decimals using half-up rounding (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def get_fee_class_for_date(member: Member, date: str) -> str:
    """Determine the fee class for a member on a given date (R-20)."""
    raise NotImplementedError("T04: Implement fee class determination")


def compute_fees(members: List[Member], config, discounts: List[Discount]) -> List[Fee]:
    """Compute yearly fees for all members (R-20 to R-23, F-10)."""
    raise NotImplementedError("T04: Implement fee computation")
