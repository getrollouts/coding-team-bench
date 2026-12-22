"""Yearly summary report generation."""

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from kasse.models import Payment, MemberBalance


def generate_summary(balances: dict[str, "MemberBalance"],
                     unmatched_payments: list["Payment"],
                     reference_date: date) -> str:
    """Generate the yearly summary report as a string.

    The report includes:
    - Total income per category (adults, children, students, pensioners)
    - Total amount still open (unpaid)
    - List of unmatched payments

    Args:
        balances: Dictionary mapping member_id to MemberBalance.
        unmatched_payments: List of payments that could not be matched.
        reference_date: The reference date for the report.

    Returns:
        The summary report as a formatted string.
    """
    # Categorize members
    categories = {
        "regular": {"income": 0.0, "owed": 0.0, "count": 0},
        "student": {"income": 0.0, "owed": 0.0, "count": 0},
        "pensioner": {"income": 0.0, "owed": 0.0, "count": 0},
        "honorary": {"income": 0.0, "owed": 0.0, "count": 0},
    }

    total_open = 0.0
    total_paid = 0.0
    total_fee = 0.0

    for balance in balances.values():
        status = balance.member.status
        if status in categories:
            categories[status]["income"] += balance.total_paid
            categories[status]["owed"] += max(0, balance.amount_owed)
            categories[status]["count"] += 1
        total_paid += balance.total_paid
        total_open += max(0, balance.amount_owed)
        total_fee += balance.total_fee

    lines = []
    lines.append("=" * 60)
    lines.append("JAHRESBERICHT - SPORTCLUB")
    lines.append(f"Referenzdatum: {reference_date.strftime('%Y-%m-%d')}")
    lines.append("=" * 60)
    lines.append("")
    lines.append("EINKOMMEN NACH KATEGORIE:")
    lines.append("-" * 40)
    for cat in ["regular", "student", "pensioner", "honorary"]:
        cat_name = {"regular": "Adults (regular)", "student": "Students", "pensioner": "Pensioners", "honorary": "Honorary"}[cat]
        data = categories[cat]
        lines.append(f"  {cat_name}: {data['income']:.2f} CHF ({data['count']} Mitglieder)")
    lines.append("")
    lines.append(f"GESAMTEINNAHMEN: {total_paid:.2f} CHF")
    lines.append("")
    lines.append("OFFENE BETRÄGE:")
    lines.append("-" * 40)
    lines.append(f"  Noch zu bezahlen: {total_open:.2f} CHF")
    lines.append("")
    lines.append("NICHT ZUGORDNETE ZAHLUNGEN:")
    lines.append("-" * 40)
    if unmatched_payments:
        for payment in unmatched_payments:
            lines.append(f"  {payment.date.strftime('%Y-%m-%d')} - {payment.amount:.2f} CHF von {payment.sender}: {payment.reference}")
    else:
        lines.append("  Keine nicht zugeordneten Zahlungen.")
    lines.append("")
    lines.append("=" * 60)
    lines.append("ENDE DES BERICHTS")
    lines.append("=" * 60)

    return "\n".join(lines)


def write_summary(balances: dict[str, "MemberBalance"],
                  unmatched_payments: list["Payment"],
                  output_dir: str, reference_date: date) -> str:
    """Write the yearly summary report to a file.

    Args:
        balances: Dictionary mapping member_id to MemberBalance.
        unmatched_payments: List of payments that could not be matched.
        output_dir: Directory to write the summary report.
        reference_date: The reference date for the report.

    Returns:
        Path to the written summary file.
    """
    import os
    summary_text = generate_summary(balances, unmatched_payments, reference_date)
    output_path = os.path.join(output_dir, "summary.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(summary_text)
    return output_path
