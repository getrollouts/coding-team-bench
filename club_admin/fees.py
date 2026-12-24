"""Fee computation: half-year fees, discounts, family cap.

Tickets: T05 (fee class, half-year), T06 (discounts, family cap).
"""
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from typing import List, Dict, Tuple, Optional, Any
from .data_types import Member, FeeRecord, Discount, Change
from .members import get_status_at_date


def round_half_up(value: float) -> str:
    """Round a float to 2 decimal places using half-up rounding.

    Args:
        value: The value to round.

    Returns:
        String representation with exactly 2 decimal places.
    """
    d = Decimal(str(value))
    rounded = d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return str(rounded)


def _compute_age(birth_date: str, as_of_date: str) -> int:
    """Compute age in years from birth_date to as_of_date.

    Args:
        birth_date: Birth date as YYYY-MM-DD.
        as_of_date: Reference date as YYYY-MM-DD.

    Returns:
        Age in completed years.
    """
    by, bm, bd = _parse_date(birth_date)
    ay, am, ad = _parse_date(as_of_date)
    age = ay - by
    if (am, ad) < (bm, bd):
        age -= 1
    return age


def _parse_date(date_str: str) -> Tuple[int, int, int]:
    """Parse a YYYY-MM-DD date string.

    Args:
        date_str: Date string.

    Returns:
        Tuple of (year, month, day).
    """
    if not date_str:
        return (0, 1, 1)
    parts = date_str.split('-')
    return int(parts[0]), int(parts[1]), int(parts[2])


def determine_fee_class_at_date(
    original_member: Member,
    all_changes: List[Change],
    date_str: str,
) -> str:
    """Determine the fee class for a member on a given date (R-20).

    Uses the original member's status and applies status changes that happened
    on or before the given date.

    Args:
        original_member: The original member object (before changes applied).
        all_changes: List of all changes (for this member's status changes).
        date_str: Date as YYYY-MM-DD.

    Returns:
        Fee class: 'honorary', 'youth', 'student', 'pensioner', or 'adult'.
    """
    # Get the status at the specific date using the original member status
    status = get_status_at_date(original_member, all_changes, date_str)

    # Honorary takes precedence
    if status == 'honorary':
        return 'honorary'

    # Check age on the given date
    birth_date = original_member.birth_date
    if birth_date:
        age = _compute_age(birth_date, date_str)
    else:
        age = 0

    # Youth if younger than 18
    if age < 18:
        return 'youth'

    # Student if status is student
    if status == 'student':
        return 'student'

    # Pensioner if status is pensioner or age >= 65
    if status == 'pensioner' or age >= 65:
        return 'pensioner'

    return 'adult'


def member_owes_half(member: Member, half: str, year: int) -> bool:
    """Check if a member owes a half-year fee (R-21).

    A member owes a half if they are a member on at least one day of that half.
    H1 = 01-01 to 06-30, H2 = 07-01 to 12-31.

    Args:
        member: The current member object (with changes applied, e.g., left date).
        half: 'H1' or 'H2'.
        year: The year.

    Returns:
        True if the member owes this half.
    """
    joined = member.joined
    left = member.left

    if half == 'H1':
        half_start = f"{year}-01-01"
        half_end = f"{year}-06-30"
    else:
        half_start = f"{year}-07-01"
        half_end = f"{year}-12-31"

    # Check if the member was active on any day in this half
    # Member is active from joined to left (inclusive); empty left = still member
    if joined > half_end:
        return False
    if left and left < half_start:
        return False
    return True


def compute_fees(
    current_members: List[Member],
    original_members: List[Member],
    config_fees: Dict[str, int],
    year: int,
    discounts: List[Discount],
    family_cap: float,
    changes: Optional[List[Change]] = None,
) -> List[FeeRecord]:
    """Compute fees for all members who owe at least one half (R-20, R-21, R-22, R-23).

    Args:
        current_members: Current member list (with changes applied, for owes_half check).
        original_members: Original member list (before changes, for fee class).
        config_fees: Fee table from config (adult, youth, student, pensioner, honorary).
        year: The billing year.
        discounts: List of discount records.
        family_cap: Maximum total fee per family.
        changes: List of changes (for status date determination).

    Returns:
        List of FeeRecord objects.
    """
    if changes is None:
        changes = []

    # Build discount lookup: (member_id, year) -> percent
    discount_map: Dict[Tuple[str, int], float] = {}
    for d in discounts:
        discount_map[(d.member_id, d.year)] = d.percent

    # Build changes lookup by member_id
    changes_by_member: Dict[str, List[Change]] = {}
    for c in changes:
        changes_by_member.setdefault(c.member_id, []).append(c)

    # Build original member lookup by member_id
    original_by_id: Dict[str, Member] = {m.member_id: m for m in original_members}

    # Compute half-year fees for each member
    # Use a simple list of dicts for intermediate computation
    fee_records: List[Dict[str, Any]] = []

    for current in current_members:
        original = original_by_id.get(current.member_id)
        if original is None:
            original = current  # fallback

        # Check if member owes each half using CURRENT member data (with left applied)
        owes_h1 = member_owes_half(current, 'H1', year)
        owes_h2 = member_owes_half(current, 'H2', year)

        if not owes_h1 and not owes_h2:
            continue

        # Determine fee classes using ORIGINAL member data
        member_changes = changes_by_member.get(current.member_id, [])

        if owes_h1:
            first_day_h1 = _first_member_day(current, 'H1', year)
            class_h1 = determine_fee_class_at_date(original, member_changes, first_day_h1)
            fee_h1 = _half_fee(config_fees, class_h1)
        else:
            class_h1 = ''
            fee_h1 = 0.00

        if owes_h2:
            first_day_h2 = _first_member_day(current, 'H2', year)
            class_h2 = determine_fee_class_at_date(original, member_changes, first_day_h2)
            fee_h2 = _half_fee(config_fees, class_h2)
        else:
            class_h2 = ''
            fee_h2 = 0.00

        # Annual fee before discount
        annual_fee = fee_h1 + fee_h2

        # Apply discount (R-22)
        discount_pct = discount_map.get((current.member_id, year), 0.0)
        discount_amount = annual_fee * discount_pct / 100.0
        discount_amount = float(Decimal(str(discount_amount)).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        ))
        fee_after_discount = annual_fee - discount_amount

        fr: Dict[str, Any] = {
            'member_id': current.member_id,
            'year': year,
            'class_h1': class_h1,
            'class_h2': class_h2,
            'fee_h1': fee_h1,
            'fee_h2': fee_h2,
            'discount': discount_amount,
            'family_reduction': 0.0,
            '_family_id': current.family_id,
            '_birth_date': current.birth_date,
            '_honorary': (class_h1 == 'honorary' and class_h2 == 'honorary'),
            'fee_after_discount': fee_after_discount,
        }
        fee_records.append(fr)

    # Apply family cap (R-23)
    _apply_family_cap(fee_records, family_cap)

    # Format final output as FeeRecord dataclass instances
    result: List[FeeRecord] = []
    for fr in fee_records:
        fee_h1_val = fr['fee_h1']
        fee_h2_val = fr['fee_h2']
        discount_val = fr['discount']
        family_red_val = fr['family_reduction']
        final_fee = fee_h1_val + fee_h2_val - discount_val - family_red_val

        result.append(FeeRecord(
            member_id=fr['member_id'],
            year=fr['year'],
            class_h1=fr['class_h1'],
            class_h2=fr['class_h2'],
            fee_h1=round_half_up(fee_h1_val),
            fee_h2=round_half_up(fee_h2_val),
            discount=round_half_up(discount_val),
            family_reduction=round_half_up(family_red_val),
            fee=round_half_up(final_fee),
        ))

    return result


def _first_member_day(member: Member, half: str, year: int) -> str:
    """Find the first day the member is a member in the given half.

    Args:
        member: The member object.
        half: 'H1' or 'H2'.
        year: The year.

    Returns:
        Date string of the first day.
    """
    joined = member.joined
    if half == 'H1':
        half_start = f"{year}-01-01"
    else:
        half_start = f"{year}-07-01"

    # The first day is the later of joined and half start
    if joined and joined > half_start:
        return joined
    return half_start


def _half_fee(config_fees: Dict[str, int], fee_class: str) -> float:
    """Compute the half-year fee for a given fee class.

    Args:
        config_fees: Fee table from config.
        fee_class: The fee class.

    Returns:
        Half-year fee amount.
    """
    annual = config_fees.get(fee_class, 0)
    return annual / 2.0


def _apply_family_cap(
    fee_records: List[Dict[str, Any]],
    family_cap: float,
) -> None:
    """Apply family cap (R-23).

    Members with the same non-empty family_id together pay at most family_cap.
    If sum > cap, reduce fees starting with the youngest member (latest birth date),
    each reduced at most to 0, until sum equals cap. Honorary members count with 0.

    Args:
        fee_records: List of fee record dicts to adjust.
        family_cap: Maximum total fee per family.
    """
    # Group by family_id
    families: Dict[str, List[Dict[str, Any]]] = {}
    for fr in fee_records:
        fid = fr['_family_id']
        if fid:
            families.setdefault(fid, []).append(fr)

    for fid, members_fees in families.items():
        if not fid:
            continue

        # Compute total (honorary counts as 0)
        total = 0.0
        for fr in members_fees:
            if fr['_honorary']:
                continue
            total += fr['fee_after_discount']

        if total <= family_cap:
            continue

        # Need to reduce
        # Sort by youngest first (latest birth date), then higher member_id first
        def sort_key(fr: Dict[str, Any]) -> Tuple[int, str]:
            birth = fr['_birth_date'] or '9999-12-31'
            return (-_date_to_comparable(birth), fr['member_id'])

        members_fees.sort(key=sort_key)

        remaining_reduction = total - family_cap

        for fr in members_fees:
            if remaining_reduction <= 0:
                break
            if fr['_honorary']:
                continue
            current_fee = fr['fee_after_discount']
            can_reduce = min(remaining_reduction, current_fee)
            fr['fee_after_discount'] -= can_reduce
            fr['family_reduction'] += can_reduce
            remaining_reduction -= can_reduce


def _date_to_comparable(date_str: str) -> int:
    """Convert YYYY-MM-DD to an integer for comparison."""
    if not date_str:
        return 0
    return int(date_str.replace('-', ''))
