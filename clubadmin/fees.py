#!/usr/bin/env python3
"""Fee computation module.

Handles:
- T05: Compute fee classes (R-20) and half-year fees (R-21)
- T06: Apply discounts (R-22) and family cap (R-23), produce fees.csv (F-10)

Dependencies: T03 (members_current.csv)
"""
from typing import List, Dict, Any, Optional
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP


def compute_fee_class(birth_date, status, member_date, today):
    """Determine the fee class for a member on a given day (R-20)."""
    bd = date.fromisoformat(birth_date)
    
    if status == 'honorary':
        return 'honorary'
    
    member_year = member_date.year
    birthday_this_year = bd.replace(year=member_year)
    if member_date >= birthday_this_year:
        age = member_year - bd.year
    else:
        age = member_year - bd.year - 1
    
    if age < 18:
        return 'youth'
    
    if status == 'student':
        return 'student'
    
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    
    return 'adult'


def _get_status_at_date(initial_status, changes, target_date):
    """Get the effective status of a member at a given date."""
    status = initial_status
    for change in changes:
        if change['field'] == 'status':
            change_date = date.fromisoformat(change['date'])
            if change_date <= target_date:
                status = change.get('new_value', '')
    return status


def compute_fees(members_current, config, discounts_data, year, members_data=None, changes_data=None):
    """Compute fees for all members.
    
    Args:
        members_current: List of member dicts from members_current.csv (final state)
        config: Configuration dict
        discounts_data: List of discount dicts from discounts.csv
        year: The billing year
        members_data: List of original member dicts from members.csv (for initial status)
        changes_data: List of change dicts from member_changes.csv
    """
    if changes_data is None:
        changes_data = []
    if members_data is None:
        members_data = []
    
    fees_dict = config['fees']
    family_cap = config['family_cap']
    
    discount_lookup = {}
    for d in discounts_data:
        mid = d['member_id']
        if mid not in discount_lookup:
            discount_lookup[mid] = 0.0
        discount_lookup[mid] = float(d['percent'])
    
    status_changes = {}
    for c in changes_data:
        mid = c['member_id']
        if c['field'] == 'status':
            if mid not in status_changes:
                status_changes[mid] = []
            status_changes[mid].append(c)
    
    # Build initial status lookup from members_data
    initial_status_lookup = {}
    for m in members_data:
        initial_status_lookup[m['member_id']] = m['status']
    
    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)
    
    fee_records = []
    
    for member in members_current:
        member_id = member['member_id']
        birth_date = member['birth_date']
        # Get initial status from members_data, fall back to members_current
        initial_status = initial_status_lookup.get(member_id, member['status'])
        joined_str = member['joined']
        left_str = member['left']
        family_id = member['family_id']
        
        joined = date.fromisoformat(joined_str) if joined_str else None
        left = date.fromisoformat(left_str) if left_str else None
        
        member_status_changes = status_changes.get(member_id, [])
        
        h1_owed = False
        h2_owed = False
        first_day_h1 = None
        first_day_h2 = None
        
        if joined is not None:
            h1_member_start = max(joined, h1_start)
            if left is not None:
                h1_member_end = min(left, h1_end)
            else:
                h1_member_end = h1_end
            
            if h1_member_start <= h1_member_end:
                h1_owed = True
                first_day_h1 = h1_member_start
            
            h2_member_start = max(joined, h2_start)
            if left is not None:
                h2_member_end = min(left, h2_end)
            else:
                h2_member_end = h2_end
            
            if h2_member_start <= h2_member_end:
                h2_owed = True
                first_day_h2 = h2_member_start
        
        if h1_owed or h2_owed:
            if h1_owed:
                status_h1 = _get_status_at_date(initial_status, member_status_changes, first_day_h1)
                class_h1 = compute_fee_class(birth_date, status_h1, first_day_h1, date(year, 12, 31))
                fee_h1_raw = fees_dict.get(class_h1, 0) / 2.0
                fee_h1 = round_amount(fee_h1_raw)
            else:
                class_h1 = ''
                fee_h1 = 0.00
            
            if h2_owed:
                status_h2 = _get_status_at_date(initial_status, member_status_changes, first_day_h2)
                class_h2 = compute_fee_class(birth_date, status_h2, first_day_h2, date(year, 12, 31))
                fee_h2_raw = fees_dict.get(class_h2, 0) / 2.0
                fee_h2 = round_amount(fee_h2_raw)
            else:
                class_h2 = ''
                fee_h2 = 0.00
            
            disc_percent = discount_lookup.get(member_id, 0.0)
            total_fee_before_discount = fee_h1 + fee_h2
            discount = round_amount(total_fee_before_discount * disc_percent / 100.0)
            
            fee_records.append({
                'member_id': member_id,
                'year': year,
                'class_h1': class_h1,
                'class_h2': class_h2,
                'fee_h1': fee_h1,
                'fee_h2': fee_h2,
                'discount': discount,
                'family_reduction': 0.0,
                'family_id': family_id,
                'birth_date': birth_date,
                'total_before_family': round_amount(fee_h1 + fee_h2 - discount),
            })
    
    # Apply family cap
    family_groups = {}
    for rec in fee_records:
        fid = rec['family_id']
        if fid:
            if fid not in family_groups:
                family_groups[fid] = []
            family_groups[fid].append(rec)
    
    for fid, members in family_groups.items():
        total_after_discount = 0.0
        for rec in members:
            if rec['class_h1'] == 'honorary' and rec['class_h2'] == 'honorary':
                total_after_discount += 0.0
            else:
                total_after_discount += rec['total_before_family']
        
        if total_after_discount > family_cap:
            members.sort(key=lambda r: (r['birth_date'], r['member_id']), reverse=True)
            
            remaining_reduction = total_after_discount - family_cap
            
            for rec in members:
                if remaining_reduction <= 0:
                    break
                current_fee = rec['total_before_family'] - rec['family_reduction']
                can_reduce = current_fee
                actual_reduce = min(can_reduce, remaining_reduction)
                rec['family_reduction'] = round_amount(rec['family_reduction'] + actual_reduce)
                remaining_reduction -= actual_reduce
    
    # Build final output sorted by member_id
    fee_records.sort(key=lambda r: r['member_id'])
    
    result = []
    for rec in fee_records:
        fee = round_amount(rec['fee_h1'] + rec['fee_h2'] - rec['discount'] - rec['family_reduction'])
        result.append({
            'member_id': rec['member_id'],
            'year': rec['year'],
            'class_h1': rec['class_h1'],
            'class_h2': rec['class_h2'],
            'fee_h1': '{:.2f}'.format(rec['fee_h1']),
            'fee_h2': '{:.2f}'.format(rec['fee_h2']),
            'discount': '{:.2f}'.format(rec['discount']),
            'family_reduction': '{:.2f}'.format(rec['family_reduction']),
            'fee': '{:.2f}'.format(fee),
        })
    
    return result


def round_amount(value):
    """Round a value to 2 decimal places using half-up rounding (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
