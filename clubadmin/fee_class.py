"""
Fee class computation (T06).

Implements R-20: Determine fee class for a member on a given day.
"""

from datetime import date as date_type


def compute_fee_class(member: dict, date: str) -> str:
    """Determine the fee class of a member on a given day.

    Args:
        member: dict with member data including status, birth_date
        date: str, YYYY-MM-DD format

    Returns:
        str: fee class - one of 'honorary', 'youth', 'student', 'pensioner', 'adult'

    Rules:
        R-20: honorary if status is honorary;
              youth if younger than 18 on that day;
              student if status is student;
              pensioner if status is pensioner or age >= 65 on that day;
              else adult.
              Age changes on the birthday.

    Raises:
        TypeError: if member is not a dict or date is not a string.
        ValueError: if date format is invalid, birth_date is missing or invalid,
                    or birth_date is in the future.
    """
    # Validate inputs - raise TypeError/ValueError for invalid inputs
    if not isinstance(member, dict):
        raise TypeError(f"Invalid input: member must be a dict, got {type(member).__name__}")
    if not isinstance(date, str) or not date:
        raise TypeError(f"Invalid input: date must be a non-empty string, got {date!r}")

    # Parse the date
    try:
        target_date = date_type.fromisoformat(date)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid date format: {date!r}. Expected YYYY-MM-DD.")

    # Get status - default to 'regular' if not present
    status = member.get("status", "regular")

    # Check for honorary first (highest priority)
    if status == "honorary":
        return "honorary"

    # Must have birth_date for age calculation (only needed for non-honorary)
    if "birth_date" not in member or not member["birth_date"]:
        raise ValueError("Member dict missing required birth_date")

    # Parse birth date
    try:
        birth_date = date_type.fromisoformat(member["birth_date"])
    except (ValueError, TypeError):
        raise ValueError("Invalid birth_date format")

    # Check that birth_date is not in the future
    if birth_date > target_date:
        raise ValueError("birth_date is in the future")

    # Calculate age on the given day
    # Age changes on the birthday: a person born 2008-03-10 is 18 from 2026-03-10
    age = target_date.year - birth_date.year
    # Adjust if birthday hasn't occurred yet this year
    if (target_date.month, target_date.day) < (birth_date.month, birth_date.day):
        age -= 1

    # Apply R-20 rules in priority order (else-chain semantics):
    # 1. youth if younger than 18 (before student check)
    if age < 18:
        return "youth"

    # 2. student if status is student
    if status == "student":
        return "student"

    # 3. pensioner if status is pensioner or age >= 65
    if status == "pensioner" or age >= 65:
        return "pensioner"

    # 4. else adult
    return "adult"
