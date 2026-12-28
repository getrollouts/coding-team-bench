"""Half-year fee computation (T07).

Implements R-21: Compute half-year fees.
"""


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
    raise NotImplementedError
