"""Reading CSV files and writing output files."""
from __future__ import annotations
import csv
import os
import tempfile
from datetime import date
from .models import Member, BankPayment, MemberBalance


def read_members(path: str) -> list[Member]:
    """Read members.csv and return a list of Member objects."""
    members = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            member = Member(
                member_id=row["member_id"],
                name=row["name"],
                birth_date=date.fromisoformat(row["birth_date"]),
                address=row["address"],
                email=row["email"],
                joined=date.fromisoformat(row["joined"]),
                family_id=row.get("family_id", "").strip(),
                status=row["status"],
            )
            members.append(member)
    return members


def read_bank_payments(path: str) -> list[BankPayment]:
    """Read bank.csv and return a list of BankPayment objects."""
    payments = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            payment = BankPayment(
                date=date.fromisoformat(row["date"]),
                amount=float(row["amount"]),
                sender=row["sender"],
                reference=row["reference"],
            )
            payments.append(payment)
    return payments


def determine_reference_year(payments: list[BankPayment]) -> int:
    """Determine the reference year from bank payment dates."""
    if not payments:
        return 2026
    year_counts: dict[int, int] = {}
    for p in payments:
        y = p.date.year
        year_counts[y] = year_counts.get(y, 0) + 1
    return max(year_counts, key=year_counts.get)


def write_owed_csv(balances: dict[str, MemberBalance], output_dir: str) -> None:
    """Write owed.csv to output_dir using atomic write."""
    os.makedirs(output_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=output_dir, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["member_id", "amount"])
            for member_id, balance in sorted(balances.items()):
                amount_owed = round(balance.amount_owed, 2)
                if amount_owed > 0:
                    writer.writerow([member_id, f"{amount_owed:.2f}"])
        final_path = os.path.join(output_dir, "owed.csv")
        os.rename(tmp_path, final_path)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
