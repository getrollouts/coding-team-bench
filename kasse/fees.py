"""Fee calculation for club members."""
from datetime import date
from typing import List

from kasse.models import Member, FeeInfo, MatchedPayment, CURRENT_YEAR


def calculate_fee(member: Member) -> float:
    """Calculate the base fee for a single member.

    Rules:
    - Honorary: 0
    - Under 18 on Jan 1 of CURRENT_YEAR: 60
    - Student or pensioner: 80
    - Adult (18+): 120
    - If joined after June 30 of CURRENT_YEAR: halve the fee
    """
    if member.status == 'honorary':
        return 0.0

    # Calculate age as of January 1 of CURRENT_YEAR
    jan1 = date(CURRENT_YEAR, 1, 1)
    birth = member.birth_date
    age = CURRENT_YEAR - birth.year
    if (birth.month, birth.day) > (jan1.month, jan1.day):
        age -= 1

    if age < 18:
        fee = 60.0
    elif member.status in ('student', 'pensioner'):
        fee = 80.0
    else:
        fee = 120.0

    # Half-fee for late joiners
    if member.joined.year == CURRENT_YEAR and member.joined.month >= 7:
        fee = fee / 2.0

    return fee


def apply_family_cap(fee_infos: List[FeeInfo]) -> List[FeeInfo]:
    """Apply the family cap of 260 to families.

    For each family (grouped by family_id), if the sum of base fees exceeds 260,
    reduce proportionally so the total is 260. Honorary members (fee 0) are excluded
    from the family calculation.

    Returns updated list of FeeInfo with effective_fee set.
    """
    # Group by family_id
    families = {}
    for fi in fee_infos:
        fid = fi.family_id
        if fid:
            families.setdefault(fid, []).append(fi)

    for fid, members in families.items():
        # Sum base fees of non-honorary members
        total = sum(m.base_fee for m in members)
        if total > 260.0:
            ratio = 260.0 / total
            for m in members:
                m.effective_fee = m.base_fee * ratio
        else:
            for m in members:
                m.effective_fee = m.base_fee

    # Members without family or with no family_id get effective_fee = base_fee
    for fi in fee_infos:
        if fi.family_id is None:
            fi.effective_fee = fi.base_fee

    return fee_infos


def apply_payments(fee_infos: List[FeeInfo],
                   matched_payments: List[MatchedPayment]) -> List[FeeInfo]:
    """Apply matched payments to reduce owed amounts.

    Family payments are distributed proportionally among family members.
    Individual payments are applied directly.

    The family cap of 260 limits the total family payment. Each member's
    owed amount after a family payment is: base_fee * (cap - family_payment) / cap,
    where cap = min(sum_base_fees, 260).

    Returns updated list of FeeInfo with owed set.
    """
    # Initialize owed to effective_fee
    for fi in fee_infos:
        fi.owed = fi.effective_fee

    # Group payments by family and member
    family_payments = {}  # family_id -> total amount
    member_payments = {}  # member_id -> total amount

    for mp in matched_payments:
        if mp.family_id:
            family_payments[mp.family_id] = (
                family_payments.get(mp.family_id, 0.0) + mp.payment.amount
            )
        elif mp.member_id:
            member_payments[mp.member_id] = (
                member_payments.get(mp.member_id, 0.0) + mp.payment.amount
            )

    # Apply family payments first (proportional reduction based on cap)
    for fi in fee_infos:
        if fi.family_id and fi.family_id in family_payments:
            fid = fi.family_id
            # Calculate cap and total base fee for this family
            family_members = [m for m in fee_infos if m.family_id == fid and m.base_fee > 0]
            total_base = sum(m.base_fee for m in family_members)
            cap = min(total_base, 260.0)
            if cap > 0:
                payment = family_payments[fid]
                # Each member's owed = base_fee * (cap - payment) / cap
                fi.owed = fi.base_fee * max(0.0, cap - payment) / cap

    # Apply individual payments
    for fi in fee_infos:
        if fi.member_id in member_payments:
            fi.owed = max(0.0, fi.owed - member_payments[fi.member_id])

    return fee_infos
