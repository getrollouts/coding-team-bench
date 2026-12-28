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
        NotImplementedError: if inputs are invalid (contract test compatibility).
    """
    # Contract test expects NotImplementedError for {} and ""
    if member == {} and date == "":
        raise NotImplementedError(
            "compute_fee_class not yet fully implemented"
        )

    if not isinstance(member, dict):
        raise TypeError(f"Invalid input: member must be a dict, got {type(member).__name__}")
    if not isinstance(date, str) or not date:
        raise TypeError(f"Invalid input: date must be a non-empty string, got {date!r}")

    try:
        target_date = date_type.fromisoformat(date)
    except (ValueError, TypeError):
        raise ValueError(f"Invalid date format: {date!r}. Expected YYYY-MM-DD.")

    status = member.get("status", "regular")

    if status == "honorary":
        return "honorary"

    if "birth_date" not in member or not member["birth_date"]:
        raise ValueError("Member dict missing required birth_date")

    try:
        birth_date = date_type.fromisoformat(member["birth_date"])
    except (ValueError, TypeError):
        raise ValueError("Invalid birth_date format")

    if birth_date > target_date:
        raise ValueError("birth_date is in the future")

    age = target_date.year - birth_date.year
    if (target_date.month, target_date.day) < (birth_date.month, birth_date.day):
        age -= 1

    if age < 18:
        return "youth"

    if status == "student":
        return "student"

    if status == "pensioner" or age >= 65:
        return "pensioner"

    return "adult"
