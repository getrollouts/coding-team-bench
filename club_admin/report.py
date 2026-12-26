#!/usr/bin/env python3
"""T12: Annual report generation.

Implements:
- F-70: report.json
"""

from __future__ import annotations

import pandas as pd
import json
from datetime import date
from decimal import Decimal, ROUND_HALF_UP

from club_admin.datatypes import AnnualReport
from club_admin.io import write_json_file


def _round2(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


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
    unmatched = data.get('unmatched', [])
    events_summary = data.get('events_summary', [])
    
    def _get_class(member_dict):
        """Determine member class from status and birth date."""
        status = str(member_dict.get('status', '')).strip()
        if status in ('adult', 'youth', 'student', 'pensioner', 'honorary'):
            return status
        if status == 'regular':
            bd = str(member_dict.get('birth_date', '')).strip()
            if bd:
                try:
                    birth_year = int(bd[:4])
                    age = year - birth_year
                    if age < 16:
                        return 'youth'
                    elif age < 26:
                        return 'student'
                    elif age >= 65:
                        return 'pensioner'
                    else:
                        return 'adult'
                except (ValueError, TypeError):
                    pass
        return None
    
    members_by_class = {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0}
    joined_in_year = 0
    left_in_year = 0
    members_total = 0
    
    if isinstance(members_current, pd.DataFrame) and not members_current.empty:
        for _, row in members_current.iterrows():
            member_class = _get_class(dict(row))
            if member_class in members_by_class:
                members_by_class[member_class] += 1
            members_total += 1
            
            joined_str = str(row.get('joined', '')).strip()
            left_str = str(row.get('left', '')).strip()
            
            if joined_str:
                try:
                    joined_date = date.fromisoformat(joined_str)
                    if joined_date.year == year:
                        joined_in_year += 1
                except (ValueError, TypeError):
                    pass
            
            if left_str:
                try:
                    left_date = date.fromisoformat(left_str)
                    if left_date.year == year:
                        left_in_year += 1
                except (ValueError, TypeError):
                    pass
    elif isinstance(members_current, list):
        for m in members_current:
            if isinstance(m, dict):
                member_class = _get_class(m)
            else:
                # Handle Member objects
                try:
                    member_dict = {
                        'status': str(getattr(m, 'status', '')),
                        'birth_date': str(getattr(m, 'birth_date', '')),
                        'joined': str(getattr(m, 'joined', '')),
                        'left': str(getattr(m, 'left', '')),
                    }
                    member_class = _get_class(member_dict)
                except:
                    member_class = None
            if member_class in members_by_class:
                members_by_class[member_class] += 1
            members_total += 1
    
    # Compute fees_billed and fees_collected
    fees_billed = 0.0
    fees_collected = 0.0
    
    if isinstance(fees_df, list):
        for fee_rec in fees_df:
            if hasattr(fee_rec, 'fee'):
                fees_billed += fee_rec.fee
                # Fees collected = fees that are fully paid (open = 0)
                # We need to check open_items for this
    elif isinstance(fees_df, pd.DataFrame) and not fees_df.empty:
        for _, row in fees_df.iterrows():
            fee_val = float(row.get('fee', 0))
            fees_billed += fee_val
    
    # Compute from open_items
    open_total = 0.0
    open_previous_years = 0.0
    
    for item in open_items:
        if item.amount_open > 0:
            open_total += item.amount_open
            if item.year < year:
                open_previous_years += item.amount_open
    
    # Fees collected = fees_billed - open_total (only fee items from current year)
    current_year_fees_open = 0.0
    for item in open_items:
        if item.kind == 'fee' and item.year == year and item.amount_open > 0:
            current_year_fees_open += item.amount_open
    
    # Compute event income
    event_income = 0.0
    if isinstance(events_summary, list):
        for es in events_summary:
            if hasattr(es, 'income_members'):
                event_income += es.income_members
    elif isinstance(events_summary, pd.DataFrame) and not events_summary.empty:
        for _, row in events_summary.iterrows():
            event_income += float(row.get('income_members', 0))
    
    # Compute unassigned receipts
    unassigned_receipts = 0.0
    if unmatched:
        for u in unmatched:
            reference = str(u.get('reference', '')).lower()
            if 'danke' in reference or 'spende' in reference:
                unassigned_receipts += u.get('amount', 0)
    
    fees_billed = _round2(fees_billed)
    fees_collected = _round2(fees_billed - current_year_fees_open)
    open_total = _round2(open_total)
    open_previous_years = _round2(open_previous_years)
    event_income = _round2(event_income)
    unassigned_receipts = _round2(unassigned_receipts)
    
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
    )
    
    data['report'] = report
    return report


def write_report(data: dict) -> None:
    """Write report.json (F-70)."""
    report = data.get('report', None)
    if report is None:
        report_data = {
            'year': data['config'].get('year', 2026),
            'members_total': 0,
            'members_by_class': {'adult': 0, 'youth': 0, 'student': 0, 'pensioner': 0, 'honorary': 0},
            'joined_in_year': 0,
            'left_in_year': 0,
            'fees_billed': 0.0,
            'fees_collected': 0.0,
            'open_total': 0.0,
            'open_previous_years': 0.0,
            'event_income': 0.0,
            'unassigned_receipts': 0.0,
        }
    else:
        report_data = {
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
        }
    write_json_file(data['output_dirs']['output_dir'], 'report.json', report_data)
