"""Report module: generates the yearly summary report."""

from .models import BankPayment, MatchedPayment, Member, YearlySummary


def calculate_income_by_category(members, member_fees, matched_payments):
    """Calculate income per category (adult, child, student, pensioner).

    Args:
        members: All members.
        member_fees: Dictionary of member_id -> fee amount.
        matched_payments: All matched payments.

    Returns:
        Dictionary mapping category to total income.
    """
    income = {
        "adult": 0.0,
        "child": 0.0,
        "student": 0.0,
        "pensioner": 0.0,
    }

    # Build a map of member_id -> status
    member_status = {}
    member_age_category = {}
    for m in members:
        member_status[m.member_id] = m.status

    # Build a map of member_id -> amount paid from matched payments
    member_paid = {}
    family_paid = {}
    for mp in matched_payments:
        if mp.member_id is not None:
            member_paid[mp.member_id] = member_paid.get(mp.member_id, 0) + mp.payment.amount
        if mp.family_id is not None:
            family_paid[mp.family_id] = family_paid.get(mp.family_id, 0) + mp.payment.amount

    # For family members, distribute family payments proportionally
    # First, get family members
    family_members = {}
    for m in members:
        if m.family_id is not None:
            if m.family_id not in family_members:
                family_members[m.family_id] = []
            family_members[m.family_id].append(m)

    # Calculate income by category based on what was paid
    for m in members:
        status = m.status
        if status == "honorary":
            continue

        # Determine what category this member falls into
        if status == "student":
            cat = "student"
        elif status == "pensioner":
            cat = "pensioner"
        else:
            # regular status - check if child or adult based on fee
            fee = member_fees.get(m.member_id, 0)
            if fee <= 60:
                cat = "child"
            else:
                cat = "adult"

        # Get paid amount for this member
        paid = 0.0
        if m.family_id is not None:
            # For family members, calculate proportional share
            fee = member_fees.get(m.member_id, 0)
            family_total_fee = sum(member_fees.get(fm.member_id, 0) for fm in family_members.get(m.family_id, []))
            family_total_paid = family_paid.get(m.family_id, 0)
            if family_total_fee > 0:
                paid = (fee / family_total_fee) * family_total_paid
        else:
            paid = member_paid.get(m.member_id, 0)

        # Cap at the fee amount (overpayments don't add to income)
        fee = member_fees.get(m.member_id, 0)
        if paid > fee:
            paid = fee

        income[cat] = income.get(cat, 0.0) + paid

    return income


def calculate_total_outstanding(owed):
    """Calculate the total outstanding amount.

    Args:
        owed: Dictionary of member_id -> amount owed.

    Returns:
        Total outstanding amount.
    """
    return round(sum(v for v in owed.values() if v > 0), 2)


def generate_yearly_summary(members, member_fees, matched_payments, owed, unmatched_payments, fee_year):
    """Generate the yearly summary report.

    Args:
        members: All members.
        member_fees: Dictionary of member_id -> fee amount.
        matched_payments: All matched payments.
        owed: Dictionary of member_id -> amount still owed.
        unmatched_payments: Payments that could not be matched.
        fee_year: The fee year.

    Returns:
        A YearlySummary object.
    """
    income = calculate_income_by_category(members, member_fees, matched_payments)
    total_outstanding = calculate_total_outstanding(owed)

    # Calculate total paid
    total_paid = 0.0
    for mp in matched_payments:
        total_paid += mp.payment.amount

    # Build unmatched payment descriptions
    unmatched_desc = []
    for p in unmatched_payments:
        unmatched_desc.append("%.2f CHF from %s (%s)" % (p.amount, p.sender, p.reference))

    summary = YearlySummary(
        fee_year=fee_year,
        income_adults=income.get("adult", 0.0),
        income_children=income.get("child", 0.0),
        income_students=income.get("student", 0.0),
        income_pensioners=income.get("pensioner", 0.0),
        total_paid=round(total_paid, 2),
        total_outstanding=total_outstanding,
        unmatched_payments=unmatched_desc,
    )

    return summary
