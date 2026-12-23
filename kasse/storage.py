"""Reading and writing CSV files for the club fee calculation program."""
import csv
import os
from datetime import date
from typing import List

from kasse.models import Member, Payment, FeeInfo, MatchedPayment, UnmatchedPayment


def read_members(path: str) -> List[Member]:
    """Read members.csv and return a list of Member objects.

    Expected columns: member_id, name, birth_date, address, email, joined, family_id, status
    """
    members = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            members.append(Member(
                member_id=row['member_id'].strip(),
                name=row['name'].strip(),
                birth_date=date.fromisoformat(row['birth_date'].strip()),
                address=row['address'].strip(),
                email=row['email'].strip(),
                joined=date.fromisoformat(row['joined'].strip()),
                family_id=row.get('family_id', '').strip() or None,
                status=row['status'].strip(),
            ))
    return members


def read_payments(path: str) -> List[Payment]:
    """Read bank.csv and return a list of Payment objects.

    Expected columns: date, amount, sender, reference
    """
    payments = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payments.append(Payment(
                date=date.fromisoformat(row['date'].strip()),
                amount=float(row['amount'].strip()),
                sender=row['sender'].strip(),
                reference=row['reference'].strip(),
            ))
    return payments


def write_owed(path: str, fee_infos: List[FeeInfo]) -> None:
    """Write owed.csv with columns member_id,amount.

    Only includes members with amount > 0. Sorted by member_id.
    """
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for fi in sorted(fee_infos, key=lambda x: x.member_id):
            if fi.owed > 0.004:
                writer.writerow([fi.member_id, f"{fi.owed:.2f}"])


def write_reminders(output_dir: str, fee_infos: List[FeeInfo],
                    payments_by_member: dict) -> List[str]:
    """Write reminder letter files for members who owe money.

    Returns list of filenames created.
    """
    os.makedirs(output_dir, exist_ok=True)
    filenames = []
    for fi in sorted(fee_infos, key=lambda x: x.member_id):
        if fi.owed > 0.004:
            fname = os.path.join(output_dir, f"{fi.member_id}_reminder.txt")
            with open(fname, 'w', encoding='utf-8') as f:
                f.write(f"Reminder for {fi.member_id}\n")
                f.write(f"Amount owed: {fi.owed:.2f}\n")
            filenames.append(fname)
    return filenames


def write_summary(output_dir: str, fee_infos: List[FeeInfo],
                  matched: List[MatchedPayment],
                  unmatched: List[UnmatchedPayment]) -> None:
    """Write yearly summary file.

    Includes: income per category, amount still open, list of unmatched payments.
    """
    os.makedirs(output_dir, exist_ok=True)
    summary_path = os.path.join(output_dir, 'summary.txt')
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write("Yearly Summary\n")
        f.write("=" * 40 + "\n")
        total_open = sum(fi.owed for fi in fee_infos if fi.owed > 0.004)
        f.write(f"Total still open: {total_open:.2f}\n")
        f.write(f"Matched payments: {len(matched)}\n")
        f.write(f"Unmatched payments: {len(unmatched)}\n")
        f.write("\nUnmatched payments:\n")
        for up in unmatched:
            f.write(f"  {up.payment.date}: {up.payment.amount:.2f} - {up.payment.reference}\n")
