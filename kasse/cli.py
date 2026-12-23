"""CLI entry point: wire all modules together and write outputs."""

from kasse import storage
from kasse import fees
from kasse import matching
from kasse import reminders
from kasse import report


def main(members_path: str, bank_path: str, output_dir: str) -> None:
    """Main entry point. Called by run.sh.

    Args:
        members_path: Path to members CSV file.
        bank_path: Path to bank payments CSV file.
        output_dir: Directory for output files.
    """
    members = storage.load_members(members_path)
    payments = storage.load_payments(bank_path)
    family_fees = fees.compute_family_fees(members)
    member_fees = fees.compute_member_fees(members, family_fees)
    individual_paid, family_paid, unmatched = matching.match_payments(
        payments, members, family_fees
    )
    letters = reminders.generate_reminders(members, member_fees, individual_paid)
    summary = report.generate_summary(
        members, member_fees, individual_paid, family_paid, unmatched
    )

    # Compute owed amounts
    # Build family member counts for distribution
    family_member_count: dict[str, int] = {}
    for fid, ff in family_fees.items():
        family_member_count[fid] = len(ff.members)

    owed: dict[str, float] = {}
    for m in members:
        fee = member_fees[m.member_id]
        paid = individual_paid.get(m.member_id, 0.0)
        # Add family payment share if member has a family with family payments
        if m.family_id and m.family_id in family_paid:
            paid += family_paid[m.family_id] / family_member_count[m.family_id]
        remaining = max(0.0, round(fee - paid, 2))
        owed[m.member_id] = remaining

    storage.write_owed_csv(output_dir, owed)
    storage.write_reminder_letters(output_dir, letters)
    storage.write_summary_txt(output_dir, summary)


if __name__ == "__main__":
    import sys
    main(sys.argv[1], sys.argv[2], sys.argv[3])
