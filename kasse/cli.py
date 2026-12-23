"""cli.py - Command line entry point, wires all modules together."""

import sys
import os

from kasse.models import Member, Payment, MemberOwed, ReportData
from kasse.storage import load_members, load_payments, write_owed_csv, write_reminder_letter, write_report
from kasse.fees import compute_reference_year, compute_member_fee, compute_family_effective_total
from kasse.matching import match_payments
from kasse.reminders import generate_reminders
from kasse.report import build_report


def main(members_path, bank_path, output_dir):
    """Main entry point for the Club Fee Management System."""
    # 1. Load data
    members = load_members(members_path)
    payments = load_payments(bank_path)

    # 2. Determine reference year from payments
    reference_year = compute_reference_year(payments)

    # 3. Compute fees for each member
    member_fees = {}
    for member in members:
        fee = compute_member_fee(member, reference_year)
        member_fees[member.member_id] = fee

    # 4. Group members by family
    families = {}
    for member in members:
        if member.family_id:
            if member.family_id not in families:
                families[member.family_id] = []
            families[member.family_id].append(member)

    # 5. Compute effective family totals and proportional shares
    family_effective_totals = {}
    family_proportional_shares = {}
    for family_id, family_members in families.items():
        effective_total = compute_family_effective_total(family_members, reference_year)
        family_effective_totals[family_id] = effective_total
        family_total_individual = sum(member_fees[m.member_id] for m in family_members)
        shares = {}
        if family_total_individual > 0:
            for m in family_members:
                shares[m.member_id] = (member_fees[m.member_id] / family_total_individual) * effective_total
        else:
            for m in family_members:
                shares[m.member_id] = 0
        family_proportional_shares[family_id] = shares

    # 6. Match payments to members
    matched_payments = match_payments(payments, members, reference_year)

    # 7. Compute owed amounts
    owed_list = []
    for member in members:
        individual_fee = member_fees[member.member_id]
        individual_paid = matched_payments.get(member.member_id, 0.0)

        if member.family_id and member.family_id in families:
            proportional_share = family_proportional_shares[member.family_id].get(member.member_id, 0.0)
            owed = max(0.0, proportional_share - individual_paid)
        else:
            owed = max(0.0, individual_fee - individual_paid)

        if owed > 0:
            owed_list.append(MemberOwed(member_id=member.member_id, amount=round(owed, 2)))

    # 8. Generate reminders
    generate_reminders(owed_list, members, output_dir)

    # 9. Build report
    report = build_report(members, payments, matched_payments, owed_list, reference_year)

    # 10. Write outputs
    os.makedirs(output_dir, exist_ok=True)
    write_owed_csv(os.path.join(output_dir, "owed.csv"), owed_list)
    write_report(os.path.join(output_dir, "report.txt"), report)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: bash run.sh <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2], sys.argv[3])
