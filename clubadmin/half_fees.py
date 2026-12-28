"""Half-year fee computation (T07).

Implements R-21: Compute half-year fees.
"""
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP


def _round_half_up(value):
    """Round a value to 2 decimal places using half-up rounding (R-01)."""
    d = Decimal(str(value))
    return float(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _is_member_on_date(member: dict, check_date: date) -> bool:
    """Check if a member is a member on a given date.
    
    A member is on from joined to left inclusive; empty left means still member.
    """
    joined_str = member.get("joined", "")
    left_str = member.get("left", "")
    
    if not joined_str:
        return False
    
    joined_date = date.fromisoformat(joined_str)
    
    if check_date < joined_date:
        return False
    
    # If left is empty, member is still a member
    if not left_str:
        return True
    
    left_date = date.fromisoformat(left_str)
    
    # Member is on from joined to left inclusive
    return check_date <= left_date


def compute_half_fees(member: dict, year: int, config: dict) -> dict:
    """Compute half-year fees for a member.

    Args:
        member: dict with member data including status, birth_date, joined, left
        year: int, the billed year
        config: dict with config values including fees dict

    Returns:
        dict with keys: class_h1, class_h2, fee_h1, fee_h2
        class_h1/class_h2 empty string if half not owed.
        fee_h1/fee_h2 = 0.00 if half not owed.

    Rules:
        R-21: H1 = 01-01 to 06-30, H2 = 07-01 to 12-31.
              A member owes a half if member on at least one day of that half.
              Fee is half the annual fee of the class valid on the first day
              of that half on which the member is a member.
    """
    fees = config.get("fees", {})
    
    # Define half periods
    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)
    
    # Find the first day of H1 on which the member is a member
    class_h1 = ""
    fee_h1 = 0.0
    
    # Check if member is on at least one day in H1
    if _is_member_on_date(member, h1_start) or _is_member_on_date(member, h1_end):
        # Find the first day in H1 where member is a member
        # We need to find the first day starting from max(h1_start, joined_date)
        joined_str = member.get("joined", "")
        if joined_str:
            joined_date = date.fromisoformat(joined_str)
            first_day_h1 = max(h1_start, joined_date)
        else:
            first_day_h1 = h1_start
        
        # Check if member is still a member on first_day_h1
        # If left date exists, member must be on or before left date
        left_str = member.get("left", "")
        if left_str:
            left_date = date.fromisoformat(left_str)
            if first_day_h1 > left_date:
                # Member left before H1 started or during H1 before first_day_h1
                # Need to find first day in H1 that is <= left_date
                if h1_end <= left_date:
                    first_day_h1 = h1_start
                elif h1_start <= left_date:
                    first_day_h1 = h1_start
                else:
                    first_day_h1 = None
            else:
                pass  # first_day_h1 is valid
        else:
            pass  # No left date, member is still member
        
        if first_day_h1 is not None and _is_member_on_date(member, first_day_h1):
            # Find the first day of H1 on which member is a member
            # Start from the earlier of h1_start or joined_date
            start_check = max(h1_start, date.fromisoformat(joined_str)) if joined_str else h1_start
            
            # If left date exists, we can only go up to left_date
            if left_str:
                left_date = date.fromisoformat(left_str)
                end_check = min(h1_end, left_date)
            else:
                end_check = h1_end
            
            if start_check <= end_check:
                # Find first day member is on in H1
                current = start_check
                while current <= end_check:
                    if _is_member_on_date(member, current):
                        class_h1 = _get_fee_class(member, current)
                        annual_fee = fees.get(class_h1, 0)
                        fee_h1 = _round_half_up(annual_fee / 2)
                        break
                    current += timedelta(days=1)
    
    # Find the first day of H2 on which the member is a member
    class_h2 = ""
    fee_h2 = 0.0
    
    # Check if member is on at least one day in H2
    if _is_member_on_date(member, h2_start) or _is_member_on_date(member, h2_end):
        joined_str = member.get("joined", "")
        if joined_str:
            joined_date = date.fromisoformat(joined_str)
            start_check = max(h2_start, joined_date)
        else:
            start_check = h2_start
        
        left_str = member.get("left", "")
        if left_str:
            left_date = date.fromisoformat(left_str)
            end_check = min(h2_end, left_date)
        else:
            end_check = h2_end
        
        if start_check <= end_check:
            current = start_check
            while current <= end_check:
                if _is_member_on_date(member, current):
                    class_h2 = _get_fee_class(member, current)
                    annual_fee = fees.get(class_h2, 0)
                    fee_h2 = _round_half_up(annual_fee / 2)
                    break
                current += timedelta(days=1)
    
    return {
        "class_h1": class_h1,
        "class_h2": class_h2,
        "fee_h1": fee_h1,
        "fee_h2": fee_h2,
    }


def _get_fee_class(member: dict, check_date: date) -> str:
    """Determine the fee class for a member on a given day (R-20).
    
    This is a local implementation of R-20 since fee_class module
    may not be implemented yet.
    """
    status = member.get("status", "")
    birth_date_str = member.get("birth_date", "")
    
    # Check honorary first
    if status == "honorary":
        return "honorary"
    
    # Calculate age on the given day
    if birth_date_str:
        birth_date = date.fromisoformat(birth_date_str)
        age = check_date.year - birth_date.year
        if (check_date.month, check_date.day) < (birth_date.month, birth_date.day):
            age -= 1
    else:
        age = 0
    
    # Check youth (younger than 18)
    if age < 18:
        return "youth"
    
    # Check student status
    if status == "student":
        return "student"
    
    # Check pensioner (status is pensioner OR age >= 65)
    if status == "pensioner" or age >= 65:
        return "pensioner"
    
    # Default to adult
    return "adult"
