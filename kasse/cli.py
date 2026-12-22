"""Command line interface: parses arguments, orchestrates the pipeline, writes outputs."""

import sys
from datetime import date, timedelta
from pathlib import Path

from .fees import calculate_all_fees
from .matching import match_all_payments
from .report import generate_yearly_summary
from .reminders import (
    apply_reminder_fees,
    generate_first_reminder,
    generate_second_reminder,
)
from .storage import (
    read_bank_payments,
    read_members,
    write_owed_csv,
    write_reminder_letter,
    write_yearly_summary,
)


def main() -> None:
    """Main entry point for the program.

    Usage: python -m kasse <members.csv> <bank.csv> <output_dir>
    """
    if len(sys.argv) != 4:
        print("Usage: python -m kasse <members.csv> <bank.csv> <output_dir>", file=sys.stderr)
        sys.exit(1)

    members_path = Path(sys.argv[1])
    bank_path = Path(sys.argv[2])
    output_dir = Path(sys.argv[3])

    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: Read input data
    members = read_members(members_path)
    payments = read_bank_payments(bank_path)

    # Step 2: Determine fee year from bank payments
    if payments:
        fee_year = max(p.date.year for p in payments)
    else:
        fee_year = 2026  # default

    # Step 3: Build family groups
    families = []
    family_map = {}  # family_id -> family data
    for member in members:
        if member.family_id and member.family_id not in family_map:
            family_map[member.family_id] = {
                'family_id': member.family_id,
                'members': []
            }
        if member.family_id:
            family_map[member.family_id]['members'].append(member)

    for fid, fdata in family_map.items():
        families.append(fdata)

    # Step 4: Calculate fees for all members
    member_fees = calculate_all_fees(members, families, fee_year)

    # Step 5: Match payments to members/families
    matched_payments, unmatched_payments = match_all_payments(payments, members, families)

    # Step 6: Accumulate payments per member/family
    family_paid = {}  # family_id -> total paid
    member_paid = {}  # member_id -> total paid
    member_payment_dates = {}  # member_id -> list of payment dates

    for mp in matched_payments:
        if mp.family_id:
            family_paid[mp.family_id] = family_paid.get(mp.family_id, 0.0) + mp.payment.amount
        if mp.member_id:
            member_paid[mp.member_id] = member_paid.get(mp.member_id, 0.0) + mp.payment.amount
            if mp.member_id not in member_payment_dates:
                member_payment_dates[mp.member_id] = []
            member_payment_dates[mp.member_id].append(mp.payment.date)

    # Step 7: Calculate individual owed amounts
    owed = {}  # member_id -> amount owed (after fee calculation, before payments)

    # For non-family members, use individual fee
    for member in members:
        mid = member.member_id
        if member.family_id and member.family_id in family_map:
            continue
        else:
            owed[mid] = member_fees.get(mid, 0.0)

    # For family members, calculate proportional owed based on family cap
    for family in families:
        fid = family['family_id']
        members_in_family = [m for m in members if m.family_id == fid]
        total_individual_fees = sum(member_fees.get(m.member_id, 0.0) for m in members_in_family)

        if total_individual_fees == 0:
            continue

        # Get family obligation (capped at 260)
        family_obligation = min(total_individual_fees, 260.0)

        # Calculate proportional individual obligations
        for m in members_in_family:
            mid = m.member_id
            individual_fee = member_fees.get(mid, 0.0)
            if total_individual_fees > 0:
                proportional_fee = individual_fee / total_individual_fees * family_obligation
            else:
                proportional_fee = 0.0
            owed[mid] = round(proportional_fee, 2)

    # Step 8: Subtract payments from owed amounts
    for member in members:
        mid = member.member_id
        if member.family_id and member.family_id in family_map:
            # Family member: reduce proportionally based on family payments
            members_in_family = [m for m in members if m.family_id == member.family_id]
            total_individual_fees = sum(member_fees.get(m.member_id, 0.0) for m in members_in_family)
            family_obligation = min(total_individual_fees, 260.0) if total_individual_fees > 0 else 0

            if family_obligation > 0 and total_individual_fees > 0:
                member_share = member_fees.get(mid, 0.0) / total_individual_fees
                family_paid_amount = family_paid.get(member.family_id, 0.0)
                member_paid_amount = member_share * family_paid_amount
            else:
                member_paid_amount = 0.0
        else:
            member_paid_amount = member_paid.get(mid, 0.0)

        # Subtract payments from owed
        if mid in owed:
            owed[mid] = round(owed[mid] - member_paid_amount, 2)

    # Step 9: Apply reminder fees for members who haven't paid in time
    owed = apply_reminder_fees(owed, member_payment_dates)

    # Step 10: Generate reminder letters
    for member in members:
        mid = member.member_id
        if member.status == 'honorary':
            continue
        if mid not in owed or owed[mid] <= 0:
            continue

        # Determine if second reminder
        last_payment_date = member_payment_dates.get(mid)
        needs_second = False
        if last_payment_date is None:
            needs_second = True
        else:
            second_reminder_deadline = date(2026, 8, 1) + timedelta(days=30)
            if last_payment_date < second_reminder_deadline:
                needs_second = True

        letter_path = output_dir / ('reminder_' + mid + '.txt')
        if needs_second:
            write_reminder_letter(
                path=letter_path,
                member_id=mid,
                name=member.name,
                amount=owed[mid],
                is_second=True,
                email=member.email,
            )
        else:
            write_reminder_letter(
                path=letter_path,
                member_id=mid,
                name=member.name,
                amount=owed[mid],
                is_second=False,
                email=member.email,
            )

    # Step 11: Build owed list for CSV (only those with amount > 0)
    owed_list = []
    for member in members:
        mid = member.member_id
        if member.status == 'honorary':
            continue
        if mid in owed and owed[mid] > 0:
            from .models import MemberOwed
            owed_list.append(MemberOwed(member_id=mid, amount=round(owed[mid], 2)))

    # Step 12: Write owed.csv
    write_owed_csv(output_dir / 'owed.csv', owed_list)

    # Step 13: Generate yearly summary
    total_paid = sum(mp.payment.amount for mp in matched_payments)
    total_outstanding = sum(owed[mid] for mid in owed if owed[mid] > 0)

    summary = generate_yearly_summary(
        members=members,
        member_fees=member_fees,
        matched_payments=matched_payments,
        owed=owed,
        unmatched_payments=unmatched_payments,
        fee_year=fee_year,
    )

    summary.total_paid = total_paid
    summary.total_outstanding = total_outstanding

    write_yearly_summary(output_dir / 'yearly_summary.txt', summary)

    print('Processing complete. Output written to ' + str(output_dir))
