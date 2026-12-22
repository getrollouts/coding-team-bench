"""Report module: generates the yearly summary report."""

import os
from datetime import date

from kasse.models import MatchedPayment, Member, Payment


def generate_yearly_summary(owed, matched, members, output_dir):
    """Generate the yearly summary report."""
    member_map = {m.member_id: m for m in members}

    # Compute income by category
    income_by_category = {
        "adult": 0.0,
        "child": 0.0,
        "student": 0.0,
        "pensioner": 0.0,
        "family": 0.0,
    }

    # Track payments per member for category classification
    payments_per_member = {}
    for mp in matched:
        if mp.is_unmatched:
            continue
        for mid in mp.member_ids:
            if mid not in payments_per_member:
                payments_per_member[mid] = 0.0
            payments_per_member[mid] += mp.payment.amount

    # Categorize payments based on member status
    for member_id, total_paid in payments_per_member.items():
        member = member_map.get(member_id)
        if member is None:
            continue
        status = member.status
        if status == "honorary":
            continue
        if member.family_id:
            income_by_category["family"] += total_paid
        else:
            if status == "student":
                income_by_category["student"] += total_paid
            elif status == "pensioner":
                income_by_category["pensioner"] += total_paid
            else:
                # regular - check age
                today = date.today()
                age = today.year - member.birth_date.year - (
                    (today.month, today.day) < (member.birth_date.month, member.birth_date.day)
                )
                if age < 18:
                    income_by_category["child"] += total_paid
                else:
                    income_by_category["adult"] += total_paid

    # Outstanding balance
    outstanding_balance = sum(amt for amt in owed.values() if amt > 0)

    # Unmatched payments
    unmatched_payments = []
    for mp in matched:
        if mp.is_unmatched:
            unmatched_payments.append(mp.payment)

    report_data = {
        "income_by_category": income_by_category,
        "outstanding_balance": outstanding_balance,
        "unmatched_payments": unmatched_payments,
    }

    report_path = os.path.join(output_dir, "summary.txt")
    _write_summary_report(report_path, report_data)

    return report_path


def _write_summary_report(path, report_data):
    """Write the summary report to a file."""
    with open(path, "w") as f:
        f.write("=== Yearly Summary Report ===\n\n")

        f.write("Income by Category:\n")
        income = report_data["income_by_category"]
        for category, amount in income.items():
            f.write(f"  {category}: {amount:.2f} CHF\n")
        f.write(f"  Total income: {sum(income.values()):.2f} CHF\n\n")

        f.write(f"Outstanding Balance: {report_data['outstanding_balance']:.2f} CHF\n\n")

        f.write("Unmatched Payments:\n")
        unmatched = report_data["unmatched_payments"]
        if not unmatched:
            f.write("  (none)\n")
        else:
            for payment in unmatched:
                f.write(
                    f"  {payment.date} - {payment.amount:.2f} CHF from {payment.sender}: {payment.reference}\n"
                )
        f.write("\n=== End of Report ===\n")
