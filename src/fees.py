"""Fee computation module (T05, T06).

Implements R-20 (fee class), R-21 (half years), R-22 (discount), R-23 (family cap).
Produces F-10 (fees.csv).
"""
import os
import csv
from typing import List, Dict, Tuple

from src.data_types import Member, FeeRecord, Config


def compute_fee_class(member: Member, date_str: str) -> str:
    """Compute the fee class for a member on a given day (R-20).

    Priority: honorary > youth (<18) > student > pensioner (status=pensioner
    or age>=65) > adult. Age changes on birthday.

    Args:
        member: The member record.
        date_str: The date to check (YYYY-MM-DD).

    Returns:
        The fee class string: 'honorary', 'youth', 'student', 'pensioner', or 'adult'.
    """
    raise NotImplementedError


def compute_half_fee(
    member: Member,
    config: Config,
    half: str,
) -> Tuple[str, float]:
    """Compute the fee for a half-year (R-21).

    H1 = 01-01 to 06-30, H2 = 07-01 to 12-31.
    A member owes a half if member on at least one day.
    Fee is half the annual fee of the class valid on the first day
    of that half the member is a member.

    Args:
        member: The member record.
        config: The configuration.
        half: 'H1' or 'H2'.

    Returns:
        Tuple of (class, fee). Empty class and 0.00 if half not owed.
    """
    raise NotImplementedError


def compute_fees(
    members: List[Member],
    config: Config,
    discounts: List[dict],
) -> Tuple[List[FeeRecord], List[FeeRecord]]:
    """Compute all fees (R-20, R-21, R-22, R-23).

    Args:
        members: List of members as of today.
        config: The configuration.
        discounts: List of discount records (member_id, year, percent).

    Returns:
        Tuple of (fees before family reduction, final fees after family reduction).
    """
    raise NotImplementedError


def write_fees(fees: List[FeeRecord], output_dir: str) -> None:
    """Write F-10 fees.csv.

    Args:
        fees: List of fee records.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError
