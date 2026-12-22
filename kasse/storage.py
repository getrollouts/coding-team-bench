"""CSV reading and writing for the Club Fee Management System."""
import csv
from datetime import date
from typing import List, Dict
from .models import Member, BankPayment, ReminderLetter, YearlySummary


def read_members(path: str) -> List[Member]:
    """Read members CSV and return list of Member objects."""
    members: List[Member] = []
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            member = Member(
                member_id=row.get('member_id', ''),
                name=row.get('name', ''),
                birth_date=date.fromisoformat(row['birth_date']),
                address=row.get('address', ''),
                email=row.get('email', ''),
                joined=date.fromisoformat(row['joined']),
                family_id=row.get('family_id', ''),
                status=row.get('status', 'regular'),
            )
            members.append(member)
    return members


def read_bank_payments(path: str) -> List[BankPayment]:
    """Read bank CSV and return list of BankPayment objects."""
    payments: List[BankPayment] = []
    with open(path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                amount = float(row['amount'])
                if amount < 0:
                    print(f"Warning: skipping negative payment amount {amount} on {row.get('date', 'unknown')}")
                    continue
            except (ValueError, KeyError):
                amount = 0.0
            payment = BankPayment(
                date=date.fromisoformat(row['date']),
                amount=amount,
                sender=row.get('sender', ''),
                reference=row.get('reference', ''),
            )
            payments.append(payment)
    # Sort by date (chronological order)
    payments.sort(key=lambda p: p.date)
    return payments


def _format_amount(amount: float) -> str:
    """Format a float amount for CSV output.
    
    Strips trailing zeros after the decimal point.
    Examples: 120.00 -> '120', 22.50 -> '22.5', 22.55 -> '22.55'
    """
    amount = round(amount, 2)
    formatted = f"{amount:.2f}"
    if '.' in formatted:
        formatted = formatted.rstrip('0').rstrip('.')
    return formatted


def write_owed_csv(path: str, owed: Dict[str, float]) -> None:
    """Write owed.csv with columns member_id, amount. Sorted by member_id.
    Only includes members with amount > 0."""
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for member_id in sorted(owed.keys()):
            amount = owed[member_id]
            if amount > 0:
                writer.writerow([member_id, _format_amount(amount)])


def write_reminder_letter(path: str, letter: ReminderLetter) -> None:
    """Write a reminder letter as a text file."""
    with open(path, 'w', encoding='utf-8') as f:
        f.write(letter.content)


def write_summary(path: str, summary: YearlySummary) -> None:
    """Write the yearly summary as a text file."""
    with open(path, 'w', encoding='utf-8') as f:
        f.write("=== Yearly Summary ===\n\n")
        
        f.write("Income by Category:\n")
        for category, amount in sorted(summary.income_by_category.items()):
            f.write(f"  {category}: {amount:.2f}\n")
        f.write("\n")
        
        f.write(f"Total Expected: {summary.total_expected:.2f}\n")
        f.write(f"Total Received: {summary.total_received:.2f}\n")
        f.write(f"Total Outstanding: {summary.total_outstanding:.2f}\n")
        f.write("\n")
        
        f.write("Family Summaries:\n")
        for fam in summary.family_summaries:
            f.write(f"  Family {fam.get('family_id', 'N/A')}:\n")
            f.write(f"    Expected: {fam.get('expected', 0):.2f}\n")
            f.write(f"    Received: {fam.get('received', 0):.2f}\n")
            f.write(f"    Outstanding: {fam.get('outstanding', 0):.2f}\n")
        f.write("\n")
        
        f.write("Unmatched Payments:\n")
        if summary.unmatched_payments:
            for payment in summary.unmatched_payments:
                f.write(f"  {payment.date}: {payment.amount:.2f} from {payment.sender} - {payment.reference}\n")
        else:
            f.write("  None\n")
