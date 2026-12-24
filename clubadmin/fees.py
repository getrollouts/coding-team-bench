"""Fee computation (F-10)."""
import csv
import os
from typing import List, Dict
from clubadmin.data_types import Member, Config, FeeRecord


def compute_fee_class(birth_date: str, status: str, date: str) -> str:
    """Determine fee class for a member on a given day (R-20).

    Args:
        birth_date: Member's birth date (YYYY-MM-DD).
        status: Member's status on that day.
        date: The date to check (YYYY-MM-DD).

    Returns:
        Fee class: honorary, youth, student, pensioner, or adult.
    """
    raise NotImplementedError


def compute_half_fee(
    member: Member,
    config: Config,
    half: str,
) -> tuple:
    """Compute fee for a half-year.

    Args:
        member: The Member object.
        config: Program configuration.
        half: 'H1' or 'H2'.

    Returns:
        Tuple of (class, fee) or ('', 0.0) if not owed.
    """
    raise NotImplementedError


def apply_discount(
    fee: float,
    discounts: List[Dict[str, str]],
    member_id: str,
    year: int,
) -> float:
    """Apply discount from discounts.csv (R-22).

    Args:
        fee: The fee before discount.
        discounts: List of discount records.
        member_id: Member ID.
        year: The billed year.

    Returns:
        Discounted fee.
    """
    raise NotImplementedError


def apply_family_cap(
    fee_records: List[FeeRecord],
    config: Config,
) -> List[FeeRecord]:
    """Apply family cap (R-23).

    Args:
        fee_records: List of FeeRecord objects before family cap.
        config: Program configuration.

    Returns:
        List of FeeRecord objects after family cap application.
    """
    raise NotImplementedError


def compute_fees(
    members: List[Member],
    config: Config,
    discounts: List[Dict[str, str]],
) -> List[FeeRecord]:
    """Compute fees for all members.

    Args:
        members: List of Member objects.
        config: Program configuration.
        discounts: List of discount records.

    Returns:
        List of FeeRecord objects.
    """
    raise NotImplementedError


def write_fees(
    fee_records: List[FeeRecord],
    output_dir: str,
) -> None:
    """Write fees.csv to output_dir.

    Args:
        fee_records: List of FeeRecord objects.
        output_dir: Path to the output directory.
    """
    raise NotImplementedError
