"""Fee computation (T06).

Implements R-20, R-21, R-22, R-23: Computing member fees.
"""


def compute_fees(members, config, discounts=None):
    """Compute fees for all members.

    Args:
        members: List of member dicts (as of today, F-01)
        config: Config dict from config.json
        discounts: Optional list of discount dicts from discounts.csv

    Returns:
        List of fee dicts sorted by member_id ascending.
        Each dict has keys: member_id, year, class_h1, class_h2, fee_h1, fee_h2,
        discount, family_reduction, fee

    Rules:
        R-20: Fee class per day - honorary > youth (<18) > student > pensioner
              (>=65 or status=pensioner) > adult
        R-21: Half-year rules - H1=01-01 to 06-30, H2=07-01 to 12-31
        R-22: Discount from discounts.csv reduces the year fee
        R-23: Family cap - members with same family_id pay at most family_cap
    """
    raise NotImplementedError
