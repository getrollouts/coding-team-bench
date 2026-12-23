"""report.py - Build the yearly summary report."""

from kasse.models import Member, MemberOwed, Payment, ReportData


def _get_category(member):
    """Get the fee category for a member."""
    if member.status == "honorary":
        return "honorary"
    elif member.status == "student":
        return "student"
    elif member.status == "pensioner":
        return "pensioner"
    else:
        return "regular"


def build_report(members, payments, matched_payments, owed, reference_year):
    """Build the yearly summary report data.

    Computes:
    - unmatched_payments: payments that could not be matched
    - total_income: sum of all matched payments
    - total_outstanding: sum of all owed amounts
    - income_by_category: income grouped by fee category
    """
    from kasse.fees import compute_member_fee

    unmatched_payments = []
    income_by_category = {}
    total_income = 0.0

    # Re-run matching logic to identify matched vs unmatched payments
    from kasse.matching import _find_member_by_id_reference, _find_member_by_name
    from kasse.matching import _find_family_by_name, _find_family_by_sender
    import re

    for payment in payments:
        # Priority 1: M### in reference
        member = _find_member_by_id_reference(payment.reference, members)
        if member:
            category = _get_category(member)
            income_by_category[category] = income_by_category.get(category, 0.0) + payment.amount
            total_income += payment.amount
            continue

        ref_lower = payment.reference.lower()
        if "familie" in ref_lower:
            family_id = _find_family_by_name(payment.reference, members)
            if not family_id:
                family_id = _find_family_by_sender(payment.sender, members)

            if family_id:
                family_members = [m for m in members if m.family_id == family_id]
                if family_members:
                    for fm in family_members:
                        category = _get_category(fm)
                        individual_fee = compute_member_fee(fm, reference_year)
                        from kasse.fees import compute_family_effective_total
                        effective_total = compute_family_effective_total(family_members, reference_year)
                        if effective_total > 0:
                            share = payment.amount * individual_fee / effective_total
                        else:
                            share = 0.0
                        income_by_category[category] = income_by_category.get(category, 0.0) + share
                    total_income += payment.amount
                continue

        member = _find_member_by_name(payment.sender, members)
        if member:
            category = _get_category(member)
            income_by_category[category] = income_by_category.get(category, 0.0) + payment.amount
            total_income += payment.amount
            continue

        # Unmatched payment
        unmatched_payments.append(payment)

    total_outstanding = sum(o.amount for o in owed)

    report = ReportData(
        unmatched_payments=unmatched_payments,
        total_income=total_income,
        total_outstanding=total_outstanding,
        income_by_category=income_by_category,
    )
    return report
