"""
kasse.report – Generate yearly summary report.
"""
import os
from collections import defaultdict


def generate_report(members: list, payments: list, fees: dict, unmatched_payments: list, output_dir: str) -> None:
    """Generate yearly summary: income per category, still open, unmatched payments."""
    # Calculate income per category
    category_income = defaultdict(float)
    category_open = defaultdict(float)
    
    for m in members:
        fee = fees.get(m.member_id)
        if fee:
            actual = fee.actual_fee
            paid = fee.paid
            owed = max(0.0, actual - paid)
            
            # Categorize
            if m.status == "honorary":
                cat = "Honorary"
            elif m.status == "pensioner":
                cat = "Pensioner"
            elif m.status == "student":
                cat = "Student"
            else:
                # Check age
                birth_year = int(m.birth_date.split("-")[0])
                if 2026 - birth_year < 18:
                    cat = "Child/Teen"
                else:
                    cat = "Adult"
            
            category_income[cat] += paid
            category_open[cat] += owed
    
    # Calculate total income from bank payments
    total_income = sum(p.amount for p in payments)
    
    # Generate report content
    report = _generate_report_content(members, payments, fees, unmatched_payments, 
                                       category_income, category_open, total_income)
    
    # Write report file
    filepath = os.path.join(output_dir, "report.txt")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report)


def _generate_report_content(members, payments, fees, unmatched_payments,
                              category_income, category_open, total_income):
    """Generate the content of the yearly summary report."""
    lines = []
    lines.append("Jahresbericht 2026")
    lines.append("=" * 40)
    lines.append("")
    
    # Income per category
    lines.append("Einnahmen nach Kategorie:")
    lines.append("-" * 30)
    total_paid = 0.0
    for cat in sorted(category_income.keys()):
        lines.append(f"  {cat}: {category_income[cat]:.2f} CHF")
        total_paid += category_income[cat]
    lines.append(f"  Gesamt: {total_paid:.2f} CHF")
    lines.append("")
    
    # Still open
    lines.append("Offene Beträge:")
    lines.append("-" * 30)
    total_open = 0.0
    for cat in sorted(category_open.keys()):
        lines.append(f"  {cat}: {category_open[cat]:.2f} CHF")
        total_open += category_open[cat]
    lines.append(f"  Gesamt: {total_open:.2f} CHF")
    lines.append("")
    
    # Unmatched payments
    lines.append("Nicht zugeordnete Zahlungen:")
    lines.append("-" * 30)
    if unmatched_payments:
        for p in unmatched_payments:
            lines.append(f"  {p.date}: {p.amount:.2f} CHF von {p.sender} - {p.reference}")
    else:
        lines.append("  Keine nicht zugeordneten Zahlungen.")
    lines.append("")
    
    lines.append("=" * 40)
    lines.append("Ende des Berichts")
    
    return "\n".join(lines)
