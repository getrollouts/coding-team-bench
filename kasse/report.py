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
    from kasse.fees import compute_member_fee, compute_family_effective_total
    from kasse.matching import _find_member_by_id_reference, _find_member_by_name
    from kasse.matching import _find_family_by_name, _find_family_by_sender
    import re

    # Build family lookup
    families = {}
    for m in members:
        if m.family_id:
            if m.family_id not in families:
                families[m.family_id] = []
            families[m.family_id].append(m)

    # Pre-compute individual fees
    member_fees = {}
    for member in members:
        member_fees[member.member_id] = compute_member_fee(member, reference_year)

    # Pre-compute family effective totals (capped at 260)
    family_effective_totals = {}
    for family_id, family_members in families.items():
        effective = compute_family_effective_total(family_members, reference_year)
        family_effective_totals[family_id] = effective

    unmatched_payments = []
    income_by_category = {}
    total_income = 0.0

    # Re-run matching logic to identify matched vs unmatched payments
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

            if family_id and family_id in families:
                family_members = families[family_id]
                # Use sum of individual fees as the denominator for proportional allocation
                family_total_individuals = sum(
                    member_fees[fm.member_id] for fm in family_members
                )
                if family_total_individuals > 0:
                    # Allocate family payment proportionally by individual fee
                    for fm in family_members:
                        individual_fee = member_fees[fm.member_id]
                        share = payment.amount * individual_fee / family_total_individuals
                        category = _get_category(fm)
                        income_by_category[category] = income_by_category.get(category, 0.0) + share
                    total_income += payment.amount
                else:
                    # If family total is 0 (e.g. all honorary), mark as unmatched
                    unmatched_payments.append(payment)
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
