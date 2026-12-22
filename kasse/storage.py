"""CSV reading and writing for the sports club fee management system."""
import csv
import os
from kasse.models import Member, Payment, Reminder, Summary
from typing import List


def read_members(path: str) -> List[Member]:
    """Read members.csv and return a list of Member objects."""
    members = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            family_id = row.get('family_id', '').strip() or None
            member = Member(
                member_id=row['member_id'].strip(),
                name=row['name'].strip(),
                birth_date=row['birth_date'].strip(),
                address=row['address'].strip(),
                email=row['email'].strip(),
                joined=row['joined'].strip(),
                family_id=family_id,
                status=row['status'].strip(),
            )
            members.append(member)
    return members


def read_payments(path: str) -> List[Payment]:
    """Read bank.csv and return a list of Payment objects."""
    payments = []
    with open(path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            payment = Payment(
                date=row['date'].strip(),
                amount=float(row['amount'].strip()),
                sender=row['sender'].strip(),
                reference=row['reference'].strip(),
            )
            payments.append(payment)
    return payments


def write_owed_csv(path: str, owed_data: List[dict]) -> None:
    """Write owed.csv with columns member_id, amount. Sorted by member_id."""
    owed_data = sorted(owed_data, key=lambda x: x['member_id'])
    dir_path = os.path.dirname(path)
    if dir_path:
        os.makedirs(dir_path, exist_ok=True)
    tmp_path = path + '.tmp'
    with open(tmp_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['member_id', 'amount'])
        for item in owed_data:
            writer.writerow([item['member_id'], f"{item['amount']:.2f}"])
    os.rename(tmp_path, path)


def write_reminder_letters(path: str, reminders: List[Reminder]) -> None:
    """Write one .txt reminder letter per reminder into path/reminders/."""
    reminders_dir = os.path.join(path, 'reminders')
    os.makedirs(reminders_dir, exist_ok=True)
    for reminder in reminders:
        letter_path = os.path.join(reminders_dir, f"{reminder.member_id}.txt")
        with open(letter_path, 'w', encoding='utf-8') as f:
            f.write(f"Reminder {reminder.letter_number}\n")
            f.write(f"Dear {reminder.name},\n\n")
            f.write(f"You still owe an amount of {reminder.amount_owed:.2f}.\n\n")
            if reminder.letter_number == 2:
                f.write(f"A second reminder fee of {reminder.second_reminder_fee:.2f} has been added.\n\n")
            f.write("Please make your payment as soon as possible.\n\n")
            f.write("Kind regards,\n")
            f.write("Sports Club Treasurer\n")


def write_summary(path: str, summary: Summary) -> None:
    """Write summary.txt to path/summary.txt."""
    dir_path = os.path.dirname(path)
    if dir_path:
        os.makedirs(dir_path, exist_ok=True)
    tmp_path = path + '.tmp'
    with open(tmp_path, 'w', encoding='utf-8') as f:
        f.write("Yearly Summary\n")
        f.write("==============\n\n")
        f.write("Income by category:\n")
        for category, amount in summary.income_by_category.items():
            f.write(f"  {category}: {amount:.2f}\n")
        f.write(f"\nTotal income: {summary.total_income:.2f}\n")
        f.write(f"Total owed: {summary.total_owed:.2f}\n\n")
        f.write("Unmatched payments:\n")
        if summary.unmatched_payments:
            for payment in summary.unmatched_payments:
                f.write(f"  {payment}\n")
        else:
            f.write("  None\n")
    os.rename(tmp_path, path)
