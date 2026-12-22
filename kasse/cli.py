"""CLI module: entry point for the Club Fee Calculator."""

import os
import sys
from datetime import date, timedelta

from kasse.fees import compute_all_fees
from kasse.matching import match_payments
from kasse.report import generate_yearly_summary
from kasse.reminders import generate_reminders
from kasse.storage import read_members, read_payments, write_owed_csv


def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point for the club fee calculator.

    Args:
        members_path: Path to members.csv.
        bank_path: Path to bank.csv.
        output_dir: Directory for output files.
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Read input data
    members = read_members(members_path)
    payments = read_payments(bank_path)

    # Determine current year
    current_year = date.today().year

    # Compute fees (this returns the owed amounts before payments)
    # We need to get the base owed amounts first
    from kasse.fees import compute_all_fees as _compute_all_fees
    base_owed = _compute_all_fees(members, current_year)

    # Match payments to members/families
    matched = match_payments(payments, members)

    # Calculate payments per member and family
    from kasse.matching import get_member_payments, get_family_payments

    member_payments: dict[str, float] = {}
    family_payments: dict[str, float] = {}

    for mp in matched:
        if mp.is_unmatched:
            continue
        total = mp.payment.amount
        if mp.family_id:
            family_payments[mp.family_id] = family_payments.get(mp.family_id, 0.0) + total
        for mid in mp.member_ids:
            member_payments[mid] = member_payments.get(mid, 0.0) + total

    # Adjust owed amounts based on payments
    # First, we need to understand the fee structure
    # We need to recompute with knowledge of payments and family caps

    # Rebuild the owed dict considering payments
    # Group members by family
    from collections import defaultdict
    families: dict[str, list] = defaultdict(list)
    individual_members = []
    for m in members:
        if m.family_id:
            families[m.family_id].append(m)
        else:
            individual_members.append(m)

    final_owed: dict[str, float] = {}

    # For individual members (no family)
    from kasse.fees import compute_individual_fee
    for m in individual_members:
        fee = compute_individual_fee(m, current_year)
        paid = member_payments.get(m.member_id, 0.0)
        owed = fee - paid
        if owed > 0:
            final_owed[m.member_id] = round(owed, 2)

    # For family members
    for family_id, family_members in families.items():
        # Compute individual fees
        individual_fees = {}
        for m in family_members:
            individual_fees[m.member_id] = compute_individual_fee(m, current_year)

        total_fee = sum(individual_fees.values())
        family_cap = 260.0
        family_total = min(total_fee, family_cap)
        family_paid = family_payments.get(family_id, 0.0)

        remaining_debt = family_total - family_paid
        if remaining_debt <= 0:
            # Family has paid enough, no one owes
            continue

        # Distribute remaining debt proportionally based on individual fees
        if total_fee > 0:
            for m in family_members:
                share = (individual_fees[m.member_id] / total_fee) * remaining_debt
                share = round(share, 2)
                if share > 0:
                    final_owed[m.member_id] = share

    # Write owed.csv
    owed_path = os.path.join(output_dir, "owed.csv")
    write_owed_csv(owed_path, final_owed)

    # Generate reminder letters
    first_reminder_date = date.today()
    generate_reminders(final_owed, members, first_reminder_date, output_dir)

    # Generate yearly summary
    generate_yearly_summary(final_owed, matched, members, output_dir)

    print(f"Processing complete. Output written to {output_dir}")
    print(f"Members owed: {len(final_owed)}")
