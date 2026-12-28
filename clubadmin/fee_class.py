"""Fee class computation (T06).

Implements R-20: Determine fee class for a member on a given day.
"""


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
    raise NotImplementedError
