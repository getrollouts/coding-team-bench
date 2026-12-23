"""
kasse.storage – Read and write CSV files.
"""
import csv
from collections import OrderedDict
from kasse.models import Member, BankPayment, MemberFee


def load_members(path: str) -> list:
    """Read members CSV and return a list of Member objects."""
    members = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            member = Member(
                member_id=row["member_id"].strip(),
                name=row["name"].strip(),
                birth_date=row["birth_date"].strip(),
                address=row["address"].strip(),
                email=row["email"].strip(),
                joined=row["joined"].strip(),
                family_id=row["family_id"].strip() if row["family_id"] else "",
                status=row["status"].strip(),
            )
            members.append(member)
    return members


def load_bank_payments(path: str) -> list:
    """Read bank CSV and return a list of BankPayment objects."""
    payments = []
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            payment = BankPayment(
                date=row["date"].strip(),
                amount=float(row["amount"]),
                sender=row["sender"].strip(),
                reference=row["reference"].strip(),
            )
            payments.append(payment)
    return payments


def write_owed(path: str, owed_data: list) -> None:
    """Write owed.csv with header member_id,amount sorted by member_id."""
    # owed_data is a list of tuples (member_id, amount)
    # Sort by member_id
    owed_data_sorted = sorted(owed_data, key=lambda x: x[0])
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["member_id", "amount"])
        for member_id, amount in owed_data_sorted:
            writer.writerow([member_id, f"{amount:.2f}"])
