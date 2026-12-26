#!/usr/bin/env python3
"""T03: Fee computation: classes, half-years, discounts, and family cap.

Implements:
- R-20: Fee class
- R-21: Half years
- R-22: Discount
- R-23: Family cap
- F-10: fees.csv
"""

from __future__ import annotations

import csv
import os
import pandas as pd
import math
from decimal import Decimal, ROUND_HALF_UP

from club_admin.datatypes import FeeRecord, Discount, Member
from club_admin.io import write_csv_file


def _round2(value: float) -> float:
    """Round a value to 2 decimal places using half-up rounding."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def _fmt(value: float) -> str:
    """Format a float to exactly 2 decimal places."""
    return f"{value:.2f}"


def _safe_str(val):
    """Convert a value to string, handling NaN/None."""
    if val is None or (isinstance(val, float) and math.isnan(val)):
        return ''
    return str(val)


def _member_to_dict(member) -> dict:
    """Convert a Member object or dict-like to a dict."""
    if hasattr(member, 'member_id'):
        return {
            'member_id': member.member_id,
            'birth_date': _safe_str(member.birth_date),
            'status': _safe_str(member.status),
            'family_id': _safe_str(member.family_id),
            'joined': _safe_str(member.joined),
            'left': _safe_str(member.left),
        }
    return dict(member)


def _get_status_for_day(member_id, day, original_members_df, member_changes_df):
    """Get the status of a member on a specific day, considering changes.
    
    Start with original status from members.csv, then apply status changes
    up to the given day.
    """
    # Get original status
    if original_members_df is not None and not original_members_df.empty:
        orig = original_members_df[original_members_df['member_id'] == member_id]
        if not orig.empty:
            status = _safe_str(orig.iloc[0]['status'])
        else:
            status = ''
    else:
        status = ''
    
    # Apply status changes up to day
    if not member_changes_df.empty:
        member_changes = member_changes_df[
            (member_changes_df['member_id'] == member_id) &
            (member_changes_df['field'] == 'status')
        ]
        # Changes with date <= day are applied
        relevant = member_changes[member_changes['date'] <= day]
        if not relevant.empty:
            latest = relevant.sort_values(['date', 'change_id']).iloc[-1]
            status = _safe_str(latest['new_value'])
    
    return status


def _get_class_for_day(member_dict, day, original_members_df, member_changes_df, config):
    """Determine the fee class for a member on a given day (R-20)."""
    status = _get_status_for_day(member_dict['member_id'], day, original_members_df, member_changes_df)
    birth_date = _safe_str(member_dict.get('birth_date', ''))
    
    # Honorary: if status is honorary
    if status == 'honorary':
        return 'honorary'
    
    # Calculate age on this day
    if birth_date and day:
        birth_year = int(birth_date[:4])
        day_year = int(day[:4])
        age = day_year - birth_year
        if day[5:] < birth_date[5:]:
            age -= 1
    else:
        age = 0
    
    # Youth: younger than 18 on that day
    if age < 18:
        return 'youth'
    
    # Student: if status is student
    if status == 'student':
        return 'student'
    
    # Pensioner: if status is pensioner or 65+ on that day
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    
    # Adult: default
    return 'adult'


def _is_member_on_day(member_dict, day):
    """Check if a member is a member on a given day (R-21)."""
    joined = member_dict.get('joined', '')
    left = member_dict.get('left', '')
    
    if not joined or not day:
        return False
    
    if day < joined:
        return False
    
    if left and day > left:
        return False
    
    return True


def _find_first_member_day_in_half(member_dict, year, month_start, month_end, original_members_df, member_changes_df, config):
    """Find the first day a member is present in a half-year period."""
    days_in_month = {
        1: 31, 2: 29, 3: 31, 4: 30, 5: 31, 6: 30,
        7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31
    }
    
    for month in range(month_start, month_end + 1):
        max_day = days_in_month.get(month, 31)
        for day_int in range(1, max_day + 1):
            day = f"{year}-{month:02d}-{day_int:02d}"
            if _is_member_on_day(member_dict, day):
                cls = _get_class_for_day(member_dict, day, original_members_df, member_changes_df, config)
                return cls, day
    
    return '', None


def compute_fees(data: dict) -> list:
    """Compute fees per R-20 to R-23."""
    members_data = data.get('members_current', [])
    if not members_data:
        return []
    
    config = data.get('config', {})
    year = config.get('year', 2026)
    fees_config = config.get('fees', {})
    family_cap = config.get('family_cap', 999999)
    
    # Load discounts
    discounts_data = data.get('discounts', pd.DataFrame())
    if isinstance(discounts_data, pd.DataFrame) and discounts_data.empty:
        discounts_data = []
    
    # Build discount map
    discount_map = {}
    if isinstance(discounts_data, pd.DataFrame):
        for _, row in discounts_data.iterrows():
            mid = _safe_str(row.get('member_id', ''))
            yr = _safe_str(row.get('year', ''))
            pct = float(row.get('percent', 0))
            discount_map[(mid, yr)] = pct
    elif isinstance(discounts_data, list):
        for d in discounts_data:
            mid = _safe_str(d.get('member_id', ''))
            yr = _safe_str(d.get('year', ''))
            pct = float(d.get('percent', 0))
            discount_map[(mid, yr)] = pct
    
    # Get original members and member changes
    original_members_df = data.get('members', pd.DataFrame())
    if isinstance(original_members_df, pd.DataFrame) and original_members_df.empty:
        original_members_df = pd.DataFrame(columns=['member_id', 'status'])
    
    member_changes_df = data.get('member_changes', pd.DataFrame())
    if isinstance(member_changes_df, pd.DataFrame) and member_changes_df.empty:
        member_changes_df = pd.DataFrame(columns=['change_id', 'date', 'member_id', 'field', 'new_value'])
    
    # Convert members to dicts
    members_dicts = []
    for m in members_data:
        members_dicts.append(_member_to_dict(m))
    
    records = []
    
    for member_dict in members_dicts:
        member_id = member_dict.get('member_id', '')
        if not member_id:
            continue
        
        # Determine class for H1
        class_h1, first_h1_day = _find_first_member_day_in_half(
            member_dict, year, 1, 6, original_members_df, member_changes_df, config)
        fee_h1 = 0.0
        if class_h1 and class_h1 in fees_config:
            annual_fee = fees_config[class_h1]
            fee_h1 = _round2(annual_fee / 2)
        
        # Determine class for H2
        class_h2, first_h2_day = _find_first_member_day_in_half(
            member_dict, year, 7, 12, original_members_df, member_changes_df, config)
        fee_h2 = 0.0
        if class_h2 and class_h2 in fees_config:
            annual_fee = fees_config[class_h2]
            fee_h2 = _round2(annual_fee / 2)
        
        # Only include members who owe at least one half
        if not class_h1 and not class_h2:
            continue
        
        # Calculate raw year fee (sum of both halves)
        raw_year_fee = _round2(fee_h1 + fee_h2)
        
        # Apply discount (R-22)
        discount_percent = discount_map.get((member_id, str(year)), 0.0)
        discount = _round2(raw_year_fee * discount_percent / 100) if discount_percent > 0 else 0.0
        
        fee_after_discount = _round2(raw_year_fee - discount)
        
        # For family cap, get final status (after all changes up to today)
        today = config.get('today', '2026-12-31')
        final_status = _get_status_for_day(member_id, today, original_members_df, member_changes_df)
        
        records.append({
            'member_id': member_id,
            'year': year,
            'class_h1': class_h1 if class_h1 else '',
            'class_h2': class_h2 if class_h2 else '',
            'fee_h1': fee_h1,
            'fee_h2': fee_h2,
            'discount': discount,
            'family_reduction': 0.0,
            'fee': fee_after_discount,
            'raw_year_fee': fee_after_discount,
            'birth_date': member_dict.get('birth_date', ''),
            'status': final_status,
            'family_id': member_dict.get('family_id', ''),
        })
    
    # Apply family cap (R-23)
    family_groups = {}
    for rec in records:
        fid = rec.get('family_id', '')
        if fid and str(fid).strip():
            if fid not in family_groups:
                family_groups[fid] = []
            family_groups[fid].append(rec)
    
    for fid, group in family_groups.items():
        total_after_discount = sum(r['raw_year_fee'] for r in group)
        
        if total_after_discount > family_cap:
            excess = _round2(total_after_discount - family_cap)
            
            def sort_key(r):
                bd = r['birth_date']
                if not bd:
                    return (0, 0)
                try:
                    return (-int(bd[:4]) * 10000 - int(bd[5:7]) * 100 - int(bd[8:10]),
                            -int(r['member_id'][1:]))
                except (ValueError, IndexError):
                    return (0, 0)
            
            group.sort(key=sort_key)
            
            remaining_excess = excess
            for rec in group:
                if remaining_excess <= 0:
                    break
                if rec['status'] == 'honorary':
                    continue
                
                reduction = min(remaining_excess, rec['raw_year_fee'])
                reduction = _round2(reduction)
                rec['family_reduction'] = reduction
                rec['raw_year_fee'] = _round2(rec['raw_year_fee'] - reduction)
                remaining_excess = _round2(remaining_excess - reduction)
                rec['fee'] = _round2(rec['raw_year_fee'])
    
    # Convert to FeeRecord objects
    fee_records = []
    for rec in records:
        fee_records.append(FeeRecord(
            member_id=rec['member_id'],
            year=rec['year'],
            class_h1=rec['class_h1'],
            class_h2=rec['class_h2'],
            fee_h1=rec['fee_h1'],
            fee_h2=rec['fee_h2'],
            discount=rec['discount'],
            family_reduction=rec['family_reduction'],
            fee=rec['fee'],
        ))
    
    # Sort per R-02: by member_id ascending
    fee_records.sort(key=lambda r: r.member_id)
    
    return fee_records


def write_fees(data: dict) -> None:
    """Write fees.csv (F-10)."""
    fees = data.get('fees', [])
    output_dir = data['output_dirs']['output_dir']
    out_path = os.path.join(output_dir, 'fees.csv')
    
    with open(out_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['member_id', 'year', 'class_h1', 'class_h2',
                         'fee_h1', 'fee_h2', 'discount', 'family_reduction', 'fee'])
        for f_rec in fees:
            writer.writerow([
                f_rec.member_id,
                f_rec.year,
                f_rec.class_h1,
                f_rec.class_h2,
                _fmt(f_rec.fee_h1),
                _fmt(f_rec.fee_h2),
                _fmt(f_rec.discount),
                _fmt(f_rec.family_reduction),
                _fmt(f_rec.fee),
            ])
