"""Fee computation module (T05, T06).

Implements R-20 (fee class), R-21 (half years), R-22 (discount), R-23 (family cap).
Produces F-10 (fees.csv).
"""
import os
import csv
import math
from datetime import date
from typing import List, Dict, Tuple

from src.data_types import Member, FeeRecord, Config


def compute_fee_class(member, date_str):
    """Compute the fee class for a member on a given day (R-20).

    Priority: honorary > youth (<18) > student > pensioner (status=pensioner
    or age>=65) > adult. Age changes on birthday.

    Args:
        member: The member record.
        date_str: The date to check (YYYY-MM-DD).

    Returns:
        The fee class string: 'honorary', 'youth', 'student', 'pensioner', or 'adult'.
    """
    if member.left and date_str > member.left:
        return 'adult'
    if member.joined and date_str < member.joined:
        return 'adult'

    if member.status == 'honorary':
        return 'honorary'

    birth = date.fromisoformat(member.birth_date)
    check_date = date.fromisoformat(date_str)
    age = check_date.year - birth.year - ((check_date.month, check_date.day) < (birth.month, birth.day))

    if age < 18:
        return 'youth'

    if member.status == 'student':
        return 'student'

    if member.status == 'pensioner' or age >= 65:
        return 'pensioner'

    return 'adult'


def compute_half_fee(member, config, half):
    """Compute the fee for a half-year (R-21).

    H1 = 01-01 to 06-30, H2 = 07-01 to 12-31.
    A member owes a half if member on at least one day.
    Fee is half the annual fee of the class valid on the first day
    of that half the member is a member.

    Args:
        member: The member record.
        config: The configuration.
        half: 'H1' or 'H2'.

    Returns:
        Tuple of (class, fee). Empty class and 0.00 if half not owed.
    """
    year = config.year

    if half == 'H1':
        half_start = f"{year}-01-01"
        half_end = f"{year}-06-30"
    else:
        half_start = f"{year}-07-01"
        half_end = f"{year}-12-31"

    joined = member.joined if member.joined else ''
    left = member.left if member.left else ''

    if joined and date.fromisoformat(half_end) < date.fromisoformat(joined):
        return ('', 0.00)
    if left and date.fromisoformat(half_start) > date.fromisoformat(left):
        return ('', 0.00)

    first_active_day = half_start
    if joined and date.fromisoformat(joined) > date.fromisoformat(half_start):
        first_active_day = joined

    fee_class = compute_fee_class(member, first_active_day)

    annual_fee = config.fees.get(fee_class, 0)
    half_fee = annual_fee / 2.0

    half_fee = math.floor(half_fee * 100 + 0.5) / 100.0

    return (fee_class, half_fee)


def compute_fees(members, config, discounts):
    """Compute all fees (R-20, R-21, R-22, R-23).

    Args:
        members: List of members as of today.
        config: The configuration.
        discounts: List of discount records (member_id, year, percent).

    Returns:
        List of FeeRecord with final fees.
    """
    year = config.year

    discount_map = {}
    for d in discounts:
        if d['year'] == year:
            discount_map[d['member_id']] = d['percent']

    fee_records_before = []
    for member in members:
        class_h1, fee_h1 = compute_half_fee(member, config, 'H1')
        class_h2, fee_h2 = compute_half_fee(member, config, 'H2')

        if fee_h1 == 0.00 and fee_h2 == 0.00 and class_h1 == '' and class_h2 == '':
            continue

        disc_pct = discount_map.get(member.member_id, 0)
        total_fee = fee_h1 + fee_h2
        discount = math.floor(total_fee * disc_pct / 100.0 * 100 + 0.5) / 100.0

        fee_after_discount = round(total_fee - discount, 2)

        record = FeeRecord(
            member_id=member.member_id,
            year=year,
            class_h1=class_h1,
            class_h2=class_h2,
            fee_h1=fee_h1,
            fee_h2=fee_h2,
            discount=discount,
            family_reduction=0.00,
            fee=fee_after_discount,
        )
        fee_records_before.append(record)

    fee_records_before.sort(key=lambda r: r.member_id)

    family_groups = {}
    for record in fee_records_before:
        member = next((m for m in members if m.member_id == record.member_id), None)
        if member and member.family_id:
            if member.family_id not in family_groups:
                family_groups[member.family_id] = []
            family_groups[member.family_id].append(record)

    for family_id, records in family_groups.items():
        total = 0.0
        for r in records:
            if r.class_h1 == 'honorary' and r.class_h2 == 'honorary':
                continue
            total += r.fee

        if total > config.family_cap:
            members_map = {m.member_id: m for m in members}
            records.sort(key=lambda r: (
                -(date.fromisoformat(members_map[r.member_id].birth_date).toordinal()),
                -int(r.member_id[1:])
            ))

            remaining = total - config.family_cap
            for r in records:
                if remaining <= 0:
                    break
                can_reduce = r.fee
                reduction = min(can_reduce, remaining)
                r.fee -= reduction
                r.fee = math.floor(r.fee * 100 + 0.5) / 100.0
                r.family_reduction += reduction
                r.family_reduction = math.floor(r.family_reduction * 100 + 0.5) / 100.0
                remaining -= reduction
                remaining = math.floor(remaining * 100 + 0.5) / 100.0

    for record in fee_records_before:
        final_fee = record.fee_h1 + record.fee_h2 - record.discount - record.family_reduction
        final_fee = math.floor(final_fee * 100 + 0.5) / 100.0
        record.fee = final_fee

    return fee_records_before


def write_fees(fees, output_dir):
    """Write F-10 fees.csv.

    Args:
        fees: List of fee records.
        output_dir: Path to the output directory.
    """
    path = os.path.join(output_dir, 'fees.csv')
    headers = ['member_id', 'year', 'class_h1', 'class_h2', 'fee_h1', 'fee_h2',
               'discount', 'family_reduction', 'fee']

    with open(path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(headers)
        for record in fees:
            row = [
                record.member_id,
                str(record.year),
                record.class_h1,
                record.class_h2,
                f"{record.fee_h1:.2f}",
                f"{record.fee_h2:.2f}",
                f"{record.discount:.2f}",
                f"{record.family_reduction:.2f}",
                f"{record.fee:.2f}",
            ]
            writer.writerow(row)
