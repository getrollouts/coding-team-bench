"""Command-line entry point for the club fee calculation program."""
import sys
import os
from typing import List

from kasse.models import Member, Payment, FeeInfo, MatchedPayment, UnmatchedPayment
from kasse.storage import read_members, read_payments, write_owed, write_reminders, write_summary
from kasse.fees import calculate_fee, apply_family_cap, apply_payments
from kasse.matching import match_payments
from kasse.report import generate_summary
from kasse.reminders import generate_reminders


def main() -> None:
    """Main entry point.

    Usage: python -m kasse <members.csv> <bank.csv> <output_dir>

    Steps:
    1. Read members and payments from CSV files
    2. Calculate base fees for each member
    3. Apply family cap
    4. Match bank payments to members/families
    5. Apply payments to reduce owed amounts
    6. Write owed.csv
    7. Generate reminder letters
    8. Generate yearly summary
    """
    if len(sys.argv) != 4:
        print("Usage: python -m kasse <members.csv> <bank.csv> <output_dir>")
        sys.exit(1)

    members_path = sys.argv[1]
    bank_path = sys.argv[2]
    output_dir = sys.argv[3]

    # 1. Read data
    members: List[Member] = read_members(members_path)
    payments: List[Payment] = read_payments(bank_path)

    # 2. Calculate base fees
    fee_infos: List[FeeInfo] = []
    for m in members:
        base_fee = calculate_fee(m)
        fee_infos.append(FeeInfo(
            member_id=m.member_id,
            base_fee=base_fee,
            family_id=m.family_id,
            effective_fee=0.0,
            owed=0.0,
        ))

    # 3. Apply family cap
    fee_infos = apply_family_cap(fee_infos)

    # 4. Match payments
    matched: List[MatchedPayment] = match_payments(payments, members)

    # Separate matched and unmatched
    matched_payments_list = [mp for mp in matched if mp.member_id is not None or mp.family_id is not None]
    unmatched_list = []
    for mp in matched:
        if mp.member_id is None and mp.family_id is None:
            unmatched_list.append(UnmatchedPayment(
                payment=mp.payment,
                reason="No matching member or family found"
            ))

    # 5. Apply payments
    fee_infos = apply_payments(fee_infos, matched_payments_list)

    # 6. Write owed.csv
    write_owed(os.path.join(output_dir, 'owed.csv'), fee_infos)

    # 7. Generate reminder letters
    payments_by_member = {}
    for mp in matched:
        if mp.member_id:
            payments_by_member.setdefault(mp.member_id, []).append(mp.payment)
    generate_reminders(fee_infos, payments_by_member, output_dir)

    # 8. Generate yearly summary
    generate_summary(fee_infos, matched_payments_list, unmatched_list, output_dir)


if __name__ == '__main__':
    main()
