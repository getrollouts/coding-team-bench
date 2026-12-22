"""Generate the yearly summary report for the club fee management program."""

import os
from collections import defaultdict
from datetime import date
from kasse.models import Member, Payment


def generate_summary(members: list[Member], payments: list[Payment],
                     owed: dict[str, float], unmatched: list[Payment],
                     output_dir: str) -> None:
    """Generate the yearly summary report.

    The summary includes:
    - Total income per category (adult, child, student, pensioner)
    - Total amount still open (outstanding)
    - List of unmatched payments

    Args:
        members: List of all Member objects.
        payments: List of all Payment objects.
        owed: Dictionary mapping member_id to amount owed.
        unmatched: List of Payment objects that could not be matched.
        output_dir: The output directory path.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Categorize members and calculate expected income per category
    categories = {
        'adult': 0.0,
        'child': 0.0,
        'student': 0.0,
        'pensioner': 0.0
    }

    # Calculate total outstanding
    total_outstanding = 0.0

    # Build a member lookup
    member_lookup = {m.member_id: m for m in members}

    for member_id, amount_owed in owed.items():
        if amount_owed > 0:
            total_outstanding += amount_owed

    # Count members by category
    category_counts = defaultdict(int)
    for member in members:
        if member.status == 'honorary':
            continue
        elif member.status == 'student':
            category_counts['student'] += 1
        elif member.status == 'pensioner':
            category_counts['pensioner'] += 1
        elif member.status == 'regular':
            # Check if under 18 as of Dec 31, 2026
            if member.birth_date.replace(year=2026) > date(2026, 12, 31):
                category_counts['child'] += 1
            else:
                category_counts['adult'] += 1

    # Calculate expected income per category
    categories['adult'] = category_counts['adult'] * 120.0
    categories['child'] = category_counts['child'] * 60.0
    categories['student'] = category_counts['student'] * 80.0
    categories['pensioner'] = category_counts['pensioner'] * 80.0

    # Calculate total expected income
    total_expected = sum(categories.values())

    # Calculate actual total payments
    total_payments = sum(float(p.amount) for p in payments)
    total_paid = total_payments - total_outstanding

    # Generate the summary
    summary_lines = [
        "Jahresübersicht 2026",
        "=" * 40,
        "",
        "Einkommen nach Kategorien:",
        f"  Erwachsene: {categories['adult']:.2f} CHF",
        f"  Kinder/Jugendliche: {categories['child']:.2f} CHF",
        f"  Studierende: {categories['student']:.2f} CHF",
        f"  Pensionare: {categories['pensioner']:.2f} CHF",
        f"  Gesamt erwartet: {total_expected:.2f} CHF",
        "",
        f"Gesamteinnahmen: {total_payments:.2f} CHF",
        f"Noch offen: {total_outstanding:.2f} CHF",
        f"Bezahlt: {total_paid:.2f} CHF",
        "",
        "Nicht zugeordnete Zahlungen:",
    ]

    if unmatched:
        for payment in unmatched:
            summary_lines.append(
                f"  {payment.date} - {payment.amount:.2f} CHF von {payment.sender} "
                f"(Referenz: {payment.reference})"
            )
    else:
        summary_lines.append("  Keine")

    summary_lines.append("")
    summary_lines.append("Mitglieder mit offenem Betrag:")

    for member_id, amount_owed in sorted(owed.items()):
        if amount_owed > 0:
            member = member_lookup.get(member_id)
            name = member.name if member else member_id
            summary_lines.append(f"  {member_id} ({name}): {amount_owed:.2f} CHF")

    summary_content = "\n".join(summary_lines)

    summary_path = os.path.join(output_dir, "summary.txt")
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write(summary_content)
