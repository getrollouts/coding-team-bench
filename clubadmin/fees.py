"""Fee computation with discounts and family cap (T08).

Implements R-22, R-23: Apply discounts and family cap.
"""
import pandas as pd


def compute_fees(members_df: pd.DataFrame, year: int, config: dict,
                 discounts_df: pd.DataFrame = None) -> pd.DataFrame:
    """Compute fees with discounts and family cap.

    Args:
        members_df: DataFrame of members after changes applied
        year: int, the billed year
        config: dict with config values including fees, family_cap
        discounts_df: DataFrame of discounts with columns:
            member_id, year, percent (may be None/empty)

    Returns:
        DataFrame with columns: member_id, year, class_h1, class_h2,
        fee_h1, fee_h2, discount, family_reduction, fee
        Only members who owe at least one half.
        fee = fee_h1 + fee_h2 - discount - family_reduction.

    Rules:
        R-01: All amounts rounded half-up to 2 decimals.
        R-02: Sorted by member_id.
        R-03: Member id format M followed by 4 digits.
        R-22: Discount reduces year fee by percent, rounded per R-01.
        R-23: Family cap - members with same family_id pay at most
              family_cap per year after discounts. Reduce from youngest
              first (latest birth date, then higher member_id), each to 0.
              Honorary members count with 0.
    """
    raise NotImplementedError
