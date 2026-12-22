"""Report module: generate yearly summary report."""

import os
from decimal import Decimal
from typing import Dict, List

from .models import BankPayment, Member, UnmatchedPayment


def generate_report(
    members: List[Member],
    payments: List[BankPayment],
    fee_map: dict,
    paid_map: dict,
    unmatched: list,
    output_dir: str,
) -> None:
    """Generate a yearly summary report.

    Args:
        members: list of Member objects.
        payments: list of BankPayment objects.
        fee_map: dict from calculate_fees, {member_id: owed}.
        paid_map: dict from match_payments, {member_id: paid}.
        unmatched: list of UnmatchedPayment objects.
        output_dir: directory where report.txt is written.

    The report contains:
        - Income per category (adult, child, student, pensioner, honorary).
        - Total amount still open.
        - List of unmatched payments.
    """
    raise NotImplementedError
