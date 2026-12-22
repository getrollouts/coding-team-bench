"""Generate yearly summary report."""

import os
from kasse.models import Member, MemberBalance, UnmatchedPayment


def _calculate_expected_income(members: list[Member], fee_year: int) -> dict[str, float]:
    """Calculate expected income per category.
    
    Categories: adults (regular 18+), children (regular under 18), students, pensioners
    """
    from kasse.fees import calculate_fee
    
    income = {
        "Erwachsene": 0.0,
        "Kinder/Jugendliche": 0.0,
        "Studierende": 0.0,
        "Pensionierte": 0.0,
    }
    
    for member in members:
        if member.status == "honorary":
            continue
        
        fee = calculate_fee(member, fee_year)
        
        if member.status == "regular":
            # Determine if adult or child based on age at fee_year Jan 1
            birth_year = member.birth_date.year
            if member.birth_date.month > 1 or (member.birth_date.month == 1 and member.birth_date.day > 1):
                age = fee_year - birth_year - 1
            else:
                age = fee_year - birth_year
            
            if age < 18:
                income["Kinder/Jugendliche"] += fee
            else:
                income["Erwachsene"] += fee
        elif member.status == "student":
            income["Studierende"] += fee
        elif member.status == "pensioner":
            income["Pensionierte"] += fee
    
    return income


def generate_summary(
    members: list[Member],
    balances: list[MemberBalance],
    unmatched: list[UnmatchedPayment],
    fee_year: int,
    output_dir: str,
) -> str:
    """Generate yearly summary text.

    Includes:
    - Income per category (adults, children, students, pensioners)
    - Amount still open (outstanding)
    - List of unmatched payments

    Args:
        members: List of all Member dataclass instances.
        balances: List of MemberBalance dataclass instances.
        unmatched: List of UnmatchedPayment dataclass instances.
        fee_year: The fee year (e.g., 2026).
        output_dir: Directory where summary.txt will be written.

    Returns:
        The summary content as a string.
    """
    from kasse.fees import calculate_fee

    # Calculate expected income per category
    income = _calculate_expected_income(members, fee_year)
    total_expected = sum(income.values())

    # Calculate total outstanding (sum of remaining amounts)
    total_outstanding = 0.0
    for balance in balances:
        if balance.remaining > 0:
            total_outstanding += balance.remaining

    # Total paid = total expected - total outstanding
    total_paid = total_expected - total_outstanding
    if total_paid < 0:
        total_paid = 0.0

    # Build the summary
    lines = []
    lines.append(f"Jahresbericht {fee_year}")
    lines.append("=" * 20)
    lines.append("")
    lines.append("Einnahmen nach Kategorie:")
    lines.append(f"  Erwachsene: {income['Erwachsene']:.1f} CHF")
    lines.append(f"  Kinder/Jugendliche: {income['Kinder/Jugendliche']:.1f} CHF")
    lines.append(f"  Studierende: {income['Studierende']:.1f} CHF")
    lines.append(f"  Pensionierte: {income['Pensionierte']:.1f} CHF")
    lines.append(f"  Gesamt: {total_expected:.1f} CHF")
    lines.append("")
    lines.append(f"Offene Beträge: {total_outstanding:.1f} CHF")
    lines.append("")

    # Unmatched payments section
    lines.append("Unmatched Payments:")
    if unmatched:
        for up in unmatched:
            payment = up.payment
            lines.append(
                f"  - {payment.sender}, {payment.amount:.2f} CHF, {payment.reference}"
            )
    else:
        lines.append("  Keine")
    lines.append("")

    summary = "\n".join(lines)

    # Write to output directory
    os.makedirs(output_dir, exist_ok=True)
    summary_path = os.path.join(output_dir, "summary.txt")
    with open(summary_path, "w", encoding="utf-8") as f:
        f.write(summary)

    return summary
