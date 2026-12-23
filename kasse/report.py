"""Generate yearly summary reports."""
import os
from typing import List

from kasse.models import FeeInfo, MatchedPayment, UnmatchedPayment


def generate_summary(fee_infos: List[FeeInfo],
                     matched_payments: List[MatchedPayment],
                     unmatched_payments: List[UnmatchedPayment],
                     output_dir: str) -> None:
    """Generate yearly summary report.

    Includes:
    - Income per category (adult, child, student, pensioner)
    - Total still open
    - List of unmatched payments
    """
    os.makedirs(output_dir, exist_ok=True)
    summary_path = os.path.join(output_dir, 'summary.txt')
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write("Yearly Summary\n")
        f.write("=" * 40 + "\n")
        total_open = sum(fi.owed for fi in fee_infos if fi.owed > 0.004)
        f.write(f"Total still open: {total_open:.2f}\n")
        total_matched = sum(mp.payment.amount for mp in matched_payments)
        f.write(f"Total matched payments: {total_matched:.2f}\n")
        f.write(f"Number of matched payments: {len(matched_payments)}\n")
        f.write(f"Number of unmatched payments: {len(unmatched_payments)}\n")
        f.write("\nUnmatched payments:\n")
        for up in unmatched_payments:
            f.write(f"  {up.payment.date}: {up.payment.amount:.2f} - "
                    f"{up.payment.reference} ({up.payment.sender})\n")
