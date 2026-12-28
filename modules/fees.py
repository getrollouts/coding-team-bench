"""Fees module: computing fees, discounts, family cap."""
import pandas as pd
from datetime import date as dt_date
from decimal import Decimal, ROUND_HALF_UP


def round_amount(value):
    """Round to 2 decimals, half up (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def load_discounts(path):
    """Load discounts from CSV. Returns dict: (member_id, year) -> percent."""
    discounts = {}
    try:
        df = pd.read_csv(path, dtype=str)
        if not df.empty:
            for _, row in df.iterrows():
                mid = str(row['member_id'])
                year = int(row['year'])
                percent = float(row['percent'])
                discounts[(mid, year)] = percent
    except Exception:
        pass
    return discounts


def compute_fee_class(status, birth_date_str, date_str, config):
    """Determine fee class for a member on a given date (R-20)."""
    if status == 'honorary':
        return 'honorary'
    
    try:
        event_date = dt_date.fromisoformat(date_str)
    except (ValueError, TypeError):
        event_date = dt_date.fromisoformat(config.get('today', '2026-01-01'))
    
    try:
        birth_date = dt_date.fromisoformat(birth_date_str)
    except (ValueError, TypeError):
        birth_date = dt_date(2000, 1, 1)
    
    # Calculate age on the given date
    age = event_date.year - birth_date.year - ((event_date.month, event_date.day) < (birth_date.month, birth_date.day))
    
    if age < 18:
        return 'youth'
    if status == 'student':
        return 'student'
    if status == 'pensioner' or age >= 65:
        return 'pensioner'
    return 'adult'


def get_status_on_date(original_member, changes_df, target_date, today):
    """Get the member's status on a specific date, considering changes applied up to that date.
    
    Uses the original member record (before changes) and applies status changes
    chronologically up to target_date.
    """
    status = original_member.get('status', 'regular') or 'regular'
    member_id = original_member.get('member_id', '')
    
    if changes_df is not None and not changes_df.empty:
        # Filter changes for this member up to target_date
        member_changes = changes_df[
            (changes_df['member_id'] == member_id) &
            (changes_df['field'] == 'status') &
            (changes_df['date'] <= target_date) &
            (changes_df['date'] <= today)
        ].sort_values(by=['date', 'change_id'])
        
        if not member_changes.empty:
            # The last status change before or on target_date determines the status
            status = member_changes.iloc[-1]['new_value']
    
    return status


def compute_half_fees(member, changes_df, year, config, today):
    """Compute fees for H1 and H2 (R-21).
    
    A member owes a half if they are a member on at least one day of that half.
    from joined to left inclusive (empty left = still a member).
    The fee is half the annual fee of the class valid on the FIRST day of that half
    on which the member is a member.
    
    Args:
        member: original member record (before changes)
        changes_df: changes DataFrame (before applying)
        year: the year to compute for
        config: config dict
        today: today's date from config
    """
    joined_str = member.get('joined', '') or ''
    left_str = member.get('left', '') or ''
    
    try:
        joined = dt_date.fromisoformat(joined_str) if joined_str else dt_date(year, 1, 1)
    except (ValueError, TypeError):
        joined = dt_date(year, 1, 1)
    
    # Determine effective left date by applying 'left' changes up to the half-year end
    effective_left = None
    if changes_df is not None and not changes_df.empty:
        member_id = member.get('member_id', '')
        # Get the left change for this member
        left_changes = changes_df[
            (changes_df['member_id'] == member_id) &
            (changes_df['field'] == 'left') &
            (changes_df['date'] <= today)
        ].sort_values(by=['date', 'change_id'])
        
        if not left_changes.empty:
            # Use the last left change
            effective_left = dt_date.fromisoformat(str(left_changes.iloc[-1]['new_value']))
    
    if not effective_left and left_str:
        try:
            effective_left = dt_date.fromisoformat(left_str)
        except (ValueError, TypeError):
            effective_left = None
    
    h1_start = dt_date(year, 1, 1)
    h1_end = dt_date(year, 6, 30)
    h2_start = dt_date(year, 7, 1)
    h2_end = dt_date(year, 12, 31)
    
    result = {
        'class_h1': '',
        'class_h2': '',
        'fee_h1': 0.00,
        'fee_h2': 0.00,
    }
    
    fee_rates = config.get('fees', {})
    
    # Check H1: member is active if joined <= h1_end AND (left is None OR left >= h1_start)
    if joined <= h1_end:
        if effective_left is None or effective_left >= h1_start:
            # First day member is active in H1
            first_active = max(joined, h1_start)
            status_h1 = get_status_on_date(member, changes_df, first_active.isoformat(), today)
            class_h1 = compute_fee_class(status_h1, member.get('birth_date', ''), first_active.isoformat(), config)
            result['class_h1'] = class_h1
            annual_fee = fee_rates.get(class_h1, 120)
            result['fee_h1'] = round_amount(annual_fee / 2)
    
    # Check H2: member is active if joined <= h2_end AND (left is None OR left >= h2_start)
    if joined <= h2_end:
        if effective_left is None or effective_left >= h2_start:
            first_active = max(joined, h2_start)
            status_h2 = get_status_on_date(member, changes_df, first_active.isoformat(), today)
            class_h2 = compute_fee_class(status_h2, member.get('birth_date', ''), first_active.isoformat(), config)
            result['class_h2'] = class_h2
            annual_fee = fee_rates.get(class_h2, 120)
            result['fee_h2'] = round_amount(annual_fee / 2)
    
    return result


def apply_discounts(fees_df, discounts, year):
    """Apply member discounts (R-22)."""
    fees_df = fees_df.copy()
    fees_df['discount'] = 0.00
    
    for idx, row in fees_df.iterrows():
        member_id = str(row['member_id'])
        total_fee = row['fee_h1'] + row['fee_h2']
        
        key = (member_id, year)
        if key in discounts:
            percent = discounts[key]
            discount = round_amount(total_fee * percent / 100)
            fees_df.loc[idx, 'discount'] = discount
    
    return fees_df


def apply_family_cap(fees_df, config):
    """Apply family cap (R-23).
    
    Members with the same non-empty family_id together pay at most family_cap per year
    (after discounts). If the sum is higher, the difference is removed from members' fees
    one after another, starting with the youngest member (latest birth date; equal birth
    dates: higher member_id first), each member's fee reduced at most to 0.
    Honorary members count with 0.
    """
    fees_df = fees_df.copy()
    fees_df['family_reduction'] = 0.00
    
    family_cap = config.get('family_cap', 260)
    
    for family_id, group in fees_df.groupby('family_id'):
        if pd.isna(family_id) or str(family_id) == '' or str(family_id) == 'nan':
            continue
        
        members = group.copy()
        
        # Calculate total fee after discount
        members['fee_after_discount'] = members['fee_h1'] + members['fee_h2'] - members['discount']
        total = members['fee_after_discount'].sum()
        
        if total <= family_cap:
            continue
        
        # Filter out honorary members (they count with 0)
        non_honorary = members[
            (members['class_h1'] != 'honorary') | (members['class_h2'] != 'honorary')
        ].copy()
        
        honorary_sum = members[
            (members['class_h1'] == 'honorary') & (members['class_h2'] == 'honorary')
        ]['fee_after_discount'].sum()
        
        effective_cap = family_cap - honorary_sum
        effective_total = non_honorary['fee_after_discount'].sum()
        
        if effective_total <= effective_cap:
            continue
        
        remaining_reduction = effective_total - effective_cap
        
        # Sort: youngest first (latest birth date), then higher member_id first
        non_honorary = non_honorary.sort_values(
            by=['birth_date', 'member_id'],
            ascending=[False, False]
        )
        
        for idx in non_honorary.index:
            if remaining_reduction <= 0:
                break
            
            current_fee = non_honorary.loc[idx, 'fee_after_discount']
            current_reduction = non_honorary.loc[idx, 'family_reduction']
            
            reduction = min(remaining_reduction, current_fee)
            reduction = round_amount(reduction)
            
            non_honorary.loc[idx, 'family_reduction'] = current_reduction + reduction
            remaining_reduction -= reduction
        
        # Update the original DataFrame
        for idx in non_honorary.index:
            member_id = non_honorary.loc[idx, 'member_id']
            fees_df.loc[fees_df['member_id'] == member_id, 'family_reduction'] = non_honorary.loc[idx, 'family_reduction']
    
    # Recalculate final fee
    fees_df['fee'] = fees_df.apply(
        lambda r: round_amount(r['fee_h1'] + r['fee_h2'] - r['discount'] - r['family_reduction']),
        axis=1
    )
    
    return fees_df
