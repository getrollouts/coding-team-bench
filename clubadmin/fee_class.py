"""Fee class computation (T06).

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
    """
    if not member or not date:
        raise NotImplementedError("Invalid input: member or date is empty")

    # Parse the date
    target_date = date_type.fromisoformat(date)
    # Parse birth date
    birth_date = date_type.fromisoformat(member["birth_date"])
    # Get status
    status = member.get("status", "regular")

    # Calculate age on the given day
    # Age changes on the birthday: a person born 2008-03-10 is 18 from 2026-03-10
    age = target_date.year - birth_date.year
    # Adjust if birthday hasn't occurred yet this year
    if (target_date.month, target_date.day) < (birth_date.month, birth_date.day):
        age -= 1

    # Apply R-20 rules in priority order
    if status == "honorary":
        return "honorary"
    if age < 18:
        return "youth"
    if status == "student":
        return "student"
    if status == "pensioner" or age >= 65:
        return "pensioner"
    return "adult"
