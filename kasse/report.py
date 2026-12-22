"""Generating yearly summary report."""
from __future__ import annotations
import os
from .models import Member, MemberFee, MatchedPayment, MemberBalance


def generate_summary(
    members: list[Member],
    fees_map: dict[str, MemberFee],
    payment_map: dict[str, list[MatchedPayment]],
    balances: dict[str, MemberBalance],
    output_dir: str
) -> None:
    """Generate a yearly summary report in output_dir."""
    os.makedirs(output_dir, exist_ok=True)
    
    report = _build_summary_report(members, fees_map, payment_map, balances)
    filename = os.path.join(output_dir, "summary.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report)


def _build_summary_report(
    members: list[Member],
    fees_map: dict[str, MemberFee],
    payment_map: dict[str, list[MatchedPayment]],
    balances: dict[str, MemberBalance]
) -> str:
    """Build the yearly summary report text."""
    lines = []
    lines.append("=" * 60)
    lines.append("JAHRESZUSAMMENFASSUNG CLUB GEBÜHRENMANAGEMENT")
    lines.append("=" * 60)
    lines.append("")

    # Income per category
    lines.append("EINKOMMEN NACH KATEGORIE")
    lines.append("-" * 40)
    
    categories = {"regular": 0.0, "student": 0.0, "pensioner": 0.0, "honorary": 0.0}
    category_counts = {"regular": 0, "student": 0, "pensioner": 0, "honorary": 0}
    
    for member in members:
        status = member.status
        if status in categories:
            fee = fees_map[member.member_id].effective_fee
            categories[status] += fee
            category_counts[status] += 1
    
    for status, total in sorted(categories.items()):
        lines.append("  {}: {:.2f} CHF ({} Mitglieder)".format(
            status, total, category_counts[status]
        ))
    
    total_expected = sum(categories.values())
    lines.append("  GEsamt erwartet: {:.2f} CHF".format(total_expected))
    lines.append("")

    # Total paid
    total_paid = 0.0
    for mid, payments in payment_map.items():
        for matched in payments:
            total_paid += matched.individual_amounts.get(mid, 0.0)
    
    lines.append("GESAMTEINGANG")
    lines.append("-" * 40)
    lines.append("  Bezahlt: {:.2f} CHF".format(total_paid))
    lines.append("  Offen: {:.2f} CHF".format(total_expected - total_paid))
    lines.append("")

    # Open amounts
    lines.append("OFFENE BETRÄGE")
    lines.append("-" * 40)
    
    owed_members = []
    for mid, balance in sorted(balances.items()):
        if balance.amount_owed > 0:
            member = next((m for m in members if m.member_id == mid), None)
            name = member.name if member else mid
            owed_members.append((mid, name, balance.amount_owed))
            lines.append("  {}: {} - {:.2f} CHF".format(mid, name, balance.amount_owed))
    
    total_owed = sum(b[2] for b in owed_members)
    lines.append("  Total offen: {:.2f} CHF".format(total_owed))
    lines.append("")

    # Overpaid members
    overpaid = []
    for mid, balance in sorted(balances.items()):
        effective_fee = balance.effective_fee
        total_paid_member = balance.total_paid
        if total_paid_member > effective_fee:
            member = next((m for m in members if m.member_id == mid), None)
            name = member.name if member else mid
            overpaid.append((mid, name, total_paid_member - effective_fee))
    
    if overpaid:
        lines.append("ÜBERBEZAHLUNGEN")
        lines.append("-" * 40)
        for mid, name, amount in overpaid:
            lines.append("  {}: {} - {:.2f} CHF".format(mid, name, amount))
        lines.append("")

    return "\n".join(lines) + "\n"
