"""Rounding utilities for the club administration system."""

import math
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation


def round_half_up(value: float, decimals: int = 2) -> float:
    """Round a value to the specified number of decimals using half-up rounding.

    R-01: Every amount that is computed is rounded to 2 decimals, half up
    (0.005 becomes 0.01), at the moment it is computed, not only at the end.

    Args:
        value: The value to round.
        decimals: Number of decimal places (default 2).

    Returns:
        The rounded value as a float.
    """
    if not isinstance(value, (int, float)):
        value = float(value)
    try:
        d = Decimal(str(value))
        quantize_str = "0." + "0" * decimals
        rounded = d.quantize(Decimal(quantize_str), rounding=ROUND_HALF_UP)
        return float(rounded)
    except (InvalidOperation, ValueError):
        return value


def format_amount(value: float) -> str:
    """Format a float as a string with exactly two decimal places.

    Args:
        value: The amount to format.

    Returns:
        String representation with two decimal places (e.g., "120.00").
    """
    rounded = round_half_up(value)
    return f"{rounded:.2f}"
