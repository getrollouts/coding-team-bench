"""Report module: generate yearly summary report."""

import os
from decimal import Decimal
from typing import Dict, List

from .models import BankPayment, Member, UnmatchedPayment


def generate_report(
    members: List[Member],
    payments: List[BankPayment],
    fee_map: dict,
    paid_map: dict,
    unmatched: list,
    output_dir: str,
) -> None:
    """Generate a yearly summary report.

    Args:
        members: list of Member objects.
        payments: list of BankPayment objects.
        fee_map: dict from calculate_fees, {member_id: owed}.
        paid_map: dict from match_payments, {member_id: paid}.
        unmatched: list of UnmatchedPayment objects.
        output_dir: directory where report.txt is written.

    The report contains:
        - Income per category (adult, child, student, pensioner, honorary).
        - Total amount still open.
        - List of unmatched payments.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Build a lookup for members by ID
    member_lookup = {m.member_id: m for m in members}

    # Calculate income per category
    # We need to categorize members by their fee category
    category_income = {
        'adult': Decimal('0'),
        'child': Decimal('0'),
        'student': Decimal('0'),
        'pensioner': Decimal('0'),
        'honorary': Decimal('0'),
    }

    # Calculate total income from payments
    total_income = Decimal('0')

    # For each member, determine their category and income
    for member in members:
        fee = fee_map.get(member.member_id, Decimal('0'))
        paid = paid_map.get(member.member_id, Decimal('0'))
        actual_paid = min(paid, fee)  # Cap at owed amount
        total_income += actual_paid

        # Categorize based on status and fee
        if member.status == 'honorary':
            category_income['honorary'] += actual_paid
        elif member.status == 'student':
            category_income['student'] += actual_paid
        elif member.status == 'pensioner':
            category_income['pensioner'] += actual_paid
        else:
            # Check age for child/adult
            from datetime import date
            birth = member.birth_date
            year_str = birth.split('-')[0]
            month_str = birth.split('-')[1]
            day_str = birth.split('-')[2]
            try:
                birth_date = date(int(year_str), int(month_str), int(day_str))
                # We need the reference year - use the year from payments
                if payments:
                    ref_year = int(payments[0].date.split('-')[0])
                else:
                    ref_year = date.today().year
                age = ref_year - birth_date.year
                if (ref_year, birth_date.month, birth_date.day) > (ref_year, birth_date.month, birth_date.day):
                    pass  # birthday not yet reached this year
                # Age is simply ref_year - birth_year for simplicity
                # Actually we need to check if birthday has passed
                birthday_this_year = date(ref_year, birth_date.month, birth_date.day)
                if birthday_this_year > date(ref_year, 1, 1):
                    # Birthday this year is after Jan 1, check if it's before end of year
                    pass
                # Simple age calculation
                if birthday_this_year <= date(ref_year, 12, 31):
                    age = ref_year - birth_date.year
                    if birthday_this_year > date(ref_year, 12, 31):
                        age -= 1
                else:
                    age = ref_year - birth_date.year - 1

                if age < 18:
                    category_income['child'] += actual_paid
                else:
                    category_income['adult'] += actual_paid
            except (ValueError, IndexError):
                category_income['adult'] += actual_paid

    # Calculate total still open
    total_open = Decimal('0')
    for member in members:
        fee = fee_map.get(member.member_id, Decimal('0'))
        paid = paid_map.get(member.member_id, Decimal('0'))
        owed = max(fee - paid, Decimal('0'))
        total_open += owed

    # Build the report
    lines = []
    lines.append("Yearly Summary Report")
    lines.append("=" * 40)
    lines.append("")
    lines.append("Income per Category:")
    lines.append(f"  Adult:    {category_income['adult']:.2f} CHF")
    lines.append(f"  Child:    {category_income['child']:.2f} CHF")
    lines.append(f"  Student:  {category_income['student']:.2f} CHF")
    lines.append(f"  Pensioner:{category_income['pensioner']:.2f} CHF")
    lines.append(f"  Honorary: {category_income['honorary']:.2f} CHF")
    lines.append("")
    lines.append(f"Total Income: {total_income:.2f} CHF")
    lines.append(f"Total Still Open: {total_open:.2f} CHF")
    lines.append("")
    lines.append("Unmatched Payments:")
    if unmatched:
        for up in unmatched:
            lines.append(f"  {up.payment.amount:.2f} CHF from {up.payment.sender}: {up.payment.reference} ({up.reason})")
    else:
        lines.append("  None")
    lines.append("")

    report_content = "\n".join(lines)

    # Write the report file
    filepath = os.path.join(output_dir, "report.txt")
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(report_content)
