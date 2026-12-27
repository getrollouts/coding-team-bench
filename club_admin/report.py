#!/usr/bin/env python3
"""Annual report generation (F-70)."""

from __future__ import annotations

import pandas as pd
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from club_admin.datatypes import AnnualReport
from club_admin.io import write_json_file


def _round2(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _calc_age(birth_date_str: str, ref_date: date) -> int:
    """Calculate age as of ref_date, accounting for birthday."""
    if not birth_date_str or not birth_date_str.strip():
        return 0
    try:
        birth_year = int(birth_date_str[:4])
        birth_month = int(birth_date_str[5:7])
        birth_day = int(birth_date_str[8:10])
        birth = date(birth_year, birth_month, birth_day)
        age = ref_date.year - birth.year - (1 if (ref_date.month, ref_date.day) < (birth.month, birth.day) else 0)
        return age
    except (ValueError, TypeError, IndexError):
        return 0


def generate_report(data: dict) -> AnnualReport:
    """Generate the annual report per section 11."""
    config = data.get('config', {})
    year = config.get('year', 2026)
    today_str = config.get('today', f'{year}-12-15')
    today = date.fromisoformat(today_str)

    members_current = data.get('members_current', [])
    fees_df = data.get('fees', [])
    open_items = data.get('open_items', [])
    allocations = data.get('allocations', [])
    journal = data.get('journal', [])
    unmatched = data.get('unmatched', [])
    donations_list = data.get('donations', [])

    def _get_class_from_member(member):
        """Determine member class per R-20."""
        if isinstance(member, dict):
            status = str(member.get('status', '')).strip()
            birth_date = str(member.get('birth_date', '')).strip()
        else:
            status = str(getattr(member, 'status', '')).strip()
            birth_date = str(getattr(member, 'birth_date', '')).strip()

        if status == 'honorary':
            return 'honorary'
        if status == 'passive':
            return 'passive'

        age = _calc_age(birth_date, today)

        if age < 18:
            return 'youth'
        if status == 'student':
            return 'student'
        if status == 'pensioner' or age >= 65:
            return 'pensioner'
        return 'adult'

    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0, 'passive': 0}
    joined_in_year = 0
    left_in_year = 0
    members_total = 0

    def _process_member(member):
        nonlocal members_total, joined_in_year, left_in_year

        if isinstance(member, dict):
            member_id = str(member.get('member_id', ''))
            first_name = str(member.get('first_name', ''))
            joined_str = str(member.get('joined', '')).strip()
            left_str = str(member.get('left', '')).strip()
        else:
            member_id = str(getattr(member, 'member_id', ''))
            first_name = str(getattr(member, 'first_name', ''))
            joined_str = str(getattr(member, 'joined', ''))
            left_str = str(getattr(member, 'left', ''))

        # Skip deleted members (anonymized per R-91)
        if first_name == 'deleted':
            return

        # Count joined in year (regardless of current status)
        if joined_str:
            try:
                joined_date = date.fromisoformat(joined_str)
                if joined_date.year == year:
                    joined_in_year += 1
            except (ValueError, TypeError):
                pass

        # Count left in year (regardless of current status)
        if left_str:
            try:
                left_date = date.fromisoformat(left_str)
                if left_date.year == year:
                    left_in_year += 1
            except (ValueError, TypeError):
                pass

        # Check if member is on today: joined <= today < left or no left
        is_on_today = True
        if joined_str:
            try:
                joined_date = date.fromisoformat(joined_str)
                if joined_date > today:
                    is_on_today = False
            except (ValueError, TypeError):
                pass
        if is_on_today and left_str:
            try:
                left_date = date.fromisoformat(left_str)
                if left_date <= today:
                    is_on_today = False
            except (ValueError, TypeError):
                pass

        if not is_on_today:
            return

        member_class = _get_class_from_member(member)
        if member_class in members_by_class:
            members_by_class[member_class] += 1
        members_total += 1

    if isinstance(members_current, pd.DataFrame) and not members_current.empty:
        for _, row in members_current.iterrows():
            _process_member(dict(row))
    elif isinstance(members_current, list):
        for m in members_current:
            _process_member(m)

    # Compute fees_billed and fees_collected
    fees_billed = 0.0
    fees_collected = 0.0

    if isinstance(fees_df, list):
        for fee_rec in fees_df:
            if hasattr(fee_rec, 'fee'):
                fees_billed += fee_rec.fee
            elif isinstance(fee_rec, dict):
                fees_billed += float(fee_rec.get('fee', 0))
    elif isinstance(fees_df, pd.DataFrame) and not fees_df.empty:
        for _, row in fees_df.iterrows():
            fees_billed += float(row.get('fee', 0))

    # fees_collected = sum of F-20 amounts for items of kind fee of the billed year
    if allocations:
        for alloc in allocations:
            if isinstance(alloc, dict):
                item_kind = alloc.get('item_kind', '')
                item_year = alloc.get('item_year', '')
                rule = alloc.get('rule', '')
                amount = float(alloc.get('amount', 0))
                if item_kind == 'fee' and str(item_year) == str(year) and rule in ('R-40', 'R-41', 'R-42', 'R-43', 'R-45', 'R-47'):
                    fees_collected += amount

    # Compute open_total and open_previous_years from open_items
    open_total = 0.0
    open_previous_years = 0.0

    if isinstance(open_items, list):
        for item in open_items:
            if hasattr(item, 'amount_open') and item.amount_open > 0:
                open_total += item.amount_open
                if hasattr(item, 'year') and item.year < year:
                    open_previous_years += item.amount_open
    elif isinstance(open_items, pd.DataFrame) and not open_items.empty:
        for _, row in open_items.iterrows():
            amt_open = float(row.get('amount_open', 0))
            if amt_open > 0:
                open_total += amt_open
                item_year = int(row.get('year', year))
                if item_year < year:
                    open_previous_years += amt_open

    # Compute event_income from journal (credit - debit of 3200)
    event_income = 0.0
    if journal:
        for entry in journal:
            if hasattr(entry, 'credit') and entry.credit == '3200':
                event_income += entry.amount
            if hasattr(entry, 'debit') and entry.debit == '3200':
                event_income -= entry.amount

    # Compute unassigned_receipts from journal (credit - debit of 2100)
    unassigned_receipts = 0.0
    if journal:
        for entry in journal:
            if hasattr(entry, 'credit') and entry.credit == '2100':
                unassigned_receipts += entry.amount
            if hasattr(entry, 'debit') and entry.debit == '2100':
                unassigned_receipts -= entry.amount

    # Compute donations
    donations = 0.0
    if donations_list:
        for d in donations_list:
            if isinstance(d, dict):
                donations += float(d.get('amount', 0))
            elif hasattr(d, 'amount'):
                donations += d.amount

    fees_billed = _round2(fees_billed)
    fees_collected = _round2(fees_collected)
    open_total = _round2(open_total)
    open_previous_years = _round2(open_previous_years)
    event_income = _round2(event_income)
    unassigned_receipts = _round2(unassigned_receipts)
    donations = _round2(donations)

    report = AnnualReport(
        year=year,
        members_total=members_total,
        members_by_class=members_by_class,
        joined_in_year=joined_in_year,
        left_in_year=left_in_year,
        fees_billed=fees_billed,
        fees_collected=fees_collected,
        open_total=open_total,
        open_previous_years=open_previous_years,
        event_income=event_income,
        unassigned_receipts=unassigned_receipts,
        donations=donations,
    )

    data['report'] = report
    return report


def write_report(data: dict) -> None:
    """Write report.json (F-70)."""
    report = data.get('report', None)
    if report is None:
        report = generate_report(data)

    output_dir = data.get('output_dirs', {}).get('output_dir', '')

    report_dict = {
        'year': report.year,
        'members_total': report.members_total,
        'members_by_class': report.members_by_class,
        'joined_in_year': report.joined_in_year,
        'left_in_year': report.left_in_year,
        'fees_billed': report.fees_billed,
        'fees_collected': report.fees_collected,
        'open_total': report.open_total,
        'open_previous_years': report.open_previous_years,
        'event_income': report.event_income,
        'unassigned_receipts': report.unassigned_receipts,
        'donations': report.donations if hasattr(report, 'donations') else 0.0,
    }

    write_json_file(output_dir, 'report.json', report_dict)
