"""Fee computation for the club administration system.

Implements T05:
- T05: Compute fees for each member, produce fees.csv (F-10)
"""

from datetime import date as date_type
from decimal import Decimal, ROUND_HALF_UP


def round_half_up(value):
    """Round a float to 2 decimal places using half-up rounding (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))


def get_fee_class_for_date(status, birth_date, date, all_members, member_changes):
    """Determine the fee class for a member on a specific date.

    R-20: honorary -> youth < 18 -> student -> pensioner/65+ -> adult.
    R-24: passive is checked after honorary, regardless of age.
    """
    if status == 'honorary':
        return 'honorary'

    # R-24: Check passive after honorary, regardless of age
    if status == 'passive':
        return 'passive'

    if birth_date and date:
        try:
            birth = date_type.fromisoformat(birth_date)
            check_date = date_type.fromisoformat(date)
            birth_this_year = birth.replace(year=check_date.year)
            if check_date >= birth_this_year:
                age = check_date.year - birth.year
            else:
                age = check_date.year - birth.year - 1

            if age < 18:
                return 'youth'
            if status == 'student':
                return 'student'
            if status == 'pensioner' or age >= 65:
                return 'pensioner'
        except (ValueError, TypeError):
            pass

    return 'adult'


def _get_status_at_date(original_status, date, member_changes, member_id):
    """Get the effective status of a member on a given date, considering changes."""
    status = original_status
    for change in member_changes:
        if (change.get('field') == 'status' and
            change.get('member_id') == member_id and
            change.get('date') <= date):
            status = change.get('new_value', status)
    return status


def _get_first_active_date(member, half_start, half_end):
    """Get the first date the member is active within the half.

    Returns None if the member is not active in this half.
    """
    joined = member.get('joined', '')
    left = member.get('left', '')

    if not joined:
        return None

    # First active day is max(joined, half_start)
    first_active = max(joined, half_start)

    # If first_active is after half_end, member is not active in this half
    if first_active > half_end:
        return None

    # If left is before first_active, member is not active
    if left and left < first_active:
        return None

    return first_active


def _is_member_active_for_half(member, half_start, half_end):
    """Check if a member is active for at least one day in the half."""
    first_active = _get_first_active_date(member, half_start, half_end)
    return first_active is not None


def compute_fees(members, config, discounts, member_changes=None, original_members=None):
    """Compute fees for all members.

    R-20: Determine fee class per half-year.
    R-21: Calculate half-year fees.
    R-22: Apply discounts.
    R-23: Apply family cap.
    """
    if member_changes is None:
        member_changes = []

    year = config['year']
    fees_dict = config.get('fees', {})
    family_cap = config.get('family_cap', 999999)

    discount_lookup = {}
    for d in discounts:
        mid = d.get('member_id', '')
        dyear = int(d.get('year', 0))
        pct = float(d.get('percent', 0))
        discount_lookup[(mid, dyear)] = pct

    # Build a lookup of original status from original_members
    original_status_map = {}
    if original_members:
        for m in original_members:
            original_status_map[m['member_id']] = m.get('status', 'regular')

    fee_records = []

    for member in members:
        member_id = member['member_id']
        birth_date = member.get('birth_date', '')
        original_status = original_status_map.get(member_id, member.get('status', 'regular'))

        h1_date = f"{year}-01-01"
        h2_date = f"{year}-07-01"

        h1_active = _is_member_active_for_half(member, f"{year}-01-01", f"{year}-06-30")
        h2_active = _is_member_active_for_half(member, f"{year}-07-01", f"{year}-12-31")

        if not h1_active and not h2_active:
            continue

        if h1_active:
            first_h1 = _get_first_active_date(member, f"{year}-01-01", f"{year}-06-30")
            status_h1 = _get_status_at_date(original_status, first_h1, member_changes, member_id)
            class_h1 = get_fee_class_for_date(status_h1, birth_date, first_h1, members, member_changes)
            fee_h1 = round_half_up(fees_dict.get(class_h1, 0) / 2)
        else:
            class_h1 = ''
            fee_h1 = 0.00

        if h2_active:
            first_h2 = _get_first_active_date(member, f"{year}-07-01", f"{year}-12-31")
            status_h2 = _get_status_at_date(original_status, first_h2, member_changes, member_id)
            class_h2 = get_fee_class_for_date(status_h2, birth_date, first_h2, members, member_changes)
            fee_h2 = round_half_up(fees_dict.get(class_h2, 0) / 2)
        else:
            class_h2 = ''
            fee_h2 = 0.00

        total_fee_before_discount = round_half_up(fee_h1 + fee_h2)
        discount_pct = discount_lookup.get((member_id, year), 0)
        discount = round_half_up(total_fee_before_discount * discount_pct / 100)

        fee_records.append({
            'member_id': member_id,
            'year': year,
            'class_h1': class_h1,
            'class_h2': class_h2,
            'fee_h1': fee_h1,
            'fee_h2': fee_h2,
            'discount': discount,
            'family_reduction': 0.00,
            'raw_fee': round_half_up(fee_h1 + fee_h2 - discount),
            'birth_date': birth_date,
            'family_id': member.get('family_id', ''),
        })

    # R-23: Family cap
    family_groups = {}
    for rec in fee_records:
        fid = rec['family_id']
        if fid:
            if fid not in family_groups:
                family_groups[fid] = []
            family_groups[fid].append(rec)

    for fid, group in family_groups.items():
        total = sum(r['raw_fee'] for r in group)
        if total > family_cap:
            group.sort(key=lambda r: (r['birth_date'], r['member_id']), reverse=True)
            excess = total - family_cap
            for rec in group:
                if excess <= 0:
                    break
                reduction = min(excess, rec['raw_fee'])
                reduction = round_half_up(reduction)
                rec['family_reduction'] = round_half_up(rec['family_reduction'] + reduction)
                rec['raw_fee'] = round_half_up(rec['raw_fee'] - reduction)
                excess = round_half_up(excess - reduction)

    result = []
    for rec in fee_records:
        fee = round_half_up(rec['fee_h1'] + rec['fee_h2'] - rec['discount'] - rec['family_reduction'])
        result.append({
            'member_id': rec['member_id'],
            'year': str(rec['year']),
            'class_h1': rec['class_h1'],
            'class_h2': rec['class_h2'],
            'fee_h1': f"{rec['fee_h1']:.2f}",
            'fee_h2': f"{rec['fee_h2']:.2f}",
            'discount': f"{rec['discount']:.2f}",
            'family_reduction': f"{rec['family_reduction']:.2f}",
            'fee': f"{fee:.2f}",
        })

    result.sort(key=lambda r: r['member_id'])
    return result
