"""CSV reading and writing for the kassenprogramm."""

import csv
from datetime import date

from kasse.models import Member, Payment, MemberBalance


def read_members(path: str) -> list[Member]:
    """Read the members CSV file and return a list of Member objects.

    Args:
        path: Path to the members CSV file.

    Returns:
        List of Member objects.
    """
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
                family_id=row["family_id"] if row["family_id"] else None,
                status=row["status"],
            )
            members.append(member)
    return members


def read_payments(path: str) -> list[Payment]:
    """Read the bank payments CSV file and return a list of Payment objects.

    Args:
        path: Path to the bank payments CSV file.

    Returns:
        List of Payment objects.
    """
    payments = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            payment = Payment(
                date=date.fromisoformat(row["date"]),
                amount=float(row["amount"]),
                sender=row["sender"],
                reference=row["reference"],
            )
            payments.append(payment)
    return payments


def write_owed_csv(path: str, balances: list[MemberBalance]) -> None:
    """Write the owed.csv file with member_id and amount columns.

    Only members who still owe money (amount_owed > 0) are included.

    Args:
        path: Path to write the owed.csv file.
        balances: List of MemberBalance objects.
    """
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["member_id", "amount"])
        for balance in balances:
            if balance.amount_owed > 0:
                writer.writerow([balance.member.member_id, balance.amount_owed])


def write_reminder_letter(path: str, balance: MemberBalance, reminder_number: int, current_date: date) -> None:
    """Write a reminder letter text file for a member.

    Args:
        path: Path to write the reminder letter.
        balance: The MemberBalance for this member.
        reminder_number: 1 for first reminder, 2 for second.
        current_date: The current date.
    """
    member = balance.member
    fee = balance.total_fee
    paid = balance.total_paid
    owed = balance.amount_owed

    if reminder_number == 1:
        subject = "Erinnerung 1: Mitgliedsbeitrag fällig"
        body = (
            f"Sehr geehrte(r) {member.name},\n"
            f"\n"
            f"wir möchten Sie freundlich daran erinnern, dass Ihr Mitgliedsbeitrag "
            f"für das Jahr in Höhe von {fee:.2f} CHF noch nicht bezahlt wurde. "
            f"Bitte überweisen Sie den Betrag von {owed:.2f} CHF "
            f"baldmöglichst auf unser Konto.\n"
            f"\n"
            f"Vielen Dank für Ihre rasche Bearbeitung.\n"
            f"\n"
            f"Freundliche Grüsse\n"
            f"Ihr Verein"
        )
    else:
        subject = "Erinnerung 2: Mitgliedsbeitrag mit 10 CHF Gebühr"
        body = (
            f"Sehr geehrte(r) {member.name},\n"
            f"\n"
            f"da wir leider bis heute keine Zahlung erhalten haben, "
            f"müssen wir Sie daran erinnern, dass Ihr Mitgliedsbeitrag "
            f"für das Jahr in Höhe von {fee:.2f} CHF noch immer nicht bezahlt wurde. "
            f"Zusätzlich wird eine Gebühr von 10.00 CHF erhoben. "
            f"Es steht nun ein Gesamtbetrag von {owed:.2f} CHF offen. "
            f"Bitte überweisen Sie den Betrag unverzüglich.\n"
            f"\n"
            f"Wir bitten um baldmögliche Regelung.\n"
            f"\n"
            f"Freundliche Grüsse\n"
            f"Ihr Verein"
        )

    with open(path, "w", encoding="utf-8") as f:
        f.write(f"Betreff: {subject}\n")
        f.write(f"Datum: {current_date.isoformat()}\n")
        f.write(f"\n")
        f.write(body)
        f.write("\n")


def write_summary_report(path: str, balances: list[MemberBalance],
                         unmatched_payments: list[Payment],
                         reference_date: date) -> None:
    """Write the yearly summary report.

    Args:
        path: Path to write the summary report.
        balances: List of MemberBalance objects.
        unmatched_payments: List of payments that could not be matched.
        reference_date: The reference date for the report.
    """
    # Compute totals by category
    total_income_regular = 0.0
    total_income_student = 0.0
    total_income_pensioner = 0.0
    total_income_honorary = 0.0
    total_open = 0.0
    total_paid = 0.0

    for balance in balances:
        status = balance.member.status
        if status == "regular":
            total_income_regular += balance.total_paid
        elif status == "student":
            total_income_student += balance.total_paid
        elif status == "pensioner":
            total_income_pensioner += balance.total_paid
        elif status == "honorary":
            total_income_honorary += balance.total_paid
        total_open += balance.amount_owed
        total_paid += balance.total_paid

    with open(path, "w", encoding="utf-8") as f:
        f.write("Jahresübersicht\n")
        f.write("=" * 40 + "\n")
        f.write(f"Datum: {reference_date.isoformat()}\n")
        f.write("\n")
        f.write("Einnahmen nach Kategorie:\n")
        f.write(f"  Erwachsene: {total_income_regular:.2f} CHF\n")
        f.write(f"  Studierende: {total_income_student:.2f} CHF\n")
        f.write(f"  Pensionäre: {total_income_pensioner:.2f} CHF\n")
        f.write(f"  Ehrenmitglieder: {total_income_honorary:.2f} CHF\n")
        f.write(f"  Gesamteinnahmen: {total_paid:.2f} CHF\n")
        f.write("\n")
        f.write(f"Noch offene Beträge: {total_open:.2f} CHF\n")
        f.write("\n")
        f.write("Nicht zugeordnete Zahlungen:\n")
        if unmatched_payments:
            for payment in unmatched_payments:
                f.write(f"  {payment.date.isoformat()}: {payment.amount:.2f} CHF "
                        f"von {payment.sender} - {payment.reference}\n")
        else:
            f.write("  Keine\n")
