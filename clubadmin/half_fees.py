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
    if not member or "joined" not in member:
        raise NotImplementedError("compute_half_fees not yet implemented")
    
    fees = config.get("fees", {})
    
    # Define half periods
    h1_start = date(year, 1, 1)
    h1_end = date(year, 6, 30)
    h2_start = date(year, 7, 1)
    h2_end = date(year, 12, 31)
    
    # Compute the result for a given half
    def compute_for_half(half_start, half_end):
        """Compute class and fee for one half period."""
        # Find the first day of the half on which the member is a member
        # This is max(half_start, joined_date) if the member is still a member on that day
        # (i.e., joined_date <= half_end and the member hasn't left before half_start)
        
        joined_str = member.get("joined", "")
        if not joined_str:
            return "", 0.0
        
        joined_date = date.fromisoformat(joined_str)
        left_str = member.get("left", "")
        
        # The earliest day the member could be active within the half
        first_possible = max(half_start, joined_date)
        
        # The latest day the member could be active within the half
        if left_str:
            left_date = date.fromisoformat(left_str)
            last_possible = min(half_end, left_date)
        else:
            last_possible = half_end
        
        # If there's no overlap between membership and the half
        if first_possible > last_possible:
            return "", 0.0
        
        # The first day in the half where the member is active
        first_day = first_possible
        
        # Verify the member is on that day (should always be true given the overlap check)
        if not _is_member_on_date(member, first_day):
            return "", 0.0
        
        # Determine the fee class on that day
        class_name = _get_fee_class(member, first_day)
        
        # Compute the fee (half of annual fee)
        annual_fee = fees.get(class_name, 0)
        fee = _round_half_up(annual_fee / 2)
        
        return class_name, fee
    
    class_h1, fee_h1 = compute_for_half(h1_start, h1_end)
    class_h2, fee_h2 = compute_for_half(h2_start, h2_end)
    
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
